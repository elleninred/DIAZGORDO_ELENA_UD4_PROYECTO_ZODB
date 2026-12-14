"""Copia la base de datos y añade el atributo activo a libros antiguos."""

import shutil
import sys
from pathlib import Path

from ZODB import DB, FileStorage
import transaction


def migrar(ruta_original, ruta_copia):
    """Migra una copia del FileStorage y devuelve cuántos libros actualizó."""
    original = Path(ruta_original)
    copia = Path(ruta_copia)

    if original.resolve() == copia.resolve():
        raise ValueError("La ruta de la copia debe ser distinta de la original.")
    if not original.is_file():
        raise FileNotFoundError(f"No existe la base de datos: {original}")
    if copia.exists():
        raise FileExistsError(f"La copia ya existe; no se sobrescribirá: {copia}")

    # La aplicación debe estar cerrada antes de copiar el archivo .fs.
    shutil.copy2(original, copia)

    storage = FileStorage.FileStorage(str(copia))
    db = DB(storage)
    connection = db.open()
    actualizados = 0

    try:
        root = connection.root()
        libros = root.get("libros", {})

        for libro in libros.values():
            # __init__ no se ejecuta al cargar objetos guardados anteriormente.
            if not hasattr(libro, "activo"):
                libro.activo = True
                actualizados += 1

        transaction.commit()
        print(f"Libros actualizados: {actualizados}")
        print(f"Copia migrada: {copia}")
        return actualizados
    except Exception:
        # Si algo falla, deshacemos la transacción y mostramos el error.
        transaction.abort()
        raise
    finally:
        connection.close()
        db.close()


def main():
    """Permite ejecutar la migración con rutas indicadas por consola."""
    if len(sys.argv) == 1:
        ruta_original = "datos/biblioteca.fs"
        ruta_copia = "datos/biblioteca_v2.fs"
    elif len(sys.argv) == 3:
        ruta_original = sys.argv[1]
        ruta_copia = sys.argv[2]
    else:
        print("Uso: python migraciones/migrar_v2.py [base_original.fs copia_v2.fs]")
        return 1

    try:
        migrar(ruta_original, ruta_copia)
    except (FileNotFoundError, FileExistsError, ValueError) as error:
        print(f"Error: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
