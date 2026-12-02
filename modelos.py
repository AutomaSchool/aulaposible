
from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from conexion import Base


class Barrera(Base):
    __tablename__ = "barreras"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True)

    estrategias: Mapped[list["Estrategia"]] = relationship(back_populates="barrera")


class Estrategia(Base):
    __tablename__ = "estrategias"
    __table_args__ = (
        CheckConstraint(
            "principio IN ('Compromiso', 'Representación', 'Acción y expresión')",
            name="ck_estrategias_principio",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(120), unique=True)
    barrera_id: Mapped[int] = mapped_column(
        ForeignKey("barreras.id", ondelete="RESTRICT"),
        index=True,
    )
    principio: Mapped[str] = mapped_column(String(30))

    barrera: Mapped["Barrera"] = relationship(back_populates="estrategias")
    pasos: Mapped[list["Paso"]] = relationship(
        back_populates="estrategia",
        cascade="all, delete-orphan",
        order_by="Paso.orden",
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