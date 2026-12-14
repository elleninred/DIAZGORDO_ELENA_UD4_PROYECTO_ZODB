
class InterfazConsola:

    def __init__(self, catalogo):
        self.catalogo = catalogo


    def iniciar(self):
        opcion = ""

        while opcion != "5":
            print("---- Biblioteca ----")
            print("1. Crear autor")
            print("2. Crear libro")
            print("3. Listar libros")
            print("4. Buscar libro por ISBN")
            print("5. Salir")

            opcion = input("Elige una opción: ").strip()

            if opcion == "1":
                self.crear_autor()
            elif opcion == "2":
                self.crear_libro()

            elif opcion == "3":
                self.listar_libros()

            elif opcion == "4":
                self.buscar_libro()

            elif opcion == "5":
                print("Adios.")
            else:
                print("Opción no valida")


    def crear_autor(self):
        nombre = input("Nombre completo: ")
        autor = self.catalogo.crear_autor(nombre)
        print(f"Autor creado: {autor.nombre_completo}")

    def listar_libros(self):
        libros = self.catalogo.listar_libros()

        for libro in libros:
            print(f"{libro.isbn} - {libro.titulo}")



