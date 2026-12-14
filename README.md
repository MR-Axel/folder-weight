# Folder Weight

[Español](README.es.md)

Shows which folders and files take the most space on a disk, folder by folder, and lets you delete from that same list. You scan a drive or folder, browse the result as a tree with sizes, percentages and file counts, select what you do not need and send it to the Recycle Bin or delete it permanently.

It runs on your machine and uploads nothing. The last result is kept in a local file: when you reopen the app the list is back and nothing is rescanned until you ask.

![Folder Weight scanning a demo folder and expanding the tree](docs/demo.gif)

## Screenshots

![Scan result: sizes, percent-of-parent bars and file counts](docs/screenshots/main.png)
*Scan result: sizes, percent-of-parent bars and file counts*

![Tree expanded: drill down to the heaviest files](docs/screenshots/tree.png)
*Tree expanded: drill down to the heaviest files*

![Deleted folder shown struck through after a refresh](docs/screenshots/deleted.png)
*If you delete a folder outside the app and press its ↻, the row is shown struck through and its size is subtracted from every parent folder.*

## Requirements

- Python 3.10 or newer with tkinter (included in the official Windows and macOS installers).
- No third-party packages. On macOS and Linux, if [`send2trash`](https://pypi.org/project/Send2Trash/) is installed it is used for the trash; otherwise Finder (macOS) or `gio trash` (Linux) is used.
- On Debian/Ubuntu, install tkinter with `sudo apt install python3-tk`.
- Built for Windows. It should work on macOS and Linux, but it is less tested there.

## Installation

There is no installer. Download or clone the repo:

```
git clone https://github.com/MR-Axel/folder-weight.git
cd folder-weight
```

## Usage

```
python folder_weight.pyw
```

On Windows you can also double-click `folder_weight.pyw` (it opens without a console). On macOS and Linux, `python3 folder_weight.pyw`.

For a desktop shortcut on Windows, the target is `pythonw.exe "C:\path\to\folder_weight.pyw"` and "Start in" is the script's folder.

What you can do in the window:

- The first run scans every local drive, each one as its own row. "All drives" scans them again; the ↻ on a drive row refreshes only that drive, and "↻ Refresh all" refreshes the whole list.
- Editable path box (Enter scans), Browse button, and a dropdown with your drives and last 10 paths. The scan runs in the background, with progress and Cancel.
- Results show up and grow while they are being read. Progress is measured against the drive's used space, or the folder's last known size.
- Columns Name, Size, % of parent, Files and Path; click a header to sort.
- Units use a 1024 base. In Auto mode each value picks its own (B, KB, MB, GB, TB); you can also force one.
- Refresh a single row: the ↻ icon, right-click > Refresh, or F5. If the path no longer exists, the row is shown struck through, greyed out, with size 0.
- Multi-select, copy path, show in the file manager.
- Spanish and English. The language is taken from your system the first time and can be changed in the window.

Shortcuts:

| Key | Action |
|---|---|
| Enter (in the path box) | Scan |
| Esc | Cancel the running scan or refresh |
| Ctrl+L | Focus the path box |
| F5 | Refresh the selected rows |
| Del | Move the selection to the Recycle Bin |
| Shift+Del | Delete the selection permanently |
| Ctrl+A | Select all rows at the same level |
| Double-click | Show in the file manager |
| Right-click | Context menu |

Files the app creates: `settings.json` (language, unit, recent paths) and `results.bin` (saved results), in `%APPDATA%\folder-weight\` on Windows or `~/.config/folder-weight/` on macOS and Linux. "Clear list" also empties `results.bin`.

## How it deletes

There are two buttons, and both ask for confirmation with the list of what will be deleted (the first 12 paths and the total size).

- **Recycle Bin** (Del): on Windows it uses the shell API with undo enabled, so you can restore from the Recycle Bin. If something does not fit in the bin, Windows warns that it would be deleted for good. On macOS and Linux it uses `send2trash`, Finder or `gio trash`. Space is not freed until you empty the bin.
- **Delete permanently** (Shift+Del): it skips the Recycle Bin and cannot be undone. The dialog has "No" selected by default.

After deleting, the app checks which paths really stopped existing. Only those rows disappear and their size is subtracted from the parents. Whatever could not be deleted stays in the list and is measured again.

Protections it has:

- Always asks for confirmation, with the list in view.
- It will not delete while a scan or refresh is running.
- It does not follow symlinks or junctions when scanning, and a link is deleted as a link, without touching its target.
- If macOS or Linux has no trash method available, it moves nothing and says so.

What it does not have, and you should know:

- There is no list of protected paths. You can select and delete a system folder, another program's folder or even the root of a drive, and the app will try. Check the path before confirming.
- In "Delete permanently", deletion errors are ignored silently; you notice what failed because the row is still there.
- On Windows, the move to the Recycle Bin is treated as done even if you cancelled in the system dialog; the app only notices when it checks what still exists.

## Limitations

- Sizes are the per-file sizes the system reports, not disk usage by clusters, so they can differ from your file manager. Sparse or NTFS-compressed files are measured by the space they actually take.
- On macOS and Linux the scan stays on the filesystem where it started.
- Folders without read permission cannot be measured and can make the total lower than the real one.
- The saved result is a snapshot: if files change outside the app, refresh.
- No installer or executable: you need Python.

## Tests

```
python test_folder_weight.py
```

They cover the non-GUI logic: size formatting, unit detection, propagation of deletes and refreshes to parent folders, and paths that do not exist. They do not test real file deletion or the window.

## License

MIT. See [LICENSE](LICENSE).
