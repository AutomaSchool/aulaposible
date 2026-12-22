from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from conexion import obtener_sesion
from config import configuracion
from modelos import Administradora

RONDAS = 12  # factor de costo, como en la clase del 25-11
LARGO_MAXIMO_EN_BYTES = 72  # límite de bcrypt
ALGORITMO = "HS256"


def cifrar_contrasena(contrasena: str) -> str:
    """Convierte la contraseña en un hash bcrypt (con sal) para guardarlo."""
    hash_en_bytes = bcrypt.hashpw(
        contrasena.encode("utf-8"), bcrypt.gensalt(rounds=RONDAS)
    )
    return hash_en_bytes.decode("utf-8")


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Compara una contraseña con el hash guardado. Devuelve True o False."""
    en_bytes = contrasena.encode("utf-8")
    if len(en_bytes) > LARGO_MAXIMO_EN_BYTES:
        return False
    return bcrypt.checkpw(en_bytes, hash_guardado.encode("utf-8"))


# Hash de una contraseña inventada: se usa cuando el usuario no existe,
# para que el login tarde siempre lo mismo (clase del 25-11).
HASH_DE_RELLENO = cifrar_contrasena("relleno-para-igualar-los-tiempos")


def crear_token(usuario: str) -> str:
    """Arma el «pase» firmado con la clave secreta. Vence solo."""
    ahora = datetime.now(UTC)
    datos = {
        "sub": usuario,
        "iat": ahora,
        "exp": ahora + timedelta(minutes=configuracion.minutos_del_token),
    }
    return jwt.encode(datos, configuracion.clave_secreta, algorithm=ALGORITMO)


def leer_token(token: str) -> str | None:
    """Devuelve el usuario del pase, o None si es falso o está vencido."""
    try:
        datos = jwt.decode(
            token,
            configuracion.clave_secreta,
            algorithms=[ALGORITMO],
            options={"require": ["exp", "sub"]},
        )
    except jwt.InvalidTokenError:
        return None
    return datos["sub"]


esquema_bearer = HTTPBearer(auto_error=False)


def administradora_actual(
    credenciales: Annotated[
        HTTPAuthorizationCredentials | None, Depends(esquema_bearer)
    ],
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> Administradora:
    """Portero de las ventanillas de la administradora: pide un pase válido."""
    sin_permiso = HTTPException(
        status_code=401,
        detail="Necesitás iniciar sesión",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credenciales is None:
        raise sin_permiso
    usuario = leer_token(credenciales.credentials)
    if usuario is None:
        raise sin_permiso
    administradora = sesion.scalar(
        select(Administradora).where(Administradora.usuario == usuario)
    )
    if administradora is None:
        raise sin_permiso
    return administradora


AdministradoraActual = Annotated[Administradora, Depends(administradora_actual)]
