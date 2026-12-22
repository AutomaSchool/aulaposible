"""Crea la única cuenta de administradora. Se usa una sola vez:

    python crear_administradora.py

La contraseña no se ve al escribirla y nunca se guarda tal cual:
se guarda su hash bcrypt.
"""

from getpass import getpass

from sqlalchemy import func, select

from conexion import SesionLocal
from modelos import Administradora
from seguridad import cifrar_contrasena

LARGO_MINIMO = 12
LARGO_MAXIMO_EN_BYTES = 72  # límite de bcrypt


def pedir_contrasena() -> str:
    while True:
        contrasena = getpass("Contraseña (no se ve mientras escribís): ")
        if len(contrasena) < LARGO_MINIMO:
            print(f"Tiene que tener al menos {LARGO_MINIMO} caracteres.")
            continue
        if len(contrasena.encode("utf-8")) > LARGO_MAXIMO_EN_BYTES:
            print("Es demasiado larga. Probá con una más corta.")
            continue
        if getpass("Repetila: ") != contrasena:
            print("No coinciden. Probemos de nuevo.")
            continue
        return contrasena


def main() -> None:
    with SesionLocal() as sesion:
        if sesion.scalar(select(func.count(Administradora.id))):
            print("Ya existe una administradora. No se crea otra.")
            return

        usuario = input("Usuario: ").strip()
        if not 3 <= len(usuario) <= 50:
            print("El usuario tiene que tener entre 3 y 50 caracteres.")
            return

        contrasena = pedir_contrasena()
        sesion.add(
            Administradora(
                usuario=usuario,
                hash_contrasena=cifrar_contrasena(contrasena),
            )
        )
        sesion.commit()
        print(f"Listo: se creó la administradora «{usuario}».")


if __name__ == "__main__":
    main()
