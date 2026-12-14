"""Repositorios: guardan y buscan objetos en las colecciones de ZODB."""

from BTrees.OOBTree import OOBTree


def _coleccion(raiz, nombre):
    """Devuelve la colección guardada en root; la crea si aún no existe."""
    if nombre not in raiz:
        raiz[nombre] = OOBTree()
    return raiz[nombre]


class RepositorioAutores:
    """Guarda autores usando su identificador como clave."""

    def __init__(self, raiz):
        self.autores = _coleccion(raiz, "autores")

    def agregar(self, autor):
        if autor.id_autor in self.autores:
            raise ValueError("Ya existe un autor con ese identificador.")
        self.autores[autor.id_autor] = autor

    def obtener(self, id_autor):
        return self.autores.get(id_autor)

    def listar(self):
        return list(self.autores.values())


class RepositorioLibros:
    """Guarda y busca libros identificados por su ISBN."""

    def __init__(self, raiz):
        self.libros = _coleccion(raiz, "libros")

    def agregar(self, libro):
        if libro.isbn in self.libros:
            raise ValueError("Ya existe un libro con ese ISBN.")
        self.libros[libro.isbn] = libro

    def buscar_por_isbn(self, isbn):
        return self.libros.get(isbn.strip())

    def buscar_por_titulo(self, texto):
        # Esta búsqueda recorre los libros; más adelante se añadirá un índice.
        texto = texto.strip().lower()
        return [
            libro
            for libro in self.libros.values()
            if texto in libro.titulo.lower()
        ]

    def buscar_por_autor(self, id_autor):
        id_autor = id_autor.strip().lower()
        return [
            libro
            for libro in self.libros.values()
            if libro.autor.id_autor == id_autor
        ]

    def listar(self):
        return list(self.libros.values())


class RepositorioEjemplares:
    """Guarda ejemplares usando su código como clave."""

    def __init__(self, raiz):
        self.ejemplares = _coleccion(raiz, "ejemplares")

    def agregar(self, ejemplar):
        if ejemplar.codigo in self.ejemplares:
            raise ValueError("Ya existe un ejemplar con ese código.")
        self.ejemplares[ejemplar.codigo] = ejemplar

    def obtener(self, codigo):
        return self.ejemplares.get(codigo.strip())

    def listar(self):
        return list(self.ejemplares.values())


class RepositorioSocios:
    """Guarda socios usando su identificador como clave."""

    def __init__(self, raiz):
        self.socios = _coleccion(raiz, "socios")

    def agregar(self, socio):
        if socio.id_socio in self.socios:
            raise ValueError("Ya existe un socio con ese identificador.")
        self.socios[socio.id_socio] = socio

    def obtener(self, id_socio):
        return self.socios.get(id_socio)

    def listar(self):
        return list(self.socios.values())


class RepositorioPrestamos:
    """Guarda préstamos y permite listar los que siguen abiertos o retrasados."""

    def __init__(self, raiz):
        self.prestamos = _coleccion(raiz, "prestamos")

    def agregar(self, prestamo):
        if prestamo.id_prestamo in self.prestamos:
            raise ValueError("Ya existe un préstamo con ese identificador.")
        self.prestamos[prestamo.id_prestamo] = prestamo

    def obtener(self, id_prestamo):
        return self.prestamos.get(id_prestamo)

    def listar(self):
        return list(self.prestamos.values())

    def listar_abiertos(self):
        return [prestamo for prestamo in self.prestamos.values() if prestamo.abierto]

    def listar_retrasados(self):
        return [prestamo for prestamo in self.prestamos.values() if prestamo.retrasado]
