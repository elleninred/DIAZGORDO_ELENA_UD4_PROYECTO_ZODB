"""Punto de entrada de la aplicación."""

import sys

from app.interfaz import InterfazConsola
from app.servicios import CatalogoServicio, PrestamosServicio, SociosServicio
from app.uow import UnidadDeTrabajo


def main(ruta_db="datos/biblioteca.fs"):
    # Creamos una unidad de trabajo y la compartimos con los servicios.
    uow = UnidadDeTrabajo(ruta_db)

    try:
        catalogo = CatalogoServicio(uow)
        socios = SociosServicio(uow)
        prestamos = PrestamosServicio(uow)

        interfaz = InterfazConsola(catalogo, socios, prestamos)
        interfaz.iniciar()
    finally:
        # Cerramos la conexión aunque el usuario salga tras producirse un error.
        uow.close()


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Uso: python main.py [ruta_a_biblioteca.fs]")

    ruta_db = sys.argv[1] if len(sys.argv) == 2 else "datos/biblioteca.fs"
    main(ruta_db)
