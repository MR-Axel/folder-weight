# Folder Weight

[English](README.md)

Herramienta de escritorio que muestra qué carpetas y archivos ocupan más lugar en un disco. Elegí un disco o una carpeta, analizala y recorré el resultado como un árbol con tamaños, porcentajes y cantidad de archivos. Seleccioná lo que no necesitás y mandalo a la Papelera o eliminalo del todo.

Todo corre en tu equipo y no se sube nada. El último resultado queda guardado en un archivo local: al reabrir la app la lista aparece al instante y no se vuelve a analizar hasta que lo pidas.

![Folder Weight después de analizar una carpeta: tamaños, barras de porcentaje y cantidad de archivos](docs/screenshots/main.png)

Si borrás una carpeta por fuera de la app y apretás su ↻, la fila aparece tachada y su tamaño se resta de todas las carpetas padre:

![Una carpeta borrada, tachada después de actualizar](docs/screenshots/deleted.png)

## Uso rápido

Requiere Python 3.10 o superior con tkinter. Sin dependencias externas.

```
python folder_weight.pyw
```

En Windows también podés hacer doble clic en `folder_weight.pyw`. Para un acceso directo, usá como destino `pythonw.exe "C:\ruta\a\folder_weight.pyw"`.

## Qué hace

- Todos los discos a la vez: la primera vez analiza cada disco local, uno por fila. «Todos los discos» los vuelve a analizar; el ↻ de un disco actualiza solo ese, y «↻ Actualizar todo» actualiza toda la lista.
- Resultados en vivo: las carpetas y archivos aparecen y crecen mientras se leen, con una barra de progreso y el porcentaje (contra el espacio usado del disco, o el último tamaño conocido de la carpeta).
- La lista se guarda cuando cambia y vuelve al reabrir la app. Solo se mide de nuevo cuando apretás actualizar. «Limpiar lista» también borra lo guardado.
- Barra de ruta editable (Enter analiza), botón Examinar…, lista con todos los discos y las últimas 10 rutas, y análisis en segundo plano con progreso y Cancelar.
- Unidad automática por valor (B, KB, MB, GB, TB, base 1024) o fija (KB / MB / GB / TB); arriba se ve el total, la cantidad de archivos y la escala usada.
- Al eliminar, solo cambian las filas afectadas: se resta el tamaño y los archivos de cada carpeta superior y se recalculan los porcentajes, sin volver a analizar todo.
- Actualizar por fila con el ícono ↻, clic derecho > Actualizar o F5. Si la ruta ya no existe, la fila queda tachada y en gris con tamaño 0.
- Inglés y español; el idioma se toma del sistema la primera vez y se cambia en la ventana. La configuración y los resultados guardados están en `%APPDATA%\folder-weight\` (Windows) o `~/.config/folder-weight/`.

## Atajos

Enter analiza, Esc cancela, Ctrl+L va a la ruta, F5 actualiza la selección, Supr manda a la Papelera, Shift+Supr elimina del todo, Ctrl+A selecciona los del mismo nivel, doble clic abre el explorador.

## Seguridad

"Eliminar del todo" no pasa por la Papelera y no se puede deshacer. Revisá siempre la lista del diálogo de confirmación y no borres carpetas del sistema.

## Licencia

MIT. Ver [LICENSE](LICENSE).
