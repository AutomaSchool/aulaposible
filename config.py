from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Lee las claves del cajón .env (en Render, de sus variables de entorno).

    Si falta una clave obligatoria, la API no arranca y avisa cuál falta.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    url_base_de_datos: str = "sqlite:///./aulaposible.db"
    clave_secreta: str = Field(min_length=32)
    minutos_del_token: int = Field(default=30, ge=5, le=480)


configuracion = Configuracion()
