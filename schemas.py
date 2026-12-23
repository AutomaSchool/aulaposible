from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Principio = Literal["Compromiso", "Representación", "Acción y expresión"]

Paso = Annotated[str, Field(min_length=3, max_length=300)]

Estado = Literal["pendiente", "publicado"]

Fuente = Annotated[str, Field(min_length=5, max_length=300)]

Grupo = Literal[
    "En el aula",
    "Actitudes y creencias",
    "Acceso y comunicación",
    "Convivencia y entorno",
    "Grupos con más desventaja",
    "Carencias",
    "Escuela y sistema",
]

PalabraClave = Annotated[str, Field(min_length=2, max_length=40)]


class BarreraCrear(BaseModel):
    nombre: str = Field(min_length=3, max_length=120)
    grupo: Grupo
    grupo_ver_tambien: Grupo | None = None
    descripcion: str = Field(min_length=10, max_length=300)
    palabras_clave: list[PalabraClave] = Field(max_length=15)


class BarreraRespuesta(BarreraCrear):
    id: int


class EstrategiaCrear(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    titulo: str = Field(min_length=5, max_length=120)
    barreras: list[int] = Field(min_length=1, max_length=5)
    principio: Principio
    pasos: list[Paso] = Field(min_length=1, max_length=10)
    necesita_recursos: bool
    fundamento: str = Field(min_length=10, max_length=1000)
    fuentes: list[Fuente] = Field(min_length=1, max_length=10)
    autora: str = Field(min_length=2, max_length=80)


class EstrategiaRespuesta(EstrategiaCrear):
    id: int
    estado: Estado


class PropuestaCrear(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    estrategia: EstrategiaCrear
    email: str = Field(
        min_length=6,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    historia: str = Field(min_length=10, max_length=1000)
    acepta_condiciones: bool
    quiere_contacto: bool = False
    sitio_web: str = Field(default="", max_length=200)

    @field_validator("historia")
    @classmethod
    def historia_hasta_100_palabras(cls, valor: str) -> str:
        if len(valor.split()) > 100:
            raise ValueError("La historia puede tener hasta 100 palabras.")
        return valor

    @field_validator("acepta_condiciones")
    @classmethod
    def debe_aceptar_condiciones(cls, valor: bool) -> bool:
        if not valor:
            raise ValueError("Hay que aceptar las Condiciones de aporte.")
        return valor


class PropuestaRespuesta(BaseModel):
    mensaje: str


class BarreraResumen(BaseModel):
    id: int
    nombre: str


class GrupoDeBarreras(BaseModel):
    grupo: Grupo
    barreras: list[BarreraRespuesta]
    ver_tambien: list[BarreraResumen]


class EstrategiaResumen(BaseModel):
    id: int
    titulo: str
    principio: Principio
    necesita_recursos: bool


class BarreraEncontrada(BaseModel):
    """Una situación (barrera) que coincide con lo que escribió la colega."""

    id: int
    nombre: str
    descripcion: str
    estrategias: list[EstrategiaResumen]


class EstrategiaFicha(BaseModel):
    id: int
    titulo: str
    barreras: list[BarreraResumen]
    principio: Principio
    pasos: list[str]
    necesita_recursos: bool
    fundamento: str
    fuentes: list[str]
    autora: str


class LoginDatos(BaseModel):
    usuario: str = Field(min_length=1, max_length=50)
    contrasena: str = Field(min_length=1, max_length=72)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PropuestaPendiente(BaseModel):
    """Solo para la administradora: incluye el email de la colega."""

    id: int
    fecha: datetime
    email: str | None
    historia: str
    version_condiciones: str
    estrategia: EstrategiaRespuesta


class ContactoAdmin(BaseModel):
    """Solo para la administradora: la lista de contactos."""

    id: int
    nombre: str
    email: str
    fecha: datetime
    version_texto: str
