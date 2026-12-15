from datetime import date

from app.modelos import Autor, DISPONIBLE, Ejemplar, Libro, PRESTADO, Socio
from app.servicios import PrestamosServicio
from app.uow import UnidadDeTrabajo
from migraciones.migrar_v2 import migrar

from app.modelos import Autor,  Ejemplar, Libro, Prestamo, PRESTADO, Socio

def test_prestamo_persiste_al_reabrir(tmp_path):
    ruta = tmp_path / "prueba.fs"

    uow = UnidadDeTrabajo(ruta)

    with uow:
        autor = Autor("autora")
        uow.autores.agregar(autor)

        libro = Libro("1", "libro de prueba", 10, autor)
        uow.libros.agregar(libro)

        ejemplar = Ejemplar("E-1", libro)

        uow.ejemplares.agregar(ejemplar)

        socio = Socio("1","Elena")
        uow.socios.agregar(socio)

        prestamo = Prestamo("P-1", socio, [ejemplar], date.today())
        uow.prestamos.agregar(prestamo)

    uow.close()

    uow = UnidadDeTrabajo(ruta)

    try:
        prestamo = uow.prestamos.obtener("P-1")
        ejemplar = uow.ejemplares.obtener("E-1")

        assert prestamo is not None
        assert prestamo.abierto
        assert ejemplar.estado == PRESTADO

    finally:
        uow.close()

def test_cambiar_titulo_actualiza_indice(tmp_path):
    uow = UnidadDeTrabajo(tmp_path / "indices.fs")

    with uow:
        autor = Autor("Autora")
        uow.autores.agregar(autor)
        libro = Libro("1", "Titulo viejo", 10, autor)
        uow.libros.agregar(libro)

    with uow:
        libro = uow.libros.buscar_por_isbn("1")
        uow.libros.cambiar_titulo(libro, "Titulo nuevo")

    assert "titulo viejo" not in uow.libros.libros_por_titulo
    assert uow.libros.buscar_por_titulo("titulo nuevo")[0].isbn == "1"

    uow.close()

def test_cambiar_autor_actualiza_indice(tmp_path):
    uow = UnidadDeTrabajo(tmp_path / "indices.fs")

    with uow:
        autor_viejo = Autor("Autor viejo")
        autor_nuevo = Autor("Autor nuevo")
        uow.autores.agregar(autor_viejo)
        uow.autores.agregar(autor_nuevo)

        libro = Libro("1", "Titulo", 10, autor_viejo)
        uow.libros.agregar(libro)

    with uow:
        libro = uow.libros.buscar_por_isbn("1")
        autor_nuevo = uow.autores.obtener("autor nuevo")
        uow.libros.cambiar_autor(libro, autor_nuevo)

    assert "autor viejo" not in uow.libros.libros_por_autor
    assert uow.libros.buscar_por_autor("autor nuevo")[0].isbn == "1"

    uow.close()


import pytest

def test_abort_descarta_cambios(tmp_path):
    uow = UnidadDeTrabajo(tmp_path / "abort.fs")

    try:
        # Guardamos un ejemplar disponible.
        with uow:
            autor = Autor("Autora")
            libro = Libro("1", "Libro de prueba", 10, autor)
            ejemplar = Ejemplar("E-1", libro)

            uow.autores.agregar(autor)
            uow.libros.agregar(libro)
            uow.ejemplares.agregar(ejemplar)

        # Simulamos un error después de cambiar el estado.
        with pytest.raises(ValueError):
            with uow:
                ejemplar = uow.ejemplares.obtener("E-1")
                ejemplar.estado = PRESTADO
                raise ValueError("Fallo simulado")

        # El cambio se ha deshecho.
        assert uow.ejemplares.obtener("E-1").estado == DISPONIBLE
    finally:
        uow.close()



def test_prestar_y_devolver_en_zodb(tmp_path):
    uow = UnidadDeTrabajo(tmp_path / "prestamo.fs")

    try:
        with uow:
            autor = Autor("Autora")
            libro = Libro("1", "Libro de prueba", 10, autor)
            ejemplar = Ejemplar("E-1", libro)
            socio = Socio("S-1", "Elena")

            uow.autores.agregar(autor)
            uow.libros.agregar(libro)
            uow.ejemplares.agregar(ejemplar)
            uow.socios.agregar(socio)

        prestamos = PrestamosServicio(uow)

        prestamos.registrar_prestamo("P-1", "S-1", ["E-1"], date.today())
        assert uow.ejemplares.obtener("E-1").estado == PRESTADO

        prestamos.devolver_prestamo("P-1")
        assert uow.ejemplares.obtener("E-1").estado == DISPONIBLE
        assert uow.prestamos.obtener("P-1").fecha_devolucion == date.today()
    finally:
        uow.close()

def test_migrar_libro_antiguo(tmp_path):
    ruta_v1 = tmp_path / "biblioteca_v1.fs"
    ruta_v2 = tmp_path / "biblioteca_v2.fs"

    uow = UnidadDeTrabajo(ruta_v1)
    try:
        with uow:
            autor = Autor("Autora")
            libro = Libro("1", "Libro antiguo", 10, autor)
            uow.autores.agregar(autor)
            uow.libros.agregar(libro)

            # Simulamos un libro guardado antes de que existiera "activo".
            del libro.activo
    finally:
        uow.close()

    cantidad = migrar(ruta_v1, ruta_v2)
    assert cantidad == 1

    uow_migrado = UnidadDeTrabajo(ruta_v2)
    try:
        libro_migrado = uow_migrado.libros.buscar_por_isbn("1")
        assert libro_migrado.activo is True
    finally:
        uow_migrado.close()