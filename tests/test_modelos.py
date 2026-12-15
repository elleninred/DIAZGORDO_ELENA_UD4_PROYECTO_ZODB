from datetime import date

import pytest

from app.modelos import Libro, Socio, Ejemplar, Prestamo, PrecioInvalido, Autor, SocioInactivo, EjemplarNoDisponible, \
    PRESTADO, DISPONIBLE
from app.repositorios import RepositorioLibros


def test_precio_invalido():
    autor = Autor("Elena Diaz")
    with pytest.raises(PrecioInvalido):
        Libro("1", "test", -1, autor)


def test_socio_inactivo():
    socio = Socio(1, "elena")
    socio.desactivar()

    autor = Autor("Autora")
    libro = Libro("1", "Libro de prueba", 10, autor)
    ejemplar = Ejemplar("E-1", libro)

    with pytest.raises(SocioInactivo):
        Prestamo("P-1", socio, [ejemplar], date.today())


def test_ejemplar_no_disponible():
    socio = Socio("1", "Elena")
    autor = Autor("Autora")
    libro = Libro("1", "Libro de prueba", 10, autor)
    ejemplar = Ejemplar("E-1", libro)

    Prestamo("P-1", socio, [ejemplar], date.today())

    with pytest.raises(EjemplarNoDisponible):
        Prestamo("P-2", socio, [ejemplar], date.today())

def test_registrar_prestamo_correctamente():
    socio = Socio("1", "Elena")
    autor = Autor("Autora")
    libro = Libro("1", "Libro de prueba", 10, autor)
    ejemplar = Ejemplar("E-1", libro)

    prestamo = Prestamo("P-1", socio, [ejemplar], date.today())

    assert prestamo.abierto
    assert prestamo.socio is socio
    assert ejemplar.estado == PRESTADO
    assert prestamo in socio.prestamos

def test_devolver_prestamo_correctamente():
    socio = Socio("1", "Elena")
    autor = Autor("Autora")
    libro = Libro("1", "Libro de prueba", 10, autor)
    ejemplar = Ejemplar("E-1", libro)

    prestamo = Prestamo("P-1", socio, [ejemplar], date.today())

    prestamo.devolver()

    assert not prestamo.abierto
    assert ejemplar.estado == DISPONIBLE
    assert prestamo.fecha_devolucion == date.today()

def test_isbn_duplicado():
    raiz = {}

    libros = RepositorioLibros(raiz)

    autor = Autor("autora")

    libro1 = Libro("1", "primer libro", 10, autor)
    libros.agregar(libro1)

    libro2 = Libro("1", "otro libro", 12, autor)

    with pytest.raises(ValueError, match="ISBN"):
        libros.agregar(libro2)