"""Menú de consola: lee datos y presenta la información al usuario."""

from datetime import date

from app.modelos import EjemplarNoDisponible, PrestamoYaDevuelto, SocioInactivo
from app.servicios import (
    AutorNoEncontrado,
    EjemplarNoEncontrado,
    LibroNoEncontrado,
    PrestamoNoEncontrado,
    SocioNoEncontrado,
)


class InterfazConsola:
    def __init__(self, catalogo, socios, prestamos):
        # La interfaz recibe servicios; no abre la base de datos directamente.
        self.catalogo = catalogo
        self.socios = socios
        self.prestamos = prestamos

    def iniciar(self):
        """Muestra el menú repetidamente hasta que se elija salir."""
        while True:
            self._mostrar_menu()
            opcion = input("Elige una opción: ").strip()

            if opcion == "0":
                print("Hasta luego.")
                break

            try:
                self._ejecutar_opcion(opcion)
            except (
                ValueError,
                AutorNoEncontrado,
                EjemplarNoDisponible,
                EjemplarNoEncontrado,
                LibroNoEncontrado,
                PrestamoNoEncontrado,
                PrestamoYaDevuelto,
                SocioInactivo,
                SocioNoEncontrado,
            ) as error:
                # Mostramos los errores esperados con un mensaje claro.
                print(f"Error: {error}")

    def _mostrar_menu(self):
        print("\n=== Biblioteca ===")
        print("1. Crear autor")
        print("2. Crear libro")
        print("3. Añadir ejemplar")
        print("4. Listar libros")
        print("5. Buscar libro por ISBN")
        print("6. Buscar libros por título")
        print("7. Buscar libros por autor")
        print("8. Modificar libro")
        print("9. Desactivar libro")
        print("10. Crear socio")
        print("11. Buscar socio")
        print("12. Listar socios")
        print("13. Activar o desactivar socio")
        print("14. Registrar préstamo")
        print("15. Registrar devolución")
        print("16. Mostrar préstamos abiertos")
        print("17. Mostrar préstamos retrasados")
        print("0. Salir")

    def _ejecutar_opcion(self, opcion):
        """Llama al mé to do de interfaz correspondiente a la opción elegida."""
        opciones = {
            "1": self._crear_autor,
            "2": self._crear_libro,
            "3": self._crear_ejemplar,
            "4": self._listar_libros,
            "5": self._buscar_libro_por_isbn,
            "6": self._buscar_libros_por_titulo,
            "7": self._buscar_libros_por_autor,
            "8": self._modificar_libro,
            "9": self._desactivar_libro,
            "10": self._crear_socio,
            "11": self._buscar_socio,
            "12": self._listar_socios,
            "13": self._cambiar_estado_socio,
            "14": self._registrar_prestamo,
            "15": self._devolver_prestamo,
            "16": self._mostrar_prestamos_abiertos,
            "17": self._mostrar_prestamos_retrasados,
        }

        accion = opciones.get(opcion)
        if accion is None:
            print("Opción no válida.")
            return
        accion()

    def _crear_autor(self):
        nombre = input("Nombre completo del autor: ").strip()
        autor = self.catalogo.crear_autor(nombre)
        print(f"Autor creado. Identificador: {autor.id_autor}")

    def _crear_libro(self):
        isbn = input("ISBN: ").strip()
        titulo = input("Título: ").strip()
        precio = input("Precio: ").strip()
        nombre_autor = input("Nombre del autor: ").strip().lower()
        libro = self.catalogo.crear_libro(isbn, titulo, precio, nombre_autor)
        print(f"Libro creado: {libro.titulo}")

    def _crear_ejemplar(self):
        codigo = input("Código del ejemplar: ").strip()
        isbn = input("ISBN del libro: ").strip()
        ejemplar = self.catalogo.crear_ejemplar(codigo, isbn)
        print(f"Ejemplar creado: {ejemplar.codigo}")

    def _listar_libros(self):
        self._mostrar_libros(self.catalogo.listar_libros())

    def _buscar_libro_por_isbn(self):
        isbn = input("ISBN que buscas: ").strip()
        libro = self.catalogo.buscar_libro_por_isbn(isbn)
        if libro is None:
            print("No se encontró ese libro.")
        else:
            self._mostrar_libros([libro])

    def _buscar_libros_por_titulo(self):
        titulo = input("Título o parte del título: ").strip()
        libros = self.catalogo.buscar_libros_por_titulo(titulo)
        self._mostrar_libros(libros)

    def _buscar_libros_por_autor(self):
        nombre = input("Nombre completo del autor: ").strip().lower()
        libros = self.catalogo.buscar_libros_por_autor(nombre)
        self._mostrar_libros(libros)

    def _modificar_libro(self):
        isbn = input("ISBN del libro que vas a modificar: ").strip()
        print("Deja un campo vacío si no quieres cambiarlo.")
        titulo = input("Nuevo título: ").strip() or None
        precio = input("Nuevo precio: ").strip() or None
        nombre_autor = input("Nuevo autor: ").strip().lower() or None

        libro = self.catalogo.modificar_libro(
            isbn,
            titulo=titulo,
            precio=precio,
            id_autor=nombre_autor,
        )
        print(f"Libro actualizado: {libro.titulo}")

    def _desactivar_libro(self):
        isbn = input("ISBN del libro: ").strip()
        self.catalogo.desactivar_libro(isbn)
        print("Libro desactivado.")

    def _crear_socio(self):
        id_socio = input("Identificador del socio: ").strip()
        nombre = input("Nombre del socio: ").strip()
        socio = self.socios.crear_socio(id_socio, nombre)
        print(f"Socio creado: {socio.nombre}")

    def _buscar_socio(self):
        id_socio = input("Identificador del socio: ").strip()
        socio = self.socios.buscar_socio(id_socio)
        if socio is None:
            print("No se encontró ese socio.")
        else:
            estado = "activo" if socio.activo else "inactivo"
            print(f"{socio.id_socio} - {socio.nombre} ({estado})")

    def _listar_socios(self):
        socios = self.socios.listar_socios()
        if not socios:
            print("Todavía no hay socios.")
            return

        for socio in socios:
            estado = "activo" if socio.activo else "inactivo"
            print(f"{socio.id_socio} - {socio.nombre} ({estado})")

    def _cambiar_estado_socio(self):
        id_socio = input("Identificador del socio: ").strip()
        opcion = input("Escribe A para activar o D para desactivar: ").strip().upper()
        if opcion not in ("A", "D"):
            print("Opción no válida.")
            return

        self.socios.cambiar_estado(id_socio, activo=(opcion == "A"))
        print("Estado del socio actualizado.")

    def _registrar_prestamo(self):
        id_prestamo = input("Identificador del préstamo: ").strip()
        id_socio = input("Identificador del socio: ").strip()
        codigos = input("Códigos de ejemplar separados por comas: ")
        ejemplares = [codigo.strip() for codigo in codigos.split(",") if codigo.strip()]
        fecha_limite = date.fromisoformat(input("Fecha límite (AAAA-MM-DD): ").strip())

        prestamo = self.prestamos.registrar_prestamo(
            id_prestamo,
            id_socio,
            ejemplares,
            fecha_limite,
        )
        print(f"Préstamo registrado: {prestamo.id_prestamo}")

    def _devolver_prestamo(self):
        id_prestamo = input("Identificador del préstamo: ").strip()
        self.prestamos.devolver_prestamo(id_prestamo)
        print("Devolución registrada.")

    def _mostrar_prestamos_abiertos(self):
        prestamos = self.prestamos.listar_prestamos_abiertos()
        self._mostrar_prestamos(prestamos)

    def _mostrar_prestamos_retrasados(self):
        prestamos = self.prestamos.listar_prestamos_retrasados()
        self._mostrar_prestamos(prestamos)

    def _mostrar_libros(self, libros):
        """Presenta los libros y sus ejemplares en la consola."""
        if not libros:
            print("No se encontraron libros.")
            return

        for libro in libros:
            codigos = ", ".join(
                f"{ejemplar.codigo} ({ejemplar.estado})"
                for ejemplar in libro.ejemplares
            )
            if not codigos:
                codigos = "Sin ejemplares"

            print(
                f"{libro.isbn} - {libro.titulo} | "
                f"Autor: {libro.autor.nombre_completo} | "
                f"Precio: {libro.precio:.2f} | Ejemplares: {codigos}"
            )

    def _mostrar_prestamos(self, prestamos):
        """Presenta préstamos y sus fechas principales."""
        if not prestamos:
            print("No hay préstamos que mostrar.")
            return

        for prestamo in prestamos:
            codigos = ", ".join(
                ejemplar.codigo for ejemplar in prestamo.ejemplares
            )
            print(
                f"Préstamo {prestamo.id_prestamo} | "
                f"Socio: {prestamo.socio.nombre} | "
                f"Ejemplares: {codigos} | "
                f"Límite: {prestamo.fecha_limite}"
            )
