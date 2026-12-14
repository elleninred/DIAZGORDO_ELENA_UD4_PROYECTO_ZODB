"""Punto de entrada de la aplicación."""

from app.interfaz import InterfazConsola
from app.servicios import CatalogoServicio, PrestamosServicio, SociosServicio
from app.uow import UnidadDeTrabajo


def main():
    # Creamos una unidad de trabajo y la compartimos con los servicios.
    uow = UnidadDeTrabajo()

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
    main()
