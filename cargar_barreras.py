"""Carga las barreras de la planilla barreras.csv en la base de datos.

Uso (en la terminal bash, con el .venv activado):
    python cargar_barreras.py barreras.csv

- Revisa TODAS las filas antes de guardar. Si una tiene un error,
  no guarda nada y dice qué fila arreglar.
- Se puede correr más de una vez: si una barrera ya existe
  (mismo nombre), la saltea y no la duplica.
"""

import csv
import sys

from pydantic import ValidationError
from sqlalchemy import select

from conexion import SesionLocal
from modelos import Barrera, PalabraClave
from schemas import BarreraCrear


def leer_planilla(ruta: str) -> list[BarreraCrear]:
    barreras = []
    errores = []
    nombres_vistos = set()

    # utf-8-sig: acepta el archivo tal como lo guarda Excel.
    with open(ruta, newline="", encoding="utf-8-sig") as archivo:
        # Excel en español separa con ";" y Google Sheets con ",".
        separador = ";" if ";" in archivo.readline() else ","
        archivo.seek(0)
        filas = csv.DictReader(archivo, delimiter=separador)
        for numero_de_fila, fila in enumerate(filas, start=2):
            palabras = [
                palabra.strip()
                for palabra in (fila.get("palabras_clave") or "").split(",")
                if palabra.strip()
            ]
            datos = {
                "nombre": (fila.get("nombre") or "").strip(),
                "grupo": (fila.get("grupo") or "").strip(),
                "grupo_ver_tambien": (fila.get("grupo_ver_tambien") or "").strip()
                or None,
                "descripcion": (fila.get("descripcion") or "").strip(),
                "palabras_clave": palabras,
            }
            try:
                barrera = BarreraCrear(**datos)
            except ValidationError as error:
                for detalle in error.errors():
                    campo = ".".join(str(parte) for parte in detalle["loc"])
                    errores.append(f"Fila {numero_de_fila}, {campo}: {detalle['msg']}")
                continue

            if barrera.nombre.lower() in nombres_vistos:
                errores.append(f"Fila {numero_de_fila}: el nombre está repetido")
                continue
            if barrera.grupo_ver_tambien == barrera.grupo:
                errores.append(
                    f"Fila {numero_de_fila}: «ver también» es igual al grupo"
                )
                continue
            nombres_vistos.add(barrera.nombre.lower())
            barreras.append(barrera)

    if errores:
        print("No se guardó nada. Arreglá estas filas y volvé a correrlo:")
        for error in errores:
            print(" -", error)
        sys.exit(1)
    return barreras


def guardar(barreras: list[BarreraCrear]) -> None:
    nuevas = 0
    salteadas = 0
    with SesionLocal() as sesion:
        existentes = set(sesion.scalars(select(Barrera.nombre)))
        for barrera in barreras:
            if barrera.nombre in existentes:
                salteadas += 1
                continue
            sesion.add(
                Barrera(
                    nombre=barrera.nombre,
                    grupo=barrera.grupo,
                    grupo_ver_tambien=barrera.grupo_ver_tambien,
                    descripcion=barrera.descripcion,
                    palabras_clave=[
                        PalabraClave(texto=texto)
                        for texto in dict.fromkeys(barrera.palabras_clave)
                    ],
                )
            )
            nuevas += 1
        sesion.commit()
    print(f"Listo: {nuevas} barreras nuevas, {salteadas} ya estaban.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python cargar_barreras.py barreras.csv")
        sys.exit(1)
    guardar(leer_planilla(sys.argv[1]))
