from typing import Annotated, Literal

from pydantic import BaseModel, Field

Principio = Literal["Compromiso", "Representación", "Acción y expresión"]

Paso = Annotated[str, Field(min_length=3, max_length=300)]


class EstrategiaCrear(BaseModel):
    titulo: str = Field(min_length=5, max_length=120)
    barrera: str = Field(min_length=3, max_length=120)
    principio: Principio
    pasos: list[Paso] = Field(min_length=1, max_length=10)


class EstrategiaRespuesta(EstrategiaCrear):
    id: int

