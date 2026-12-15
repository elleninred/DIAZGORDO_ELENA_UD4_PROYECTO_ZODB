# Biblioteca orientada a objetos con ZODB

Aplicación de consola en Python para gestionar autores, libros, ejemplares, socios y préstamos. Los datos se guardan en un archivo de ZODB y se conservan al cerrar la aplicación.

## Requisitos

- Python 3.14
- Paquetes indicados en `requirements.txt`

## Instalación

Desde la carpeta del proyecto, en PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Ejecutar la aplicación

```powershell
.\.venv\Scripts\python.exe main.py
```

La aplicación crea `datos/biblioteca.fs` al iniciarse. También puedes abrir otro archivo de base de datos pasando su ruta:

```powershell
.\.venv\Scripts\python.exe main.py .\datos\biblioteca_restaurada.fs
```

## Ejecutar las pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Estructura del proyecto

- `app/modelos.py`: entidades persistentes y reglas básicas.
- `app/repositorios.py`: colecciones ZODB, búsquedas e índices secundarios.
- `app/servicios.py`: casos de uso de catálogo, socios y préstamos.
- `app/uow.py`: apertura de ZODB y confirmación o cancelación de transacciones.
- `app/interfaz.py`: menú de consola y presentación de resultados.
- `migraciones/migrar_v2.py`: migración del atributo `activo` en libros antiguos.
- `tests/`: pruebas unitarias y de integración.
- `pytest.ini`: configura la ruta de importación y la carpeta de pruebas.
- `datos/`: almacenamiento local, excluido de Git.
- `evidencias/`: capturas de resultados de ejecución.

## Copia de seguridad y restauración

La aplicación debe estar cerrada antes de copiar el archivo de almacenamiento.

Para crear una copia con fecha en el nombre:

```powershell
$fecha = Get-Date -Format "yyyy-MM-dd_HHmm"
Copy-Item .\datos\biblioteca.fs ".\datos\biblioteca_v1_$fecha.fs"
```

Para restaurarla en otra ruta, usa el nombre real de la copia creada:

```powershell
Copy-Item .\datos\biblioteca_v1_2026-12-15_1830.fs .\datos\biblioteca_restaurada.fs
```

Abre la copia restaurada con la aplicación y realiza una consulta para comprobar que contiene datos coherentes:

```powershell
.\.venv\Scripts\python.exe main.py .\datos\biblioteca_restaurada.fs
```

Usa una ruta de destino diferente de la base original. Los archivos `.fs` y auxiliares de ZODB no deben añadirse al repositorio.

## Ejecutar la migración

Cierra la aplicación antes de migrar. El script copia la base original, añade `activo = True` a cada libro antiguo que no tenga ese atributo y muestra cuántos libros actualizó.

Con las rutas predeterminadas:

```powershell
.\.venv\Scripts\python.exe migraciones\migrar_v2.py
```

También puedes indicar el archivo original y el destino:

```powershell
.\.venv\Scripts\python.exe migraciones\migrar_v2.py .\datos\biblioteca.fs .\datos\biblioteca_v2.fs
```

El destino debe ser un archivo que todavía no exista. La migración trabaja sobre la copia y conserva intacta la base original.

## Decisiones técnicas

- Las entidades heredan de `Persistent`; las colecciones modificables usan `PersistentList`.
- Las colecciones principales e índices secundarios usan `OOBTree`.
- Los libros se buscan por ISBN, título y autor; los índices de título y autor se actualizan cuando cambia el libro o se desactiva.
- Los precios se guardan como `Decimal`.
- Cada operación de escritura usa la unidad de trabajo para confirmar cambios o abortarlos si ocurre un error.

## Limitaciones conocidas

- La interfaz es de consola.
- La migración solo añade el atributo `activo`; no transforma otros cambios de modelo.
- La copia de seguridad se realiza manualmente y requiere cerrar la aplicación antes de copiar el almacenamiento.
