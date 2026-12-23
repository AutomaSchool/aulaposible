import html
import logging
import unicodedata
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from difflib import get_close_matches
from typing import Annotated, get_args

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from conexion import SesionLocal, obtener_sesion
from limites import LimiteDeIntentos
from modelos import (
    Administradora,
    Barrera,
    Contacto,
    Estrategia,
    Fuente,
    Paso,
    Propuesta,
)
from schemas import (
    ContactoAdmin,
    EstrategiaCrear,
    EstrategiaFicha,
    EstrategiaResumen,
    Grupo,
    GrupoDeBarreras,
    LoginDatos,
    PropuestaCrear,
    PropuestaPendiente,
    PropuestaRespuesta,
    Token,
)
from seguridad import (
    HASH_DE_RELLENO,
    AdministradoraActual,
    crear_token,
    verificar_contrasena,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("aulaposible")

SesionDB = Annotated[Session, Depends(obtener_sesion)]

VERSION_CONDICIONES = "1.0"
VERSION_TEXTO_CONTACTO = "1.0"
MENSAJE_GRACIAS = (
    "¡Gracias por compartir tu estrategia! La vamos a revisar antes de publicarla."
)

limite_propuestas = LimiteDeIntentos(
    maximo=5,
    segundos=60 * 60,
    mensaje=(
        "Ya recibimos varias propuestas desde tu conexión. "
        "Probá de nuevo dentro de una hora."
    ),
)

INTENTOS_PERMITIDOS = 5
MINUTOS_DE_BLOQUEO = 15
limite_login = LimiteDeIntentos(
    maximo=10,
    segundos=15 * 60,
    mensaje="Demasiados intentos desde tu conexión. Probá de nuevo más tarde.",
)
limite_baja = LimiteDeIntentos(
    maximo=20,
    segundos=15 * 60,
    mensaje="Demasiados intentos desde tu conexión. Probá de nuevo más tarde.",
)
DIAS_PARA_BORRAR = 90  # 3 meses (RF-11)


def borrar_propuestas_vencidas(sesion: Session) -> int:
    """Borra las propuestas no publicadas de hace más de 3 meses (RF-11).

    Se borra la estrategia pendiente entera: con ella se van la propuesta
    (email e historia), los pasos y las fuentes. Los contactos no se tocan.
    """
    limite = datetime.now(UTC) - timedelta(days=DIAS_PARA_BORRAR)
    consulta = (
        select(Estrategia)
        .join(Propuesta, Propuesta.estrategia_id == Estrategia.id)
        .where(Estrategia.estado == "pendiente")
        .where(Propuesta.fecha < limite)
    )
    vencidas = sesion.scalars(consulta).all()
    for estrategia in vencidas:
        sesion.delete(estrategia)
    sesion.commit()
    if vencidas:
        logger.info("Se borraron %s propuestas vencidas", len(vencidas))
    return len(vencidas)


@asynccontextmanager
async def al_despertar(_app: FastAPI):
    """Lo que hace la API cada vez que arranca (o se despierta en Render)."""
    with SesionLocal() as sesion:
        borrar_propuestas_vencidas(sesion)
    yield


app = FastAPI(
    lifespan=al_despertar,
    title="AULAPOSIBLE",
    description="Estrategias para que todos aprendan",
    version="0.1.0",
)


def barrera_a_dict(barrera: Barrera) -> dict:
    return {
        "id": barrera.id,
        "nombre": barrera.nombre,
        "grupo": barrera.grupo,
        "grupo_ver_tambien": barrera.grupo_ver_tambien,
        "descripcion": barrera.descripcion,
        "palabras_clave": [palabra.texto for palabra in barrera.palabras_clave],
    }


@app.get("/", tags=["General"])
def inicio():
    return {"estado": "ok", "mensaje": "AULAPOSIBLE está funcionando"}


@app.get("/barreras", tags=["Barreras"], response_model=list[GrupoDeBarreras])
def listar_barreras(sesion: SesionDB):
    consulta = (
        select(Barrera)
        .options(selectinload(Barrera.palabras_clave))
        .order_by(Barrera.nombre)
    )
    barreras = sesion.scalars(consulta).all()

    grupos = []
    for grupo in get_args(Grupo):
        grupos.append(
            {
                "grupo": grupo,
                "barreras": [
                    barrera_a_dict(barrera)
                    for barrera in barreras
                    if barrera.grupo == grupo
                ],
                "ver_tambien": [
                    {"id": barrera.id, "nombre": barrera.nombre}
                    for barrera in barreras
                    if barrera.grupo_ver_tambien == grupo
                ],
            }
        )

    logger.info("Se pidieron las barreras: %s en total", len(barreras))
    return grupos


@app.get(
    "/barreras/{barrera_id}/estrategias",
    tags=["Barreras"],
    response_model=list[EstrategiaResumen],
)
def listar_estrategias_de_barrera(barrera_id: int, sesion: SesionDB):
    barrera = sesion.get(Barrera, barrera_id)
    if barrera is None:
        raise HTTPException(status_code=404, detail="No existe esa barrera")

    consulta = (
        select(Estrategia)
        .where(Estrategia.barreras.any(Barrera.id == barrera_id))
        .where(Estrategia.estado == "publicado")
        .order_by(Estrategia.titulo)
    )
    estrategias = sesion.scalars(consulta).all()

    logger.info(
        "Se pidieron las estrategias de la barrera %s: %s publicadas",
        barrera_id,
        len(estrategias),
    )
    return [
        {
            "id": estrategia.id,
            "titulo": estrategia.titulo,
            "principio": estrategia.principio,
            "necesita_recursos": estrategia.necesita_recursos,
        }
        for estrategia in estrategias
    ]


@app.get(
    "/estrategias/{estrategia_id}",
    tags=["Estrategias"],
    response_model=EstrategiaFicha,
)
def ver_ficha(estrategia_id: int, sesion: SesionDB):
    estrategia = sesion.get(Estrategia, estrategia_id)
    if estrategia is None or estrategia.estado != "publicado":
        raise HTTPException(status_code=404, detail="No existe esa estrategia")

    logger.info("Se pidió la ficha de la estrategia %s", estrategia_id)
    return {
        "id": estrategia.id,
        "titulo": estrategia.titulo,
        "barreras": [
            {"id": barrera.id, "nombre": barrera.nombre}
            for barrera in estrategia.barreras
        ],
        "principio": estrategia.principio,
        "pasos": [paso.texto for paso in estrategia.pasos],
        "necesita_recursos": estrategia.necesita_recursos,
        "fundamento": estrategia.fundamento,
        "fuentes": [fuente.texto for fuente in estrategia.fuentes],
        "autora": estrategia.autora,
    }


def normalizar(texto: str) -> str:
    """Saca tildes y mayúsculas: «Lectúra» queda «lectura»."""
    separado = unicodedata.normalize("NFD", texto)
    sin_tildes = "".join(
        letra for letra in separado if unicodedata.category(letra) != "Mn"
    )
    return sin_tildes.lower().strip()


def coincide(buscada: str, textos: list[str]) -> bool:
    """Igual, contenida o parecida (tolera errores de ortografía)."""
    if any(buscada in texto for texto in textos):
        return True
    palabras = [palabra for texto in textos for palabra in texto.split()]
    return bool(get_close_matches(buscada, palabras, n=1, cutoff=0.8))


@app.get("/buscar", tags=["Búsqueda"], response_model=list[EstrategiaResumen])
def buscar_estrategias(
    sesion: SesionDB,
    palabra: Annotated[str, Query(max_length=50)] = "",
):
    buscadas = [p for p in normalizar(palabra).split() if len(p) >= 3]
    if not buscadas:
        raise HTTPException(
            status_code=400,
            detail="Escribí al menos una palabra de 3 letras o más para buscar",
        )

    consulta = (
        select(Estrategia)
        .where(Estrategia.estado == "publicado")
        .options(selectinload(Estrategia.barreras).selectinload(Barrera.palabras_clave))
    )
    estrategias = sesion.scalars(consulta).all()

    resultados = []
    for estrategia in estrategias:
        textos = [normalizar(estrategia.titulo)]
        for barrera in estrategia.barreras:
            textos.append(normalizar(barrera.nombre))
            textos += [normalizar(clave.texto) for clave in barrera.palabras_clave]
        aciertos = sum(1 for buscada in buscadas if coincide(buscada, textos))
        if aciertos:
            resultados.append((aciertos, estrategia))

    resultados.sort(key=lambda par: (-par[0], par[1].titulo))
    logger.info("Búsqueda realizada: %s resultados", len(resultados))
    return [
        {
            "id": estrategia.id,
            "titulo": estrategia.titulo,
            "principio": estrategia.principio,
            "necesita_recursos": estrategia.necesita_recursos,
        }
        for _, estrategia in resultados
    ]


def buscar_barreras_elegidas(sesion: Session, ids: list[int]) -> list[Barrera]:
    """Trae las barreras elegidas; si alguna no existe, avisa con un 400."""
    ids_pedidos = set(ids)
    barreras = sesion.scalars(select(Barrera).where(Barrera.id.in_(ids_pedidos))).all()
    if len(barreras) != len(ids_pedidos):
        raise HTTPException(
            status_code=400, detail="Alguna de las barreras elegidas no existe"
        )
    return list(barreras)


def controlar_titulo(
    sesion: Session, titulo: str, excepto_id: int | None = None
) -> None:
    """Avisa con un 409 si otra estrategia ya usa ese título."""
    consulta = select(Estrategia.id).where(Estrategia.titulo == titulo)
    if excepto_id is not None:
        consulta = consulta.where(Estrategia.id != excepto_id)
    if sesion.scalar(consulta) is not None:
        raise HTTPException(
            status_code=409,
            detail="Ya hay una estrategia con ese título. Probá con otro.",
        )


@app.post(
    "/propuestas",
    tags=["Propuestas"],
    response_model=PropuestaRespuesta,
    status_code=201,
    dependencies=[Depends(limite_propuestas)],
)
def enviar_propuesta(propuesta: PropuestaCrear, sesion: SesionDB):
    if propuesta.sitio_web:
        logger.info("Propuesta descartada por el campo trampa")
        return {"mensaje": MENSAJE_GRACIAS}

    datos = propuesta.estrategia
    barreras = buscar_barreras_elegidas(sesion, datos.barreras)
    controlar_titulo(sesion, datos.titulo)

    estrategia = Estrategia(
        titulo=datos.titulo,
        principio=datos.principio,
        necesita_recursos=datos.necesita_recursos,
        fundamento=datos.fundamento,
        autora=datos.autora,
        estado="pendiente",
        barreras=barreras,
        pasos=[
            Paso(orden=numero, texto=texto)
            for numero, texto in enumerate(datos.pasos, start=1)
        ],
        fuentes=[Fuente(texto=texto) for texto in datos.fuentes],
    )
    sesion.add(estrategia)

    email = propuesta.email.lower()
    sesion.add(
        Propuesta(
            estrategia=estrategia,
            email=email,
            historia=propuesta.historia,
            acepta_condiciones=True,
            version_condiciones=VERSION_CONDICIONES,
        )
    )

    if propuesta.quiere_contacto:
        ya_esta = sesion.scalar(select(Contacto.id).where(Contacto.email == email))
        if ya_esta is None:
            sesion.add(
                Contacto(
                    nombre=datos.autora,
                    email=email,
                    version_texto=VERSION_TEXTO_CONTACTO,
                )
            )

    sesion.commit()
    logger.info("Propuesta recibida: estrategia %s, pendiente", estrategia.id)
    return {"mensaje": MENSAJE_GRACIAS}


def con_zona_horaria(momento: datetime | None) -> datetime | None:
    """SQLite devuelve las fechas sin zona horaria: les ponemos UTC."""
    if momento is not None and momento.tzinfo is None:
        return momento.replace(tzinfo=UTC)
    return momento


@app.post(
    "/login",
    tags=["Administradora"],
    response_model=Token,
    dependencies=[Depends(limite_login)],
)
def iniciar_sesion(datos: LoginDatos, sesion: SesionDB):
    credenciales_invalidas = HTTPException(
        status_code=401, detail="Usuario o contraseña incorrectos"
    )
    administradora = sesion.scalar(
        select(Administradora).where(Administradora.usuario == datos.usuario)
    )
    if administradora is None:
        verificar_contrasena(datos.contrasena, HASH_DE_RELLENO)
        logger.info("Inicio de sesión fallido")
        raise credenciales_invalidas

    ahora = datetime.now(UTC)
    bloqueada_hasta = con_zona_horaria(administradora.bloqueada_hasta)
    contrasena_correcta = verificar_contrasena(
        datos.contrasena, administradora.hash_contrasena
    )

    if bloqueada_hasta is not None and bloqueada_hasta > ahora:
        logger.info("Inicio de sesión rechazado: cuenta bloqueada")
        raise HTTPException(
            status_code=429,
            detail="Demasiados intentos. Probá de nuevo en 15 minutos.",
        )

    if not contrasena_correcta:
        administradora.intentos_fallidos += 1
        if administradora.intentos_fallidos >= INTENTOS_PERMITIDOS:
            administradora.bloqueada_hasta = ahora + timedelta(
                minutes=MINUTOS_DE_BLOQUEO
            )
            administradora.intentos_fallidos = 0
            logger.info("Cuenta bloqueada por %s minutos", MINUTOS_DE_BLOQUEO)
        sesion.commit()
        logger.info("Inicio de sesión fallido")
        raise credenciales_invalidas

    administradora.intentos_fallidos = 0
    administradora.bloqueada_hasta = None
    sesion.commit()
    logger.info("Inicio de sesión correcto")
    borrar_propuestas_vencidas(sesion)
    return {"access_token": crear_token(administradora.usuario)}


@app.get("/admin/yo", tags=["Administradora"])
def quien_soy(administradora: AdministradoraActual):
    return {"usuario": administradora.usuario}


def tapar_ip(valor: str | None) -> str | None:
    """Muestra solo el principio de cada IP: 181.47.x.x (dato personal)."""
    if not valor:
        return None
    tapadas = []
    for ip in valor.split(","):
        partes = ip.strip().split(".")
        tapadas.append(".".join(partes[:2]) + ".x.x" if len(partes) == 4 else "?")
    return ", ".join(tapadas)


# TEMPORAL: solo para averiguar qué dirección ve la API detrás de Render.
# Se borra después de la prueba.
@app.get("/admin/diagnostico-ip", tags=["Administradora"])
def diagnostico_ip(request: Request, administradora: AdministradoraActual):
    encabezados = request.headers
    return {
        "client_host": tapar_ip(request.client.host if request.client else None),
        "x_forwarded_for": tapar_ip(encabezados.get("x-forwarded-for")),
        "cf_connecting_ip": tapar_ip(encabezados.get("cf-connecting-ip")),
        "true_client_ip": tapar_ip(encabezados.get("true-client-ip")),
    }


def propuesta_a_dict(propuesta: Propuesta) -> dict:
    estrategia = propuesta.estrategia
    return {
        "id": propuesta.id,
        "fecha": propuesta.fecha,
        "email": propuesta.email,
        "historia": propuesta.historia,
        "version_condiciones": propuesta.version_condiciones,
        "estrategia": {
            "id": estrategia.id,
            "estado": estrategia.estado,
            "titulo": estrategia.titulo,
            "barreras": [barrera.id for barrera in estrategia.barreras],
            "principio": estrategia.principio,
            "pasos": [paso.texto for paso in estrategia.pasos],
            "necesita_recursos": estrategia.necesita_recursos,
            "fundamento": estrategia.fundamento,
            "fuentes": [fuente.texto for fuente in estrategia.fuentes],
            "autora": estrategia.autora,
        },
    }


def buscar_pendiente(sesion: Session, propuesta_id: int) -> Propuesta:
    """Trae una propuesta pendiente, o avisa con un error claro."""
    propuesta = sesion.get(Propuesta, propuesta_id)
    if propuesta is None:
        raise HTTPException(status_code=404, detail="No existe esa propuesta")
    if propuesta.estrategia.estado == "publicado":
        raise HTTPException(status_code=409, detail="Esa propuesta ya está publicada")
    return propuesta


@app.get(
    "/admin/propuestas",
    tags=["Administradora"],
    response_model=list[PropuestaPendiente],
)
def ver_pendientes(_administradora: AdministradoraActual, sesion: SesionDB):
    consulta = (
        select(Propuesta)
        .join(Propuesta.estrategia)
        .where(Estrategia.estado == "pendiente")
        .order_by(Propuesta.fecha)
    )
    propuestas = sesion.scalars(consulta).all()
    logger.info("La administradora pidió las pendientes: %s", len(propuestas))
    return [propuesta_a_dict(propuesta) for propuesta in propuestas]


@app.put(
    "/admin/propuestas/{propuesta_id}",
    tags=["Administradora"],
    response_model=PropuestaPendiente,
)
def editar_propuesta(
    propuesta_id: int,
    datos: EstrategiaCrear,
    _administradora: AdministradoraActual,
    sesion: SesionDB,
):
    propuesta = buscar_pendiente(sesion, propuesta_id)
    estrategia = propuesta.estrategia
    barreras = buscar_barreras_elegidas(sesion, datos.barreras)
    controlar_titulo(sesion, datos.titulo, excepto_id=estrategia.id)

    estrategia.titulo = datos.titulo
    estrategia.principio = datos.principio
    estrategia.necesita_recursos = datos.necesita_recursos
    estrategia.fundamento = datos.fundamento
    estrategia.autora = datos.autora
    estrategia.barreras = barreras
    estrategia.pasos.clear()
    estrategia.fuentes.clear()
    sesion.flush()
    estrategia.pasos.extend(
        Paso(orden=numero, texto=texto)
        for numero, texto in enumerate(datos.pasos, start=1)
    )
    estrategia.fuentes.extend(Fuente(texto=texto) for texto in datos.fuentes)
    sesion.commit()
    sesion.refresh(propuesta)

    logger.info("La administradora editó la propuesta %s", propuesta_id)
    return propuesta_a_dict(propuesta)


@app.post(
    "/admin/propuestas/{propuesta_id}/publicar",
    tags=["Administradora"],
    response_model=PropuestaRespuesta,
)
def publicar_propuesta(
    propuesta_id: int,
    _administradora: AdministradoraActual,
    sesion: SesionDB,
):
    propuesta = buscar_pendiente(sesion, propuesta_id)
    propuesta.estrategia.estado = "publicado"
    propuesta.email = None
    sesion.commit()

    logger.info("La administradora publicó la propuesta %s", propuesta_id)
    return {"mensaje": "Publicada. Ya la pueden ver todas las colegas."}


TokenDeBaja = Annotated[
    str, Path(min_length=20, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
]


def pagina(titulo: str, cuerpo: str) -> HTMLResponse:
    """Arma una página web sencilla para la baja."""
    return HTMLResponse(
        f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo} · Aula Posible</title></head>
<body style="font-family: sans-serif; max-width: 32rem; margin: 3rem auto;
padding: 0 1rem; line-height: 1.5;">
<h1>{titulo}</h1>
{cuerpo}
</body>
</html>"""
    )


@app.get(
    "/baja/{token}",
    tags=["Contactos"],
    response_class=HTMLResponse,
    dependencies=[Depends(limite_baja)],
)
def pedir_confirmacion_de_baja(token: TokenDeBaja):
    """Primer paso: muestra el botón. Todavía no borra nada."""
    accion = html.escape(f"/baja/{token}", quote=True)
    return pagina(
        "¿Querés darte de baja?",
        f"""<p>Si confirmás, no te vamos a escribir más para contarte
de nuevas estrategias, encuentros o capacitaciones.</p>
<form method="post" action="{accion}">
<button type="submit" style="font-size: 1.1rem; padding: .6rem 1.2rem;">
Confirmar baja</button>
</form>""",
    )


@app.post(
    "/baja/{token}",
    tags=["Contactos"],
    response_class=HTMLResponse,
    dependencies=[Depends(limite_baja)],
)
def confirmar_baja(token: TokenDeBaja, sesion: SesionDB):
    """Segundo paso: borra el contacto. Responde igual exista o no."""
    contacto = sesion.scalar(select(Contacto).where(Contacto.token_baja == token))
    if contacto is not None:
        sesion.delete(contacto)
        sesion.commit()
        logger.info("Un contacto se dio de baja")
    return pagina(
        "Listo",
        "<p>Si tu email estaba en nuestra lista, ya no te vamos a escribir. "
        "¡Gracias por haber sido parte!</p>",
    )


@app.get(
    "/admin/contactos",
    tags=["Administradora"],
    response_model=list[ContactoAdmin],
)
def ver_contactos(_administradora: AdministradoraActual, sesion: SesionDB):
    contactos = sesion.scalars(select(Contacto).order_by(Contacto.fecha)).all()
    logger.info("La administradora pidió los contactos: %s", len(contactos))
    return contactos

