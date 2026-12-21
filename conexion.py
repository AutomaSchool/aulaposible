from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

URL_BASE_DE_DATOS = "sqlite:///./aulaposible.db"

engine = create_engine(
    URL_BASE_DE_DATOS,
    connect_args={"check_same_thread": False},
)


@event.listens_for(engine, "connect")
def activar_reglas_de_sqlite(conexion, _registro):
    if URL_BASE_DE_DATOS.startswith("sqlite"):
        cursor = conexion.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SesionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def obtener_sesion():
    sesion = SesionLocal()
    try:
        yield sesion
    finally:
        sesion.close()
