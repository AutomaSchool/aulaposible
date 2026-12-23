"""Actualiza las estrategias que ya están en la base con lo que dice la planilla.

Uso (en la terminal bash, con el .venv activado):
    python actualizar_estrategias.py estrategias.csv

- Sirve para corregir una estrategia ya cargada: se cambia la planilla
  y se corre este programa.
- Busca cada estrategia por su título exacto. Cambia barreras, principio,
  pasos, recursos, fundamento, fuentes y autora.
- NO cambia si está publicada o pendiente, y NO crea estrategias nuevas
  (para eso está cargar_estrategias.py).
- Revisa TODAS las filas antes de guardar (todo o nada).
"""

import sys

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from cargar_estrategias import barreras_de_la_base, leer_planilla
from conexion import SesionLocal
from modelos import Barrera, Estrategia, Fuente, Paso


def como_esta(estrategia: Estrategia) -> tuple:
    """Lo que hoy tiene guardado una estrategia, para comparar."""
    return (
        sorted(barrera.id for barrera in estrategia.barreras),
        estrategia.principio,
        [paso.texto for paso in sorted(estrategia.pasos, key=lambda p: p.orden)],
        estrategia.necesita_recursos,
        estrategia.fundamento,
        [fuente.texto for fuente in estrategia.fuentes],
        estrategia.autora,
    )


def actualizar(estrategias) -> None:
    cambiadas = 0
    iguales = 0
    no_estan = []
    with SesionLocal() as sesion:
        consulta = select(Estrategia).options(
            selectinload(Estrategia.barreras),
            selectinload(Estrategia.pasos),
            selectinload(Estrategia.fuentes),
        )
        guardadas = {e.titulo.lower(): e for e in sesion.scalars(consulta)}
        for nueva, _publicar in estrategias:
            estrategia = guardadas.get(nueva.titulo.lower())
            if estrategia is None:
                no_estan.append(nueva.titulo)
                continue
            deseado = (
                sorted(nueva.barreras),
                nueva.principio,
                list(nueva.pasos),
                nueva.necesita_recursos,
                nueva.fundamento,
                list(nueva.fuentes),
                nueva.autora,
            )
            if como_esta(estrategia) == deseado:
                iguales += 1
                continue
            estrategia.barreras = list(
                sesion.scalars(select(Barrera).where(Barrera.id.in_(nueva.barreras)))
            )
            estrategia.principio = nueva.principio
            estrategia.necesita_recursos = nueva.necesita_recursos
            estrategia.fundamento = nueva.fundamento
            estrategia.autora = nueva.autora
            # Se borran los pasos y fuentes viejos y se guardan los nuevos.
            estrategia.pasos.clear()
            estrategia.fuentes.clear()
            sesion.flush()
            estrategia.pasos.extend(
                Paso(orden=orden, texto=texto)
                for orden, texto in enumerate(nueva.pasos, start=1)
            )
            estrategia.fuentes.extend(Fuente(texto=texto) for texto in nueva.fuentes)
            cambiadas += 1
        sesion.commit()
    print(f"Listo: {cambiadas} estrategias actualizadas, {iguales} sin cambios.")
    if no_estan:
        print("Estas no están en la base (cargalas con cargar_estrategias.py):")
        for titulo in no_estan:
            print(" -", titulo)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python actualizar_estrategias.py estrategias.csv")
        sys.exit(1)
    actualizar(leer_planilla(sys.argv[1], barreras_de_la_base()))
