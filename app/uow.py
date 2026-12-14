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
    """Abre ZODB, prepara repositorios y gestiona las transacciones."""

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

        # Guardamos la estructura inicial de root antes de cada operación.
        transaction.commit()

    def __enter__(self):
        return self

    def __exit__(self, tipo_error, error, traza):
        # Si el bloque terminó bien, guardamos; con error, deshacemos cambios.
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
        """Confirma los cambios hechos durante la operación actual."""
        transaction.commit()

    def abort(self):
        """Cancela los cambios de la operación actual."""
        transaction.abort()

    def close(self):
        """Cierra la conexión y la base de datos al terminar la aplicación."""
        # Descartamos cualquier cambio que hubiera quedado sin confirmar.
        self.abort()
        self.connection.close()
        self.db.close()
