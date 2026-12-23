"""Suma «frases de aula» a las palabras clave de las barreras que ya existen.

Las frases son lo que una colega escribiría en el buscador («no copia»,
«se levanta»). Uso: python agregar_frases_de_aula.py frases-de-aula.csv

Todo o nada: si una barrera no existe o una frase es muy larga, avisa y no
guarda nada. Las frases que la barrera ya tiene se saltean.
"""

import csv
import sys

from pydantic import TypeAdapter, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from conexion import SesionLocal
from modelos import Barrera, PalabraClave
from schemas import PalabraClave as TextoDePalabraClave

MAXIMO_POR_BARRERA = 15
validar_frase = TypeAdapter(TextoDePalabraClave)


def leer_planilla(ruta: str) -> dict[str, list[str]]:
    """Devuelve {nombre de la barrera en minúscula: [frases]}."""
    with open(ruta, encoding="utf-8-sig", newline="") as archivo:
        primera = archivo.readline()
        separador = ";" if primera.count(";") > primera.count(",") else ","
        archivo.seek(0)
        frases = {}
        for fila in csv.DictReader(archivo, delimiter=separador):
            nombre = (fila.get("nombre") or "").strip()
            if not nombre:
                continue
            frases[nombre.lower()] = [
                frase.strip()
                for frase in (fila.get("frases_de_aula") or "").split("|")
                if frase.strip()
            ]
    return frases


def agregar(frases_por_barrera: dict[str, list[str]]) -> None:
    errores = []
    nuevas = 0
    with SesionLocal() as sesion:
        consulta = select(Barrera).options(selectinload(Barrera.palabras_clave))
        barreras = {b.nombre.lower(): b for b in sesion.scalars(consulta).all()}
        for nombre, frases in frases_por_barrera.items():
            barrera = barreras.get(nombre)
            if barrera is None:
                errores.append(f"No existe la barrera «{nombre}»")
                continue
            ya_tiene = {clave.texto.lower() for clave in barrera.palabras_clave}
            for frase in frases:
                try:
                    frase = validar_frase.validate_python(frase)
                except ValidationError:
                    errores.append(f"«{frase}»: tiene que tener entre 2 y 40 letras")
                    continue
                if frase.lower() in ya_tiene:
                    continue
                if len(ya_tiene) >= MAXIMO_POR_BARRERA:
                    errores.append(
                        f"«{barrera.nombre}» ya tiene {MAXIMO_POR_BARRERA} palabras clave"
                    )
                    break
                barrera.palabras_clave.append(PalabraClave(texto=frase))
                ya_tiene.add(frase.lower())
                nuevas += 1

        if errores:
            sesion.rollback()
            print("No se guardó nada. Revisá esto en la planilla:")
            for error in errores:
                print(" -", error)
            sys.exit(1)
        sesion.commit()
    print(f"Listo: {nuevas} frases de aula nuevas.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python agregar_frases_de_aula.py frases-de-aula.csv")
        sys.exit(1)
    agregar(leer_planilla(sys.argv[1]))
