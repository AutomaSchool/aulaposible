import logging
from typing import Annotated, get_args

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from conexion import obtener_sesion
from modelos import Barrera, Estrategia
from schemas import EstrategiaResumen, Grupo, GrupoDeBarreras

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("aulaposible")

SesionDB = Annotated[Session, Depends(obtener_sesion)]

app = FastAPI(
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