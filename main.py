from fastapi import FastAPI, Query

from schemas import EstrategiaCrear

app = FastAPI(
    title="AULAPOSIBLE",
    description="Estrategias para que todos aprendan",
    version="0.1.0",
)

# Lista temporal: se borra cada vez que se reinicia la app.
# Más adelante la reemplazamos por la base de datos.
estrategias = []


@app.get("/")
def inicio():
    return {"estado": "ok", "mensaje": "AULAPOSIBLE está funcionando"}


@app.post("/estrategias", status_code=201)
def crear_estrategia(estrategia: EstrategiaCrear):
    nueva = estrategia.model_dump()
    nueva["id"] = len(estrategias) + 1
    estrategias.append(nueva)
    return nueva

@app.get("/estrategias")
def listar_estrategias(barrera: str | None = Query(default=None, max_length=120)):
    if barrera is None:
        return estrategias

    encontradas = []
    for estrategia in estrategias:
        if barrera.lower() in estrategia["barrera"].lower():
            encontradas.append(estrategia)
    return encontradas