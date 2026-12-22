from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Lee las claves del cajón .env (en Render, de sus variables de entorno).

    Si falta una clave obligatoria, la API no arranca y avisa cuál falta.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    url_base_de_datos: str = "sqlite:///./aulaposible.db"
    clave_secreta: str = Field(min_length=32)
    minutos_del_token: int = Field(default=30, ge=5, le=480)

    @field_validator("url_base_de_datos")
    @classmethod
    def usar_psycopg(cls, url: str) -> str:
        """Neon da la dirección como «postgresql://...».

        Le agregamos «+psycopg» para que SQLAlchemy use la librería psycopg
        (versión 3), que es la que instalamos para hablar con PostgreSQL.
        """
        for inicio in ("postgresql://", "postgres://"):
            if url.startswith(inicio):
                return "postgresql+psycopg://" + url.removeprefix(inicio)
        return url


configuracion = Configuracion()

