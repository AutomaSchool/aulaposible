import secrets
from datetime import UTC, datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    String,
    Table,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from conexion import Base

estrategia_barrera = Table(
    "estrategia_barrera",
    Base.metadata,
    Column(
        "estrategia_id",
        ForeignKey("estrategias.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "barrera_id",
        ForeignKey("barreras.id", ondelete="RESTRICT"),
        primary_key=True,
    ),
)


class Barrera(Base):
    __tablename__ = "barreras"
    __table_args__ = (
        CheckConstraint(
            "grupo IN ('En el aula', 'Actitudes y creencias', "
            "'Acceso y comunicación', 'Convivencia y entorno', "
            "'Grupos con más desventaja', 'Carencias', 'Escuela y sistema')",
            name="ck_barreras_grupo",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True)
    grupo: Mapped[str] = mapped_column(String(30))
    grupo_ver_tambien: Mapped[str | None] = mapped_column(String(30))
    descripcion: Mapped[str] = mapped_column(String(300))

    estrategias: Mapped[list["Estrategia"]] = relationship(
        secondary=estrategia_barrera,
        back_populates="barreras",
    )
    palabras_clave: Mapped[list["PalabraClave"]] = relationship(
        back_populates="barrera",
        cascade="all, delete-orphan",
    )


class PalabraClave(Base):
    __tablename__ = "palabras_clave"
    __table_args__ = (UniqueConstraint("barrera_id", "texto"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    barrera_id: Mapped[int] = mapped_column(
        ForeignKey("barreras.id", ondelete="CASCADE"),
        index=True,
    )
    texto: Mapped[str] = mapped_column(String(40))

    barrera: Mapped["Barrera"] = relationship(back_populates="palabras_clave")


class Estrategia(Base):
    __tablename__ = "estrategias"
    __table_args__ = (
        CheckConstraint(
            "principio IN ('Compromiso', 'Representación', 'Acción y expresión')",
            name="ck_estrategias_principio",
        ),
        CheckConstraint(
            "estado IN ('pendiente', 'publicado')",
            name="ck_estrategias_estado",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(120), unique=True)
    principio: Mapped[str] = mapped_column(String(30))
    necesita_recursos: Mapped[bool] = mapped_column()
    fundamento: Mapped[str] = mapped_column(String(1000))
    autora: Mapped[str] = mapped_column(String(80))
    estado: Mapped[str] = mapped_column(String(20), default="pendiente", index=True)

    barreras: Mapped[list["Barrera"]] = relationship(
        secondary=estrategia_barrera,
        back_populates="estrategias",
    )
    pasos: Mapped[list["Paso"]] = relationship(
        back_populates="estrategia",
        cascade="all, delete-orphan",
        order_by="Paso.orden",
    )
    fuentes: Mapped[list["Fuente"]] = relationship(
        back_populates="estrategia",
        cascade="all, delete-orphan",
    )


class Paso(Base):
    __tablename__ = "pasos"
    __table_args__ = (UniqueConstraint("estrategia_id", "orden"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    estrategia_id: Mapped[int] = mapped_column(
        ForeignKey("estrategias.id", ondelete="CASCADE"),
        index=True,
    )
    orden: Mapped[int] = mapped_column()
    texto: Mapped[str] = mapped_column(String(300))

    estrategia: Mapped["Estrategia"] = relationship(back_populates="pasos")


class Fuente(Base):
    __tablename__ = "fuentes"

    id: Mapped[int] = mapped_column(primary_key=True)
    estrategia_id: Mapped[int] = mapped_column(
        ForeignKey("estrategias.id", ondelete="CASCADE"),
        index=True,
    )
    texto: Mapped[str] = mapped_column(String(300))

    estrategia: Mapped["Estrategia"] = relationship(back_populates="fuentes")


class Propuesta(Base):
    __tablename__ = "propuestas"

    id: Mapped[int] = mapped_column(primary_key=True)
    estrategia_id: Mapped[int] = mapped_column(
        ForeignKey("estrategias.id", ondelete="CASCADE"),
        unique=True,
    )
    email: Mapped[str | None] = mapped_column(String(254))
    historia: Mapped[str] = mapped_column(String(1000))
    acepta_condiciones: Mapped[bool] = mapped_column()
    version_condiciones: Mapped[str] = mapped_column(String(10))
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    estrategia: Mapped["Estrategia"] = relationship()


class Contacto(Base):
    __tablename__ = "contactos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    version_texto: Mapped[str] = mapped_column(String(10))
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    token_baja: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        default=lambda: secrets.token_urlsafe(32),
    )

class Administradora(Base):
    __tablename__ = "administradoras"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(String(50), unique=True)
    hash_contrasena: Mapped[str] = mapped_column(String(60))
    intentos_fallidos: Mapped[int] = mapped_column(default=0)
    bloqueada_hasta: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )