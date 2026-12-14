from ZODB import DB, FileStorage
import transaction

from app.repositorios import (
    RepositorioAutores,
    RepositorioEjemplares,
    RepositorioLibros,
    RepositorioPrestamos,
    RepositorioSocios,
)


class UnidadDeTrabajo:
    def __init__(self):
        self.storage = FileStorage.FileStorage("datos/biblioteca.fs")
        self.db = DB(self.storage)
        self.connection = self.db.open()
        self.root = self.connection.root()

        self.autores = RepositorioAutores(self.root)
        self.libros = RepositorioLibros(self.root)
        self.ejemplares = RepositorioEjemplares(self.root)
        self.socios = RepositorioSocios(self.root)
        self.prestamos = RepositorioPrestamos(self.root)

    def __enter__(self):
        return self

    def __exit__(self, tipo_error, error, traza):
        if tipo_error is not None:
            self.abort()
            return False

        try:
            self.commit()
        except Exception:
            self.abort()
            raise

        return False

    def commit(self):
        transaction.commit()

    def abort(self):
        transaction.abort()

    def close(self):
        self.connection.close()
        self.db.close()
