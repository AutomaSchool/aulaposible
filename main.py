from fastapi import FastAPI

app = FastAPI(
    title="AULAPOSIBLE",
    description="Estrategias para que todos aprendan",
    version="0.1.0",
)


@app.get("/")
def inicio():
    return {"estado": "ok", "mensaje": "AULAPOSIBLE está funcionando"}