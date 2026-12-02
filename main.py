from fastapi import FastAPI, HTTPException, Query

from schemas import EstrategiaCrear, EstrategiaRespuesta

app = FastAPI(
    title="AULAPOSIBLE",
    description="Estrategias para que todos aprendan",
    version="0.1.0",
)

# Lista temporal: se borra cada vez que se reinicia la app.
# Más adelante la reemplazamos por la base de datos.
estrategias = []


@app.get("/", tags=["General"])
def inicio():
    return {"estado": "ok", "mensaje": "AULAPOSIBLE está funcionando"}


@app.post("/estrategias", status_code=201, tags=["Estrategias"], response_model=EstrategiaRespuesta)
def crear_estrategia(estrategia: EstrategiaCrear):
    titulo_nuevo = estrategia.titulo.strip().lower()
    for existente in estrategias:
        if existente["titulo"].strip().lower() == titulo_nuevo:
            raise HTTPException(
                status_code=409,
                detail="Ya existe una estrategia con ese título",
            )

    nueva = estrategia.model_dump()
    nueva["id"] = len(estrategias) + 1
    estrategias.append(nueva)
    return nueva


@app.get("/estrategias", tags=["Estrategias"], response_model=list[EstrategiaRespuesta])
def listar_estrategias(barrera: str | None = Query(default=None, max_length=120)):
    if barrera is None:
        return estrategias

    encontradas = []
    for estrategia in estrategias:
        if barrera.lower() in estrategia["barrera"].lower():
            encontradas.append(estrategia)
    return encontradas