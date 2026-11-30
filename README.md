# Folder Weight

[Español](README.es.md)

A small desktop tool that shows which folders and files take the most space on a disk. Pick a drive or folder, scan it, and explore the result as a tree with sizes, percentages and file counts. Select what you do not need and send it to the Recycle Bin / Trash, or delete it permanently.

Everything runs locally. Nothing is uploaded, and scan results are never saved: they live in memory while the window is open.

![Folder Weight after scanning a folder: sizes, percent-of-parent bars and file counts](docs/screenshots/main.png)

After deleting a folder outside the app and pressing its ↻ refresh, the row is shown struck through and its size is subtracted from every parent:

![A deleted folder shown struck through after a refresh](docs/screenshots/deleted.png)

## Features

- Tree view with Name, Size, % of parent (with a bar), Files and Path columns; click a header to sort.
- Multi-select, copy path, show in file manager.
- Path toolbar: editable path box (Enter scans), Browse… button, dropdown with all drives and your last 10 paths, background scan with live progress and Cancel.
- Sizes use a 1024 base. In Auto mode each value picks its own unit (B, KB, MB, GB, TB). The top line shows the total, the file count and the unit scale in use. A selector (Auto / KB / MB / GB / TB) forces one unit everywhere.
- After deleting, only the affected rows change: the item disappears and its size and file count are subtracted from every parent folder, with percentages recomputed. No full rescan.
- Per-row refresh: click the ↻ at the end of a row, right-click > Refresh, or press F5. Only that folder or file is rescanned and the difference is propagated to its parents. If it no longer exists, the row is shown struck through and greyed out with size 0. Deleted rows exist only in memory; a new full scan will not list them.
- English and Spanish, with the language chosen from your OS locale on first run and changeable in the window. Settings (language, unit, recent paths) are stored in a small JSON file:
  - Windows: `%APPDATA%\folder-weight\settings.json`
  - macOS / Linux: `~/.config/folder-weight/settings.json`

## Requirements

- Python 3.10 or newer with tkinter (included in the official Windows and macOS installers).
- No third-party packages. On macOS/Linux, if [`send2trash`](https://pypi.org/project/Send2Trash/) is installed it is used for the trash; otherwise Finder (macOS) or `gio trash` (Linux) is used.

On Debian/Ubuntu, install tkinter with `sudo apt install python3-tk`.

## Install and run

Download or clone this folder, then:

```
python folder_weight.pyw
```

On Windows you can also double-click `folder_weight.pyw` (it opens without a console window). On macOS/Linux use `python3 folder_weight.pyw`.

### Optional: desktop shortcut on Windows

Create a shortcut whose target is:

```
pythonw.exe "C:\path\to\folder_weight.pyw"
```

(use the full path to `pythonw.exe` if it is not on your PATH). Set "Start in" to the folder containing the script.

## Keyboard shortcuts

| Key | Action |
|---|---|
| Enter (in the path box) | Scan the path |
| Esc | Cancel the running scan or refresh |
| Ctrl+L | Focus the path box |
| F5 | Refresh the selected rows |
| Del | Move the selection to the Recycle Bin / Trash |
| Shift+Del | Delete the selection permanently |
| Ctrl+A | Select all rows at the same level |
| Double-click | Show in the file manager |
| Right-click | Context menu |

## Safety notes

- "Delete permanently" skips the Recycle Bin and cannot be undone. A confirmation dialog always lists what will be deleted.
- Moving to the Recycle Bin / Trash does not free space until you empty it. Very large items may not fit and Windows will warn that they would be deleted for good.
- Deleting system or application folders can break your computer. Check the path before confirming.
- Symlinks and junctions are not followed. On macOS/Linux a scan stays on the starting filesystem.
- Sizes are the file sizes reported by the OS, not disk usage by clusters, so they can differ from your file manager.

## Tests

```
python test_folder_weight.py
```

Covers the non-GUI logic: size formatting, unit detection, delete/refresh propagation to parent folders, and handling of missing paths.

## License

MIT. See [LICENSE](LICENSE).
