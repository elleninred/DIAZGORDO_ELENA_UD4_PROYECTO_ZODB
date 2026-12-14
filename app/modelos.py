"""Modelos persistentes de la biblioteca."""

from datetime import date
from decimal import Decimal, InvalidOperation

from persistent import Persistent
from persistent.list import PersistentList


DISPONIBLE = "DISPONIBLE"
PRESTADO = "PRESTADO"


class PrecioInvalido(ValueError):
    pass


class SocioInactivo(Exception):
    pass


class EjemplarNoDisponible(Exception):
    pass


class PrestamoYaDevuelto(Exception):
    pass


class Autor(Persistent):
    def __init__(self, nombre_completo):
        self.nombre_completo = nombre_completo.strip()
        # El nombre en minúsculas sirve como identificador sencillo del autor.
        self.id_autor = self.nombre_completo.lower()
        # PersistentList permite que ZODB detecte cambios en esta colección.
        self.libros = PersistentList()

    def agregar_libro(self, libro):
        libro.cambiar_autor(self)


class Libro(Persistent):
    def __init__(self, isbn, titulo, precio, autor):
        self.isbn = isbn.strip()
        self.titulo = titulo.strip()

        try:
            self.precio = Decimal(str(precio))
        except (InvalidOperation, TypeError, ValueError):
            raise PrecioInvalido("El precio debe ser un número válido.") from None

        if not self.precio.is_finite() or self.precio < 0:
            raise PrecioInvalido("El precio debe ser finito y no negativo.")

        self.activo = True
        self.autor = None
        self.ejemplares = PersistentList()
        self.cambiar_autor(autor)

    def cambiar_autor(self, nuevo_autor):
        # Actualizamos los dos extremos de la relación Libro-Autor.
        if self.autor is not None:
            self.autor.libros.remove(self)

        self.autor = nuevo_autor
        if self not in nuevo_autor.libros:
            nuevo_autor.libros.append(self)

    def agregar_ejemplar(self, ejemplar):
        # Si el ejemplar cambia de libro, quitamos la relación anterior.
        if ejemplar.libro is not None:
            ejemplar.libro.ejemplares.remove(ejemplar)

        ejemplar.libro = self
        self.ejemplares.append(ejemplar)

    def desactivar(self):
        self.activo = False


class Ejemplar(Persistent):
    def __init__(self, codigo, libro):
        self.codigo = codigo.strip()
        self.estado = DISPONIBLE
        self.libro = None
        libro.agregar_ejemplar(self)


class Socio(Persistent):
    def __init__(self, id_socio, nombre):
        self.id_socio = id_socio
        self.nombre = nombre.strip()
        self.activo = True
        self.prestamos = PersistentList()

    def activar(self):
        self.activo = True

    def desactivar(self):
        self.activo = False


class Prestamo(Persistent):
    def __init__(self, id_prestamo, socio, ejemplares, fecha_limite):
        # Primero validamos to do; después cambiamos los ejemplares a PRESTADO.
        if not socio.activo:
            raise SocioInactivo("El socio está inactivo.")

        ejemplares = list(ejemplares)
        if len(ejemplares) == 0:
            raise ValueError("El préstamo debe incluir al menos un ejemplar.")

        for ejemplar in ejemplares:
            if ejemplar.estado != DISPONIBLE:
                raise EjemplarNoDisponible(
                    f"El ejemplar {ejemplar.codigo} no está disponible."
                )

        self.id_prestamo = id_prestamo
        self.socio = socio
        self.ejemplares = PersistentList(ejemplares)
        self.fecha_prestamo = date.today()
        self.fecha_limite = fecha_limite
        self.fecha_devolucion = None

        socio.prestamos.append(self)
        for ejemplar in self.ejemplares:
            ejemplar.estado = PRESTADO

    @property
    def abierto(self):
        return self.fecha_devolucion is None

    @property
    def retrasado(self):
        return self.abierto and self.fecha_limite < date.today()

    def devolver(self):
        # Una devolución cierra el préstamo y libera todos sus ejemplares.
        if not self.abierto:
            raise PrestamoYaDevuelto("El préstamo ya se había devuelto.")

        self.fecha_devolucion = date.today()
        for ejemplar in self.ejemplares:
            ejemplar.estado = DISPONIBLE
