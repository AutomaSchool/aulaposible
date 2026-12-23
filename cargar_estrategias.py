"""Carga las estrategias de la planilla estrategias.csv en la base de datos.

Uso (en la terminal bash, con el .venv activado):
    python cargar_estrategias.py estrategias.csv

- Revisa TODAS las filas antes de guardar. Si una tiene un error,
  no guarda nada y dice qué fila arreglar.
- Las barreras se escriben con su nombre exacto, separadas con «|».
- Se puede correr más de una vez: si una estrategia ya existe
  (mismo título), la saltea y no la duplica.
- Columna «publicar»: «Sí» la deja publicada; «No» la deja pendiente,
  para revisarla después.
"""

import csv
import sys

from pydantic import ValidationError
from sqlalchemy import select

from conexion import SesionLocal
from modelos import Barrera, Estrategia, Fuente, Paso
from schemas import EstrategiaCrear

SI = {"si", "sí", "s"}
NO = {"no", "n"}


def leer_si_no(texto: str) -> bool | None:
    """Convierte «Sí» o «No» en verdadero o falso. Otro texto: None."""
    limpio = texto.strip().lower()
    if limpio in SI:
        return True
    if limpio in NO:
        return False
    return None


def columnas_con_texto(fila: dict, nombre: str, cantidad: int) -> list[str]:
    """Junta paso_1, paso_2… (o fuente_1…) que tengan algo escrito."""
    valores = []
    for numero in range(1, cantidad + 1):
        valor = (fila.get(f"{nombre}_{numero}") or "").strip()
        if valor:
            valores.append(valor)
    return valores


def leer_planilla(ruta: str, ids_de_barreras: dict[str, int]):
    estrategias = []
    errores = []
    titulos_vistos = set()

    # utf-8-sig: acepta el archivo tal como lo guardan Excel y Sheets.
    with open(ruta, newline="", encoding="utf-8-sig") as archivo:
        # Excel en español separa con ";" y Google Sheets con ",".
        separador = ";" if ";" in archivo.readline() else ","
        archivo.seek(0)
        filas = csv.DictReader(archivo, delimiter=separador)
        for numero_de_fila, fila in enumerate(filas, start=2):
            # Las filas vacías del final de la planilla se saltean.
            if not any((valor or "").strip() for valor in fila.values()):
                continue

            ids = []
            for nombre in (fila.get("barreras") or "").split("|"):
                nombre = nombre.strip()
                if not nombre:
                    continue
                if nombre.lower() not in ids_de_barreras:
                    errores.append(
                        f"Fila {numero_de_fila}: no existe la barrera «{nombre}»"
                    )
                    continue
                ids.append(ids_de_barreras[nombre.lower()])

            recursos = leer_si_no(fila.get("necesita_recursos") or "")
            if recursos is None:
                errores.append(
                    f"Fila {numero_de_fila}, necesita_recursos: escribí Sí o No"
                )
            publicar = leer_si_no(fila.get("publicar") or "")
            if publicar is None:
                errores.append(f"Fila {numero_de_fila}, publicar: escribí Sí o No")

            datos = {
                "titulo": (fila.get("titulo") or "").strip(),
                "barreras": list(dict.fromkeys(ids)),
                "principio": (fila.get("principio") or "").strip(),
                "pasos": columnas_con_texto(fila, "paso", 10),
                "necesita_recursos": bool(recursos),
                "fundamento": (fila.get("fundamento") or "").strip(),
                "fuentes": columnas_con_texto(fila, "fuente", 5),
                "autora": (fila.get("autora") or "").strip(),
            }
            try:
                estrategia = EstrategiaCrear(**datos)
            except ValidationError as error:
                for detalle in error.errors():
                    campo = ".".join(str(parte) for parte in detalle["loc"])
                    errores.append(f"Fila {numero_de_fila}, {campo}: {detalle['msg']}")
                continue

            if estrategia.titulo.lower() in titulos_vistos:
                errores.append(f"Fila {numero_de_fila}: el título está repetido")
                continue
            titulos_vistos.add(estrategia.titulo.lower())
            estrategias.append((estrategia, bool(publicar)))

    if errores:
        print("No se guardó nada. Arreglá estas filas y volvé a correrlo:")
        for error in errores:
            print(" -", error)
        sys.exit(1)
    return estrategias


def guardar(estrategias) -> None:
    nuevas = 0
    salteadas = 0
    with SesionLocal() as sesion:
        existentes = {t.lower() for t in sesion.scalars(select(Estrategia.titulo))}
        for estrategia, publicar in estrategias:
            if estrategia.titulo.lower() in existentes:
                salteadas += 1
                continue
            barreras = sesion.scalars(
                select(Barrera).where(Barrera.id.in_(estrategia.barreras))
            ).all()
            sesion.add(
                Estrategia(
                    titulo=estrategia.titulo,
                    principio=estrategia.principio,
                    necesita_recursos=estrategia.necesita_recursos,
                    fundamento=estrategia.fundamento,
                    autora=estrategia.autora,
                    estado="publicado" if publicar else "pendiente",
                    barreras=list(barreras),
                    pasos=[
                        Paso(orden=orden, texto=texto)
                        for orden, texto in enumerate(estrategia.pasos, start=1)
                    ],
                    fuentes=[Fuente(texto=texto) for texto in estrategia.fuentes],
                )
            )
            nuevas += 1
        sesion.commit()
    print(f"Listo: {nuevas} estrategias nuevas, {salteadas} ya estaban.")


def barreras_de_la_base() -> dict[str, int]:
    """Nombre de cada barrera (en minúscula) → su número en la base."""
    with SesionLocal() as sesion:
        return {
            nombre.lower(): id_
            for id_, nombre in sesion.execute(select(Barrera.id, Barrera.nombre))
        }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python cargar_estrategias.py estrategias.csv")
        sys.exit(1)
    guardar(leer_planilla(sys.argv[1], barreras_de_la_base()))
