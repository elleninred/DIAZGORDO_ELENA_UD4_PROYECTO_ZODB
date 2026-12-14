"""Repositorios: guardan y buscan objetos en las colecciones de ZODB."""

from BTrees.OOBTree import OOBTree
from persistent.list import PersistentList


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

        # Cada índice guarda una clave y la lista de ISBN que coinciden.
        crear_indice_titulo = "libros_por_titulo" not in raiz
        crear_indice_autor = "libros_por_autor" not in raiz
        self.libros_por_titulo = _coleccion(raiz, "libros_por_titulo")
        self.libros_por_autor = _coleccion(raiz, "libros_por_autor")

        # Si es la primera vez que existen los índices, los rellenamos
        # con los libros que ya estuvieran guardados.
        if crear_indice_titulo or crear_indice_autor:
            for libro in self.libros.values():
                if not libro.activo:
                    continue
                if crear_indice_titulo:
                    self._agregar_a_indice(
                        self.libros_por_titulo,
                        self._normalizar_titulo(libro.titulo),
                        libro.isbn,
                    )
                if crear_indice_autor:
                    self._agregar_a_indice(
                        self.libros_por_autor,
                        libro.autor.id_autor,
                        libro.isbn,
                    )

    @staticmethod
    def _normalizar_titulo(titulo):
        return " ".join(titulo.strip().lower().split())

    @staticmethod
    def _agregar_a_indice(indice, clave, isbn):
        if clave not in indice:
            indice[clave] = PersistentList()
        if isbn not in indice[clave]:
            indice[clave].append(isbn)

    @staticmethod
    def _quitar_de_indice(indice, clave, isbn):
        if clave in indice and isbn in indice[clave]:
            indice[clave].remove(isbn)
            if len(indice[clave]) == 0:
                del indice[clave]

    def agregar(self, libro):
        if libro.isbn in self.libros:
            raise ValueError("Ya existe un libro con ese ISBN.")
        self.libros[libro.isbn] = libro
        self._agregar_a_indice(
            self.libros_por_titulo,
            self._normalizar_titulo(libro.titulo),
            libro.isbn,
        )
        self._agregar_a_indice(
            self.libros_por_autor,
            libro.autor.id_autor,
            libro.isbn,
        )

    def buscar_por_isbn(self, isbn):
        return self.libros.get(isbn.strip())

    def buscar_por_titulo(self, texto):
        """Busca por título usando el índice y permite coincidencias parciales."""
        texto = self._normalizar_titulo(texto)
        if not texto:
            return []

        isbns = []
        for titulo, libros_del_titulo in self.libros_por_titulo.items():
            if texto in titulo:
                isbns.extend(libros_del_titulo)
        return [self.libros[isbn] for isbn in isbns]

    def buscar_por_autor(self, id_autor):
        id_autor = id_autor.strip().lower()
        isbns = self.libros_por_autor.get(id_autor, [])
        return [self.libros[isbn] for isbn in isbns]

    def cambiar_titulo(self, libro, nuevo_titulo):
        """Cambia el título y mueve el ISBN a la entrada correcta del índice."""
        nuevo_titulo = nuevo_titulo.strip()
        if not nuevo_titulo:
            raise ValueError("El título no puede estar vacío.")

        titulo_anterior = self._normalizar_titulo(libro.titulo)
        titulo_nuevo = self._normalizar_titulo(nuevo_titulo)

        if libro.activo and titulo_anterior != titulo_nuevo:
            self._quitar_de_indice(self.libros_por_titulo, titulo_anterior, libro.isbn)
            self._agregar_a_indice(self.libros_por_titulo, titulo_nuevo, libro.isbn)

        libro.titulo = nuevo_titulo

    def cambiar_autor(self, libro, nuevo_autor):
        """Actualiza la relación del libro y su entrada en el índice de autores."""
        autor_anterior = libro.autor.id_autor
        autor_nuevo = nuevo_autor.id_autor

        if libro.activo and autor_anterior != autor_nuevo:
            self._quitar_de_indice(self.libros_por_autor, autor_anterior, libro.isbn)
            self._agregar_a_indice(self.libros_por_autor, autor_nuevo, libro.isbn)

        libro.cambiar_autor(nuevo_autor)

    def desactivar(self, libro):
        """Desactiva el libro y lo quita de los índices de búsqueda."""
        if libro.activo:
            self._quitar_de_indice(
                self.libros_por_titulo,
                self._normalizar_titulo(libro.titulo),
                libro.isbn,
            )
            self._quitar_de_indice(
                self.libros_por_autor,
                libro.autor.id_autor,
                libro.isbn,
            )
            libro.desactivar()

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
