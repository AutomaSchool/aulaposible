from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import configuracion

URL_BASE_DE_DATOS = configuracion.url_base_de_datos
ES_SQLITE = URL_BASE_DE_DATOS.startswith("sqlite")

# pool_pre_ping: antes de usar una conexión guardada, la API pregunta
# «¿seguís ahí?». Neon se duerme a los 5 minutos sin uso y corta las
# conexiones; sin esta pregunta, la primera visita después daba error 500.
# hide_parameters: si hay un error, el registro no copia los datos de la
# consulta (por ejemplo, un email o un usuario). Cuida RNF-08.
engine = create_engine(
    URL_BASE_DE_DATOS,
    connect_args={"check_same_thread": False} if ES_SQLITE else {},
    pool_pre_ping=True,
    hide_parameters=True,
)


@event.listens_for(engine, "connect")
def activar_reglas_de_sqlite(conexion, _registro):
    if ES_SQLITE:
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

