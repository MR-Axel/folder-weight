# Folder Weight

[English](README.md)

Muestra qué carpetas y archivos ocupan más lugar en un disco, carpeta por carpeta, y te deja borrar desde esa misma lista. Analizás un disco o una carpeta, recorrés el resultado como un árbol con tamaños, porcentajes y cantidad de archivos, seleccionás lo que no necesitás y lo mandás a la Papelera o lo eliminás del todo.

Corre en tu equipo y no sube nada. El último resultado queda en un archivo local: al reabrir la app la lista aparece sola y no se vuelve a analizar hasta que lo pidas.

![Folder Weight analizando una carpeta de ejemplo y abriendo el árbol](docs/demo.gif)

## Capturas

![Resultado del análisis: tamaños, barras de porcentaje y cantidad de archivos](docs/screenshots/main.png)
*Resultado del análisis: tamaños, barras de porcentaje y cantidad de archivos*

![Árbol expandido: se baja hasta los archivos más pesados](docs/screenshots/tree.png)
*Árbol expandido: se baja hasta los archivos más pesados*

![Carpeta borrada, tachada después de actualizar](docs/screenshots/deleted.png)
*Si borrás una carpeta por fuera de la app y apretás su ↻, la fila queda tachada y su tamaño se resta de todas las carpetas padre.*

## Requisitos

- Python 3.10 o superior con tkinter (viene en los instaladores oficiales de Windows y macOS).
- Sin paquetes de terceros. En macOS y Linux, si tenés [`send2trash`](https://pypi.org/project/Send2Trash/) instalado se usa para la papelera; si no, se usa Finder (macOS) o `gio trash` (Linux).
- En Debian/Ubuntu, tkinter se instala con `sudo apt install python3-tk`.
- Pensado para Windows. En macOS y Linux debería andar, pero está menos probado.

## Instalación

No hay instalador. Bajá o cloná el repo:

```
git clone https://github.com/MR-Axel/folder-weight.git
cd folder-weight
```

## Uso

```
python folder_weight.pyw
```

En Windows también podés hacer doble clic en `folder_weight.pyw` (abre sin consola). En macOS y Linux, `python3 folder_weight.pyw`.

Para un acceso directo en Windows, el destino es `pythonw.exe "C:\ruta\a\folder_weight.pyw"` y "Iniciar en" la carpeta del script.

Qué podés hacer en la ventana:

- La primera vez analiza todos los discos locales, uno por fila. "Todos los discos" los analiza de nuevo; el ↻ de un disco actualiza solo ese, y "↻ Actualizar todo" actualiza toda la lista.
- Barra de ruta editable (Enter analiza), botón Examinar y lista con los discos y las últimas 10 rutas. El análisis corre en segundo plano, con progreso y Cancelar.
- Los resultados aparecen y crecen mientras se leen. El porcentaje de avance se calcula contra el espacio usado del disco, o contra el último tamaño conocido de la carpeta.
- Columnas Nombre, Tamaño, % del padre, Archivos y Ruta; clic en el encabezado para ordenar.
- Unidades en base 1024. En automático cada valor elige la suya (B, KB, MB, GB, TB); también podés fijar una.
- Actualizar una fila sola: ícono ↻, clic derecho > Actualizar o F5. Si la ruta ya no existe, la fila queda tachada, en gris y con tamaño 0.
- Selección múltiple, copiar ruta, abrir en el explorador de archivos.
- Español e inglés. El idioma se toma del sistema la primera vez y se cambia en la ventana.

Atajos:

| Tecla | Acción |
|---|---|
| Enter (en la ruta) | Analizar |
| Esc | Cancelar el análisis o la actualización |
| Ctrl+L | Ir a la barra de ruta |
| F5 | Actualizar las filas seleccionadas |
| Supr | Mandar la selección a la Papelera |
| Shift+Supr | Eliminar la selección del todo |
| Ctrl+A | Seleccionar todo el mismo nivel |
| Doble clic | Mostrar en el explorador |
| Clic derecho | Menú contextual |

Archivos que crea la app: `settings.json` (idioma, unidad, rutas recientes) y `results.bin` (resultados guardados), en `%APPDATA%\folder-weight\` en Windows o `~/.config/folder-weight/` en macOS y Linux. "Limpiar lista" vacía también `results.bin`.

## Cómo borra

Hay dos botones, y los dos piden confirmación con la lista de lo que se va a borrar (las primeras 12 rutas y el tamaño total).

- **Papelera** (Supr): en Windows usa la API del shell con la opción de deshacer, así que se puede restaurar desde la Papelera. Si algo no entra en la Papelera, Windows avisa que se borraría definitivamente. En macOS y Linux usa `send2trash`, Finder o `gio trash`. El espacio no se libera hasta que vaciás la Papelera.
- **Eliminar del todo** (Shift+Supr): no pasa por la Papelera y no se puede deshacer. El diálogo trae "No" marcado por defecto.

Después de borrar, la app comprueba qué ruta realmente dejó de existir. Solo esas filas desaparecen y su tamaño se resta de los padres. Lo que no se pudo borrar queda en la lista y se vuelve a medir.

Protecciones que tiene:

- Confirmación siempre, con la lista a la vista.
- No borra mientras hay un análisis o una actualización en curso.
- No sigue enlaces simbólicos ni junctions al analizar, y un enlace se elimina como enlace, sin tocar lo que apunta.
- Si en macOS o Linux no hay ningún método de papelera, no mueve nada y avisa.

Lo que no tiene, y conviene saber:

- No hay lista de rutas protegidas. Podés seleccionar y borrar una carpeta del sistema, de otro programa o hasta la raíz de un disco, y la app lo intenta igual. Revisá la ruta antes de confirmar.
- En "Eliminar del todo", los errores de borrado se ignoran sin avisar; lo que no se pudo borrar se nota porque la fila sigue ahí.
- En Windows, el borrado a la Papelera se considera hecho aunque lo hayas cancelado en el diálogo del sistema; la app lo detecta recién al comprobar qué sigue existiendo.

## Limitaciones

- Los tamaños son los que informa el sistema por archivo, no el uso de disco por clusters, así que pueden diferir de los del explorador. Los archivos dispersos o comprimidos de NTFS se miden por el espacio realmente ocupado.
- En macOS y Linux el análisis se queda en el sistema de archivos donde empezó.
- Carpetas sin permiso de lectura no se pueden medir, y pueden dar un total menor al real.
- El resultado guardado es una foto: si los archivos cambian por fuera, hay que actualizar.
- Sin instalador ni ejecutable: hay que tener Python.

## Pruebas

```
python test_folder_weight.py
```

Cubren la lógica sin interfaz: formato de tamaños, detección de unidad, propagación de borrados y actualizaciones a las carpetas padre, y rutas que no existen. No prueban el borrado real de archivos ni la ventana.

## Licencia

MIT. Ver [LICENSE](LICENSE).
