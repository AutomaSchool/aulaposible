from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

URL_BASE_DE_DATOS = "sqlite:///./aulaposible.db"

engine = create_engine(
    URL_BASE_DE_DATOS,
    connect_args={"check_same_thread": False},
)

SesionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass