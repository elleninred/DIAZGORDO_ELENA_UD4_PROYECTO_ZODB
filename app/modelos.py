from datetime import datetime, date

from sqlalchemy import String, ForeignKey, Integer, DateTime, Date
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass

class Autor(Base):
    __tablename__ = "autores"

    id_autor: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    apellidos: Mapped[str] = mapped_column(String(150))

    libros: Mapped[list["Libro"]] = relationship(back_populates="autor")

    def __repr__(self) -> str:
        return (
            f"Autor(id_autor={self.id_autor!r}, "
            f"nombre={self.nombre!r}, apellidos={self.apellidos!r})"
        )

class Ejemplar(Base):
    __tablename__ = "ejemplares"

    id_ejemplar: Mapped[int] = mapped_column(primary_key=True)
    id_libro: Mapped[int] = mapped_column(ForeignKey("libros.id_libro"))
    codigo_inventario: Mapped[int] = mapped_column(Integer, unique=True)
    ubicacion: Mapped[str] = mapped_column(String(40))
    estado: Mapped[str] = mapped_column(String(20), default="DISPONIBLE")
    fecha_alta: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    libro: Mapped["Libro"] = relationship(back_populates="ejemplares")
    prestamos: Mapped[list["Prestamo"]] = relationship(
        secondary="prestamo_ejemplares",
        back_populates="ejemplares",
    )

    def __repr__(self) -> str:
        return (
            f"Ejemplar(id_ejemplar={self.id_ejemplar!r}, id_libro={self.id_libro!r}, "
            f"codigo_inventario={self.codigo_inventario!r}, estado={self.estado!r})"
        )

class Libro(Base):
    __tablename__ = "libros"

    id_libro: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[str] = mapped_column(String(20), unique=True)
    titulo: Mapped[str] = mapped_column(String(200))
    precio: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    id_autor: Mapped[int] = mapped_column(ForeignKey("autores.id_autor"))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    observaciones: Mapped[str | None] = mapped_column(String(500), nullable=True)

    autor: Mapped["Autor"] = relationship(back_populates="libros")
    ejemplares: Mapped[list["Ejemplar"]] = relationship(back_populates="libro")

    def __repr__(self) -> str:
        return (
            f"Libro(id_libro={self.id_libro!r}, isbn={self.isbn!r}, "
            f"titulo={self.titulo!r}, precio={self.precio!r}, activo={self.activo!r})"
        )
class Prestamo(Base):
    __tablename__ = "prestamos"

    id_prestamo: Mapped[int] = mapped_column(primary_key=True)
    id_socio: Mapped[int] = mapped_column(ForeignKey("socios.id_socio"))
    fecha_prestamo: Mapped[date] = mapped_column(Date)
    fecha_limite: Mapped[date] = mapped_column(Date)
    fecha_devolucion: Mapped[date | None] = mapped_column(Date, nullable=True)

    socio: Mapped["Socio"] = relationship(back_populates="prestamos")
    ejemplares: Mapped[list["Ejemplar"]] = relationship(
        secondary=prestamo_ejemplares,
        back_populates="prestamos",
    )

    def __repr__(self) -> str:
        return (
            f"Prestamo(id_prestamo={self.id_prestamo!r}, id_socio={self.id_socio!r}, "
            f"fecha_prestamo={self.fecha_prestamo!r}, fecha_limite={self.fecha_limite!r}, "
            f"fecha_devolucion={self.fecha_devolucion!r})"
        )
