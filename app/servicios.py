"""Servicios: coordinan las operaciones de la biblioteca."""

from decimal import Decimal, InvalidOperation

from app.modelos import (
    Autor,
    Ejemplar,
    Libro,
    PrecioInvalido,
    Prestamo,
    Socio,
)


class AutorNoEncontrado(Exception):
    pass


class LibroNoEncontrado(Exception):
    pass


class EjemplarNoEncontrado(Exception):
    pass


class SocioNoEncontrado(Exception):
    pass


class PrestamoNoEncontrado(Exception):
    pass


class CatalogoServicio:
    """Coordina las operaciones de autores, libros y ejemplares."""

    def __init__(self, uow):
        self.uow = uow

    def crear_autor(self, nombre):
        with self.uow:
            autor = Autor(nombre)
            self.uow.autores.agregar(autor)
        return autor

    def crear_libro(self, isbn, titulo, precio, id_autor):
        with self.uow:
            # Buscamos el autor antes de crear el libro para comprobar que existe.
            autor = self.uow.autores.obtener(id_autor)
            if autor is None:
                raise AutorNoEncontrado("No existe ese autor.")

            libro = Libro(isbn, titulo, precio, autor)
            self.uow.libros.agregar(libro)
        return libro

    def crear_ejemplar(self, codigo, isbn):
        with self.uow:
            libro = self.uow.libros.buscar_por_isbn(isbn)
            if libro is None:
                raise LibroNoEncontrado("No existe ese libro.")

            ejemplar = Ejemplar(codigo, libro)
            self.uow.ejemplares.agregar(ejemplar)
        return ejemplar

    def modificar_libro(self, isbn, titulo=None, precio=None, id_autor=None):
        """Cambia los datos indicados y mantiene la relación con el autor."""
        with self.uow:
            libro = self.uow.libros.buscar_por_isbn(isbn)
            if libro is None:
                raise LibroNoEncontrado("No existe ese libro.")

            if titulo is not None:
                self.uow.libros.cambiar_titulo(libro, titulo)

            if precio is not None:
                try:
                    nuevo_precio = Decimal(str(precio))
                except (InvalidOperation, TypeError, ValueError):
                    raise PrecioInvalido("El precio debe ser un número válido.") from None

                if not nuevo_precio.is_finite() or nuevo_precio < 0:
                    raise PrecioInvalido("El precio debe ser finito y no negativo.")
                libro.precio = nuevo_precio

            if id_autor is not None:
                nuevo_autor = self.uow.autores.obtener(id_autor)
                if nuevo_autor is None:
                    raise AutorNoEncontrado("No existe ese autor.")
                self.uow.libros.cambiar_autor(libro, nuevo_autor)

        return libro

    def desactivar_libro(self, isbn):
        with self.uow:
            libro = self.uow.libros.buscar_por_isbn(isbn)
            if libro is None:
                raise LibroNoEncontrado("No existe ese libro.")
            self.uow.libros.desactivar(libro)

    def buscar_libro_por_isbn(self, isbn):
        return self.uow.libros.buscar_por_isbn(isbn)

    def buscar_libros_por_titulo(self, texto):
        return self.uow.libros.buscar_por_titulo(texto)

    def buscar_libros_por_autor(self, id_autor):
        return self.uow.libros.buscar_por_autor(id_autor)

    def listar_libros(self):
        return self.uow.libros.listar()


class SociosServicio:
    """Coordina las altas, búsquedas y cambios de estado de socios."""

    def __init__(self, uow):
        self.uow = uow

    def crear_socio(self, id_socio, nombre):
        with self.uow:
            socio = Socio(id_socio, nombre)
            self.uow.socios.agregar(socio)
        return socio

    def buscar_socio(self, id_socio):
        return self.uow.socios.obtener(id_socio)

    def listar_socios(self):
        return self.uow.socios.listar()

    def cambiar_estado(self, id_socio, activo):
        with self.uow:
            socio = self.uow.socios.obtener(id_socio)
            if socio is None:
                raise SocioNoEncontrado("No existe ese socio.")

            if activo:
                socio.activar()
            else:
                socio.desactivar()


class PrestamosServicio:
    """Coordina préstamos y devoluciones en una sola transacción."""

    def __init__(self, uow):
        self.uow = uow

    def registrar_prestamo(self, id_prestamo, id_socio, codigos_ejemplares, fecha_limite):
        with self.uow:
            # Buscamos al socio y todas las copias antes de registrar el préstamo.
            socio = self.uow.socios.obtener(id_socio)
            if socio is None:
                raise SocioNoEncontrado("No existe ese socio.")

            codigos_ejemplares = list(codigos_ejemplares)
            if len(codigos_ejemplares) != len(set(codigos_ejemplares)):
                raise ValueError("No repitas el mismo ejemplar en el préstamo.")

            ejemplares = []
            for codigo in codigos_ejemplares:
                ejemplar = self.uow.ejemplares.obtener(codigo)
                if ejemplar is None:
                    raise EjemplarNoEncontrado(f"No existe el ejemplar {codigo}.")
                ejemplares.append(ejemplar)

            prestamo = Prestamo(id_prestamo, socio, ejemplares, fecha_limite)
            self.uow.prestamos.agregar(prestamo)
        return prestamo

    def devolver_prestamo(self, id_prestamo):
        with self.uow:
            prestamo = self.uow.prestamos.obtener(id_prestamo)
            if prestamo is None:
                raise PrestamoNoEncontrado("No existe ese préstamo.")
            prestamo.devolver()

    def listar_prestamos_abiertos(self):
        return self.uow.prestamos.listar_abiertos()

    def listar_prestamos_retrasados(self):
        return self.uow.prestamos.listar_retrasados()
