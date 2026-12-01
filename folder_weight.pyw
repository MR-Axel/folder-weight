"""Folder Weight: see which folders and files take the most space on a disk.

Everything runs locally. Nothing is uploaded and no scan result is saved: results
live in memory while the window is open. Only a tiny settings file (language,
unit, recent paths) is stored in your user config folder.
Uses only the Python standard library (send2trash is used if installed on
macOS/Linux, but it is optional).
"""

import ctypes
import json
import locale
import os
import shutil
import stat
import string
import subprocess
import sys
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, ttk

APP_NAME = "Folder Weight"
APP_DIR = "folder-weight"
MAX_FILES = 300  # loose files listed per folder (the rest still count in totals)

# ---------- i18n ----------

_BIN = "Recycle Bin" if os.name == "nt" else "Trash"

STRINGS = {
    "en": {
        "title": APP_NAME,
        "path": "Path:",
        "browse": "Browse…",
        "files_btn": "Files…",
        "scan": "Scan",
        "cancel": "Cancel",
        "clear": "Clear list",
        "unit": "Unit:",
        "language": "Language:",
        "col_name": "Name",
        "col_size": "Size",
        "col_pct": "% of parent",
        "col_files": "Files",
        "col_path": "Path",
        "col_refresh": "↻",
        "deleted_tag": "(deleted)",
        "unreadable": "(no access)",
        "more_files": "   … and {n} more smaller files",
        "total": "Total: {size} · {n} {files}",
        "scale": "Unit scale: {u}",
        "scale_auto": "Unit scale: auto ({u})",
        "file_one": "file",
        "file_many": "files",
        "idle": "Choose a drive or folder, or type a path, then press Enter. You can add several to the list.",
        "scanning": "Scanning… {n} files · {path}",
        "refreshing": "Refreshing… {n} files · {path}",
        "scan_done": "{path}: {size} in {n} {files} · {s:.0f} s. Double-click opens the file manager.",
        "scan_cancelled": " (cancelled: numbers are incomplete)",
        "path_missing": "That path does not exist.",
        "already": "Already scanned inside {path}. To measure it again, use its refresh icon.",
        "cant_size": "Could not read the size of {path}.",
        "file_info": "{name}: {size}",
        "menu_show": "Show in file manager",
        "menu_copy": "Copy path",
        "menu_refresh": "Refresh   F5",
        "menu_recycle": "Move to {bin}   Del",
        "menu_delete": "Delete permanently   Shift+Del",
        "btn_recycle": "Move to {bin} (Del)",
        "btn_delete": "Delete permanently (Shift+Del)",
        "bin": _BIN,
        "sel": "{n} selected · {size}   (Shift or Ctrl + click to select several)",
        "ask_recycle_title": "Move to {bin}",
        "ask_recycle": "Move {n} item(s), {size}, to the {bin}?\n\n{list}\n\n"
                       "You can restore them from the {bin}. Space is freed only when you empty it.",
        "ask_delete_title": "Delete permanently",
        "ask_delete": "PERMANENTLY delete {n} item(s), {size}?\n\n{list}\n\nThis cannot be undone.",
        "and_more": "… and {n} more",
        "busy": "Wait for the current scan to finish (or cancel it).",
        "deleting": "Deleting…",
        "deleted_msg": "Deleted {n} · {size}",
        "in_bin": " (in the {bin})",
        "failed": ". Could not delete {n} (in use or no permission); re-checking them now",
        "no_trash": "Moving to the trash is not available here (install send2trash). Nothing was moved.",
        "refresh_done": "Refreshed {n} item(s) · change: {delta}",
        "refresh_gone": " · {g} no longer exist",
        "refresh_cancelled": "Refresh cancelled; nothing changed.",
    },
    "es": {
        "title": APP_NAME,
        "path": "Ruta:",
        "browse": "Examinar…",
        "files_btn": "Archivos…",
        "scan": "Analizar",
        "cancel": "Cancelar",
        "clear": "Limpiar lista",
        "unit": "Unidad:",
        "language": "Idioma:",
        "col_name": "Nombre",
        "col_size": "Tamaño",
        "col_pct": "% de la carpeta",
        "col_files": "Archivos",
        "col_path": "Ruta",
        "col_refresh": "↻",
        "deleted_tag": "(eliminado)",
        "unreadable": "(sin acceso)",
        "more_files": "   … y {n} archivos más chicos",
        "total": "Total: {size} · {n} {files}",
        "scale": "Escala de unidad: {u}",
        "scale_auto": "Escala de unidad: auto ({u})",
        "file_one": "archivo",
        "file_many": "archivos",
        "idle": "Elegí un disco o una carpeta, o escribí una ruta y apretá Enter. Se pueden sumar varios a la lista.",
        "scanning": "Analizando… {n} archivos · {path}",
        "refreshing": "Actualizando… {n} archivos · {path}",
        "scan_done": "{path}: {size} en {n} {files} · {s:.0f} s. Doble clic abre el explorador.",
        "scan_cancelled": " (cancelado: los números están incompletos)",
        "path_missing": "Esa ruta no existe.",
        "already": "Ya estaba analizada dentro de {path}. Para medirla de nuevo, usá su ícono de actualizar.",
        "cant_size": "No pude leer el tamaño de {path}.",
        "file_info": "{name}: {size}",
        "menu_show": "Mostrar en el explorador de archivos",
        "menu_copy": "Copiar ruta",
        "menu_refresh": "Actualizar   F5",
        "menu_recycle": "Mandar a la Papelera   Supr",
        "menu_delete": "Eliminar del todo   Shift+Supr",
        "btn_recycle": "Mandar a la Papelera (Supr)",
        "btn_delete": "Eliminar del todo (Shift+Supr)",
        "bin": "Papelera",
        "sel": "{n} seleccionados · {size}   (Shift o Ctrl + clic para elegir varios)",
        "ask_recycle_title": "Mandar a la Papelera",
        "ask_recycle": "¿Mandar {n} elemento(s), {size}, a la Papelera?\n\n{list}\n\n"
                       "Se pueden recuperar desde la Papelera. El espacio se libera recién cuando la vacíes.",
        "ask_delete_title": "Eliminar del todo",
        "ask_delete": "¿Eliminar DEFINITIVAMENTE {n} elemento(s), {size}?\n\n{list}\n\nEsto no se puede deshacer.",
        "and_more": "… y {n} más",
        "busy": "Esperá a que termine el análisis (o cancelalo).",
        "deleting": "Eliminando…",
        "deleted_msg": "Eliminados {n} · {size}",
        "in_bin": " (en la Papelera)",
        "failed": ". No se pudieron eliminar {n} (en uso o sin permiso); los reviso de nuevo",
        "no_trash": "Acá no se puede mandar a la papelera (instalá send2trash). No se movió nada.",
        "refresh_done": "Actualizados {n} elemento(s) · cambio: {delta}",
        "refresh_gone": " · {g} ya no existen",
        "refresh_cancelled": "Actualización cancelada; no cambió nada.",
    },
}
LANGUAGES = {"en": "English", "es": "Español"}
_lang = "en"


def set_language(code):
    global _lang
    _lang = code if code in STRINGS else "en"


def tr(key, **kw):
    text = STRINGS.get(_lang, STRINGS["en"]).get(key) or STRINGS["en"].get(key, key)
    return text.format(**kw) if kw else text


def detect_language():
    """'es' if the OS locale is Spanish, otherwise 'en'."""
    name = ""
    if os.name == "nt":
        try:
            buf = ctypes.create_unicode_buffer(85)
            ctypes.windll.kernel32.GetUserDefaultLocaleName(buf, 85)
            name = buf.value
        except Exception:
            pass
    if not name:
        for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
            name = os.environ.get(var, "")
            if name:
                break
    if not name:
        try:
            name = locale.getlocale()[0] or ""
        except Exception:
            name = ""
    return "es" if name.lower().startswith("es") else "en"


# ---------- settings ----------

def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, APP_DIR)


class Settings:
    RECENT_MAX = 10

    def __init__(self, path=None):
        self.path = path or os.path.join(config_dir(), "settings.json")
        self.data = {}
        try:
            with open(self.path, encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                self.data = loaded
        except (OSError, ValueError):
            pass

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value

    def recent(self):
        r = self.data.get("recent")
        return [p for p in r if isinstance(p, str)] if isinstance(r, list) else []

    def add_recent(self, path):
        key = norm(path)
        rest = [p for p in self.recent() if norm(p) != key]
        self.data["recent"] = ([path] + rest)[: self.RECENT_MAX]

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass


# ---------- sizes ----------

UNITS = ("B", "KB", "MB", "GB", "TB")


def detect_unit(n):
    """Largest unit (1024 base) in which |n| is at least 1."""
    n = abs(n)
    i = 0
    while n >= 1024 and i < len(UNITS) - 1:
        n /= 1024
        i += 1
    return UNITS[i]


def format_number(x, decimals=0, lang=None):
    s = f"{x:,.{decimals}f}"
    if (lang or _lang) == "es":
        s = s.replace(",", "\0").replace(".", ",").replace("\0", ".")
    return s


def format_size(n, unit="auto", lang=None):
    """Format a byte count. unit is 'auto' (chosen per value) or one of UNITS."""
    if unit == "auto" or unit not in UNITS:
        i = UNITS.index(detect_unit(n))
        if i < len(UNITS) - 1 and round(abs(n) / 1024 ** i, 1) >= 1024:
            i += 1  # 1023.96 KB would print as 1,024.0 KB
    else:
        i = UNITS.index(unit)
        if n and abs(n) / 1024 ** i < 0.05:
            return format_size(n, "auto", lang)  # "0.0 GB" says nothing: show the real unit
    if i == 0:
        return f"{format_number(n, 0, lang)} B"
    return f"{format_number(n / 1024 ** i, 1, lang)} {UNITS[i]}"


def format_delta(n, unit="auto", lang=None):
    return ("+" if n > 0 else "-" if n < 0 else "") + format_size(abs(n), unit, lang)


def bar(fraction, width=12):
    filled = max(0, min(width, round(fraction * width)))
    return "█" * filled + "▁" * (width - filled)  # "░" dithers into rainbow specks under ClearType


# ---------- model ----------

class Folder:
    __slots__ = ("name", "path", "size", "files", "folders", "file_list", "error", "parent", "iid", "deleted")

    def __init__(self, name, path, parent=None):
        self.name, self.path, self.parent = name, path, parent
        self.size = 0
        self.files = 0
        self.folders = []
        self.file_list = []
        self.error = False
        self.iid = None
        self.deleted = False


class File:
    __slots__ = ("name", "path", "size", "files", "parent", "iid", "deleted")

    def __init__(self, name, path, size, parent=None):
        self.name, self.path, self.size, self.parent = name, path, size, parent
        self.files = 1
        self.iid = None
        self.deleted = False


def ancestors(node):
    """node itself, then its parent, up to the root."""
    while node is not None:
        yield node
        node = node.parent


def norm(path):
    return os.path.normcase(os.path.normpath(path))


def is_inside(child, parent):
    """True if `child` is inside `parent` (not if they are the same path)."""
    p = norm(parent)
    if not p.endswith(os.sep):
        p += os.sep
    return norm(child).startswith(p)


def disk_size(path, st):
    """Bytes the file really takes. Sparse or NTFS-compressed files (e.g. emulator
    disk images: 512 GB logical, 600 MB on disk) report a huge st_size; ask Windows
    for the allocated size instead. Elsewhere use st_blocks when available."""
    attrs = getattr(st, "st_file_attributes", 0)
    if os.name == "nt" and attrs & 0xA00:  # SPARSE_FILE | COMPRESSED
        try:
            import ctypes
            hi = ctypes.c_ulong(0)
            f = ctypes.windll.kernel32.GetCompressedFileSizeW
            f.restype = ctypes.c_ulong
            lo = f(ctypes.c_wchar_p(path), ctypes.byref(hi))
            if lo != 0xFFFFFFFF or ctypes.GetLastError() == 0:
                return (hi.value << 32) + lo
        except Exception:
            pass
    blocks = getattr(st, "st_blocks", None)
    if blocks is not None and os.name != "nt":
        return min(st.st_size, blocks * 512)
    return st.st_size


def _is_link(entry):
    if entry.is_symlink():
        return True
    if hasattr(entry, "is_junction"):  # Python 3.12+
        return entry.is_junction()
    return bool(getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0) & 0x400)


class Scanner:
    """Walks a folder tree and builds Folder/File nodes. Safe to run in a thread."""

    def __init__(self, path, name=None):
        self.path = path
        self.name = name or path
        self.cancelled = False
        self.count = 0
        self.current = path
        self.result = None
        self.dev = None

    def run(self):
        if os.name != "nt":
            try:
                self.dev = os.stat(self.path).st_dev  # stay on one filesystem (like du -x)
            except OSError:
                pass
        self.result = self._walk(self.path, self.name, None)
        return self.result

    def _walk(self, path, name, parent):
        node = Folder(name, path, parent)
        if self.cancelled:
            return node
        self.current = path
        try:
            with os.scandir(path) as it:
                entries = list(it)
        except OSError:
            node.error = True
            return node
        for e in entries:
            if self.cancelled:
                break
            try:
                if e.is_dir(follow_symlinks=False):
                    if _is_link(e):
                        continue  # avoid double counting and loops
                    if self.dev is not None and e.stat(follow_symlinks=False).st_dev != self.dev:
                        continue
                    child = self._walk(e.path, e.name, node)
                    node.folders.append(child)
                    node.size += child.size
                    node.files += child.files
                else:
                    size = disk_size(e.path, e.stat(follow_symlinks=False))
                    node.file_list.append(File(e.name, e.path, size, node))
                    node.size += size
                    node.files += 1
                    self.count += 1
            except OSError:
                continue
        node.folders.sort(key=lambda c: c.size, reverse=True)
        node.file_list.sort(key=lambda f: f.size, reverse=True)
        return node


def apply_delta(start, dsize, dfiles):
    """Add (dsize, dfiles) to `start` and every ancestor above it."""
    for a in ancestors(start):
        a.size += dsize
        a.files += dfiles


def remove_node(node):
    """Detach a deleted node from its parent and subtract its weight from all ancestors.
    Returns (dsize, dfiles) applied (negative numbers)."""
    dsize, dfiles = -node.size, -node.files
    p = node.parent
    if p is not None:
        lst = p.folders if isinstance(node, Folder) else p.file_list
        for i, x in enumerate(lst):
            if x is node:
                del lst[i]
                break
        apply_delta(p, dsize, dfiles)
    node.deleted = True
    return dsize, dfiles


def mark_deleted(node):
    """Keep the node in the tree but with size 0, as gone from disk. Idempotent."""
    dsize, dfiles = -node.size, -node.files
    node.size = 0
    node.files = 0
    node.deleted = True
    if isinstance(node, Folder):
        node.folders = []
        node.file_list = []
    apply_delta(node.parent, dsize, dfiles)
    return dsize, dfiles


def build_fresh(node, register=None):
    """Re-read `node` from disk without touching the model. Returns a fresh detached
    Folder/File, or None if the path no longer exists (or changed kind)."""
    try:
        st = os.lstat(node.path)
    except OSError:
        return None
    is_dir = stat.S_ISDIR(st.st_mode)
    if isinstance(node, Folder):
        if not is_dir:
            return None
        sc = Scanner(node.path, node.name)
        if register:
            register(sc)
        return sc.run()
    if is_dir:
        return None
    return File(node.name, node.path, disk_size(node.path, st), None)


def apply_fresh(node, fresh):
    """Merge a fresh scan into `node` in place and propagate the delta to ancestors.
    fresh=None means the path is gone. Returns (dsize, dfiles)."""
    if fresh is None:
        return mark_deleted(node)
    dsize, dfiles = fresh.size - node.size, fresh.files - node.files
    node.size, node.files, node.deleted = fresh.size, fresh.files, False
    if isinstance(node, Folder) and isinstance(fresh, Folder):
        node.folders, node.file_list, node.error = fresh.folders, fresh.file_list, fresh.error
        for c in node.folders + node.file_list:
            c.parent = node
    apply_delta(node.parent, dsize, dfiles)
    return dsize, dfiles


def refresh_node(node):
    """Synchronous rescan of one node (used by tests; the UI uses a thread)."""
    return apply_fresh(node, build_fresh(node))


# ---------- drives, trash, file manager ----------

def list_drives():
    if os.name == "nt":
        drives = []
        try:
            mask = ctypes.windll.kernel32.GetLogicalDrives()
            drives = [f"{l}:\\" for i, l in enumerate(string.ascii_uppercase) if mask >> i & 1]
        except Exception:
            pass
        return drives or [f"{l}:\\" for l in string.ascii_uppercase if os.path.exists(f"{l}:\\")]
    drives = ["/"]
    if sys.platform == "darwin":
        try:
            drives += [os.path.join("/Volumes", d) for d in sorted(os.listdir("/Volumes"))
                       if os.path.isdir(os.path.join("/Volumes", d))]
        except OSError:
            pass
    else:
        try:
            with open("/proc/mounts", encoding="utf-8", errors="replace") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2 and parts[0].startswith("/dev/"):
                        mp = parts[1].replace("\\040", " ")
                        if mp != "/" and not mp.startswith(("/boot", "/snap")) and mp not in drives:
                            drives.append(mp)
        except OSError:
            pass
    return drives


if os.name == "nt":
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [
            ("hwnd", wintypes.HWND),
            ("wFunc", wintypes.UINT),
            ("pFrom", ctypes.c_void_p),
            ("pTo", ctypes.c_void_p),
            ("fFlags", ctypes.c_ushort),
            ("fAnyOperationsAborted", wintypes.BOOL),
            ("hNameMappings", ctypes.c_void_p),
            ("lpszProgressTitle", ctypes.c_void_p),
        ]

    FO_DELETE = 3
    FOF_NOCONFIRMATION = 0x0010
    FOF_ALLOWUNDO = 0x0040
    FOF_WANTNUKEWARNING = 0x4000  # warn if something cannot go to the bin and would be deleted for good


def move_to_trash(paths):
    """Send paths to the Recycle Bin / Trash. Returns False if no method is available."""
    if os.name == "nt":
        buf = ctypes.create_unicode_buffer("\0".join(paths) + "\0\0")
        op = SHFILEOPSTRUCTW()
        op.wFunc = FO_DELETE
        op.pFrom = ctypes.cast(buf, ctypes.c_void_p)
        op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_WANTNUKEWARNING
        ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
        return True
    try:
        from send2trash import send2trash
    except ImportError:
        send2trash = None
    for p in paths:
        try:
            if send2trash:
                send2trash(p)
            elif sys.platform == "darwin":
                subprocess.run(["osascript", "-e",
                                f'tell application "Finder" to delete POSIX file {json.dumps(p)}'],
                               check=False, capture_output=True)
            elif shutil.which("gio"):
                subprocess.run(["gio", "trash", p], check=False, capture_output=True)
            else:
                return False
        except Exception:
            pass
    return True


def delete_permanently(path):
    if os.path.isdir(path) and not os.path.islink(path):
        shutil.rmtree(path, ignore_errors=True)
    else:
        try:
            os.remove(path)
        except OSError:
            pass


def open_in_file_manager(node):
    try:
        if os.name == "nt":
            if isinstance(node, Folder):
                os.startfile(node.path)
            else:
                subprocess.run(["explorer", "/select,", node.path])
        elif sys.platform == "darwin":
            subprocess.run(["open", node.path] if isinstance(node, Folder) else ["open", "-R", node.path])
        else:
            target = node.path if isinstance(node, Folder) else os.path.dirname(node.path)
            subprocess.run(["xdg-open", target])
    except Exception:
        pass


# ---------- background jobs ----------

class Job:
    """A scan of a new path, or a refresh of existing nodes. Runs in a thread."""

    def __init__(self, kind, path=None, nodes=None, note=""):
        self.kind, self.path, self.nodes, self.note = kind, path, nodes or [], note
        self.cancelled = False
        self.done = False
        self.scanner = None
        self.base = 0
        self.result = None   # scan: Folder
        self.results = []    # refresh: [(node, fresh)]
        self.started = time.time()

    def cancel(self):
        self.cancelled = True
        if self.scanner:
            self.scanner.cancelled = True

    def progress(self):
        sc = self.scanner
        return self.base + (sc.count if sc else 0), (sc.current if sc else "")

    def _register(self, sc):
        if self.scanner:
            self.base += self.scanner.count
        self.scanner = sc
        sc.cancelled = self.cancelled

    def run(self):
        try:
            if self.kind == "scan":
                sc = Scanner(self.path)
                self._register(sc)
                self.result = sc.run()
            else:
                for n in self.nodes:
                    if self.cancelled:
                        break
                    fresh = build_fresh(n, self._register)
                    if self.cancelled:
                        break
                    self.results.append((n, fresh))
        finally:
            self.done = True


# ---------- window ----------

class App:
    COLS = ("size", "pct", "files", "path", "refresh")

    def __init__(self, root):
        self.root = root
        self.settings = Settings()
        set_language(self.settings.get("language") or detect_language())
        self.unit = self.settings.get("unit", "Auto")
        if self.unit not in ("Auto", "KB", "MB", "GB", "TB"):
            self.unit = "Auto"
        root.geometry("1180x680")
        self.job = None
        self.roots = []
        self.items = {}
        self.order = ("size", True)
        self.status_state = ("idle", {})

        self.strike = tkfont.nametofont("TkDefaultFont").copy()
        self.strike.configure(overstrike=True)
        self.bold = tkfont.nametofont("TkDefaultFont").copy()
        self.bold.configure(weight="bold")

        # row 1: path toolbar
        top = ttk.Frame(root, padding=(8, 8, 8, 2))
        top.pack(fill="x")
        self.lbl_path = ttk.Label(top)
        self.lbl_path.pack(side="left")
        self.path_var = tk.StringVar(value=self.settings.get("last_path") or (list_drives() or ["/"])[0])
        self.entry = ttk.Combobox(top, textvariable=self.path_var, width=48)
        self.entry.pack(side="left", padx=6, fill="x", expand=True)
        self.entry.bind("<Return>", lambda _e: self.scan())
        self.entry.bind("<<ComboboxSelected>>", lambda _e: self.root.after_idle(self.scan))
        self.entry.configure(postcommand=self.fill_path_choices)
        self.btn_browse = ttk.Button(top, command=self.browse_folder)
        self.btn_browse.pack(side="left", padx=2)
        self.btn_files = ttk.Button(top, command=self.browse_files)
        self.btn_files.pack(side="left", padx=2)
        self.btn_scan = ttk.Button(top, command=self.scan)
        self.btn_scan.pack(side="left", padx=2)
        self.btn_clear = ttk.Button(top, command=self.clear)
        self.btn_clear.pack(side="left", padx=(12, 0))

        # row 2: totals, unit, language
        bar2 = ttk.Frame(root, padding=(8, 2, 8, 2))
        bar2.pack(fill="x")
        self.summary = tk.StringVar()
        ttk.Label(bar2, textvariable=self.summary, font=self.bold).pack(side="left")
        self.lang_var = tk.StringVar(value=LANGUAGES.get(_lang, "English"))
        self.lang_box = ttk.Combobox(bar2, textvariable=self.lang_var, values=list(LANGUAGES.values()),
                                     state="readonly", width=9)
        self.lang_box.pack(side="right")
        self.lang_box.bind("<<ComboboxSelected>>", self.on_language)
        self.lbl_lang = ttk.Label(bar2)
        self.lbl_lang.pack(side="right", padx=(12, 4))
        self.unit_var = tk.StringVar(value=self.unit)
        self.unit_box = ttk.Combobox(bar2, textvariable=self.unit_var, values=["Auto", "KB", "MB", "GB", "TB"],
                                     state="readonly", width=6)
        self.unit_box.pack(side="right")
        self.unit_box.bind("<<ComboboxSelected>>", self.on_unit)
        self.lbl_unit = ttk.Label(bar2)
        self.lbl_unit.pack(side="right", padx=(12, 4))

        self.status = tk.StringVar()
        ttk.Label(root, textvariable=self.status, padding=(8, 0)).pack(fill="x")

        frame = ttk.Frame(root, padding=8)
        frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame, columns=self.COLS, displaycolumns=self.COLS, selectmode="extended")
        for col, width, anchor, stretch in (("#0", 330, "w", False), ("size", 100, "e", False),
                                            ("pct", 215, "w", False), ("files", 80, "e", False),
                                            ("path", 420, "w", True), ("refresh", 34, "center", False)):
            self.tree.column(col, width=width, anchor=anchor, stretch=stretch, minwidth=30)
        self.tree.tag_configure("deleted", foreground="#888888", font=self.strike)
        sy = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.sel = tk.StringVar()
        bottom = ttk.Frame(root, padding=(8, 0, 8, 8))
        bottom.pack(fill="x")
        ttk.Label(bottom, textvariable=self.sel).pack(side="left")
        self.btn_perm = ttk.Button(bottom, command=lambda: self.delete_selected(recycle=False))
        self.btn_perm.pack(side="right")
        self.btn_bin = ttk.Button(bottom, command=lambda: self.delete_selected(recycle=True))
        self.btn_bin.pack(side="right", padx=6)

        self.tree.bind("<<TreeviewOpen>>", self.on_open)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-1>", self.on_click)
        self.tree.bind("<Double-1>", self.show_in_manager)
        self.tree.bind("<Button-2>" if sys.platform == "darwin" else "<Button-3>", self.context_menu)
        self.tree.bind("<Delete>", lambda _e: self.delete_selected(recycle=True))
        self.tree.bind("<Shift-Delete>", lambda _e: self.delete_selected(recycle=False))
        self.tree.bind("<F5>", lambda _e: self.refresh_selected())
        self.tree.bind("<Control-a>", self.select_siblings)
        root.bind("<Escape>", lambda _e: self.job and self.job.cancel())
        root.bind("<Control-l>", lambda _e: (self.entry.focus_set(), self.entry.selection_range(0, "end")))
        root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.menu = tk.Menu(root, tearoff=0)
        for _ in range(5):
            self.menu.add_command()
        self.menu.insert_separator(3)  # show, copy, refresh | recycle, delete
        self.retext()
        self.fill_path_choices()

    # ----- text / language / units -----
    def set_status(self, key, **kw):
        self.status_state = (key, kw)
        self.status.set(tr(key, **kw))

    def set_status_text(self, text):
        self.status.set(text)
        self.status_state = ("idle", {})

    def retext(self):
        self.root.title(tr("title"))
        self.lbl_path.configure(text=tr("path"))
        self.btn_browse.configure(text=tr("browse"))
        self.btn_files.configure(text=tr("files_btn"))
        self.btn_scan.configure(text=tr("cancel") if self.job else tr("scan"))
        self.btn_clear.configure(text=tr("clear"))
        self.lbl_unit.configure(text=tr("unit"))
        self.lbl_lang.configure(text=tr("language"))
        self.btn_perm.configure(text=tr("btn_delete"))
        self.btn_bin.configure(text=tr("btn_recycle", bin=tr("bin")))
        entries = {0: ("menu_show", self.show_in_manager), 1: ("menu_copy", self.copy_path),
                   2: ("menu_refresh", self.refresh_selected),
                   4: ("menu_recycle", lambda: self.delete_selected(recycle=True)),
                   5: ("menu_delete", lambda: self.delete_selected(recycle=False))}
        for idx, (key, cmd) in entries.items():
            self.menu.entryconfigure(idx, label=tr(key, bin=tr("bin")), command=cmd)
        key, kw = self.status_state
        self.set_status(key, **kw)
        self.update_headings()
        self.update_all_rows()
        self.update_summary()
        self.on_select()

    def on_language(self, _e=None):
        code = next((c for c, n in LANGUAGES.items() if n == self.lang_var.get()), "en")
        set_language(code)
        self.settings.set("language", code)
        self.settings.save()
        self.retext()

    def on_unit(self, _e=None):
        self.unit = self.unit_var.get()
        self.settings.set("unit", self.unit)
        self.settings.save()
        self.update_headings()
        self.update_all_rows()
        self.update_summary()
        self.on_select()

    def u(self):
        return "auto" if self.unit == "Auto" else self.unit

    def fmt(self, n):
        return format_size(n, self.u())

    def update_summary(self):
        total = sum(r.size for r in self.roots)
        files = sum(r.files for r in self.roots)
        if self.unit == "Auto":
            scale = tr("scale_auto", u=detect_unit(total))
        else:
            scale = tr("scale", u=self.unit)
        self.summary.set(tr("total", size=self.fmt(total), n=format_number(files),
                            files=tr("file_one" if files == 1 else "file_many")) + "  ·  " + scale)

    def update_headings(self):
        names = {"#0": tr("col_name"), "size": tr("col_size") + (f" ({self.unit})" if self.unit != "Auto" else ""),
                 "pct": tr("col_pct"), "files": tr("col_files"), "path": tr("col_path"),
                 "refresh": tr("col_refresh")}
        col, desc = self.order
        for c, text in names.items():
            arrow = (" ▼" if desc else " ▲") if c == col else ""
            if c == "refresh":
                self.tree.heading(c, text=text, anchor="center")
            else:
                self.tree.heading(c, text=text + arrow, anchor="w", command=lambda c=c: self.sort_by(c))

    def on_close(self):
        self.settings.set("last_path", self.path_var.get())
        self.settings.save()
        self.root.destroy()

    # ----- choosing what to scan -----
    def fill_path_choices(self):
        seen, values = set(), []
        for p in list_drives() + self.settings.recent():
            if norm(p) not in seen:
                seen.add(norm(p))
                values.append(p)
        self.entry.configure(values=values)

    def browse_folder(self):
        start = self.path_var.get()
        folder = filedialog.askdirectory(initialdir=start if os.path.isdir(start) else None)
        if folder:
            self.scan(os.path.normpath(folder))

    def browse_files(self):
        for f in filedialog.askopenfilenames():
            self.add_file(os.path.normpath(f))

    def root_containing(self, path):
        for r in self.roots:
            if isinstance(r, Folder) and is_inside(path, r.path):
                return r
        return None

    def add_file(self, path):
        if self.root_containing(path):
            self.reveal(path)
            return
        for r in list(self.roots):
            if norm(r.path) == norm(path):
                self.drop_root(r)
        try:
            size = disk_size(path, os.stat(path))
        except OSError:
            self.set_status("cant_size", path=path)
            return
        node = File(os.path.basename(path), path, size, None)
        self.roots.append(node)
        self.insert_row("", node)
        self.sort_roots()
        self.update_summary()
        self.set_status("file_info", name=node.name, size=self.fmt(size))

    def scan(self, path=None):
        if self.job:  # the button doubles as Cancel
            self.job.cancel()
            return
        path = os.path.normpath((path if isinstance(path, str) else self.path_var.get()).strip().strip('"'))
        if os.path.isfile(path):
            self.add_file(path)
            return
        if not os.path.isdir(path):
            self.set_status("path_missing")
            return
        self.path_var.set(path)
        self.settings.add_recent(path)
        self.settings.set("last_path", path)
        self.settings.save()
        self.fill_path_choices()
        container = self.root_containing(path)
        if container:
            self.reveal(path)
            self.set_status("already", path=container.path)
            return
        self.start_job(Job("scan", path=path))

    def start_job(self, job):
        self.job = job
        self.btn_scan.configure(text=tr("cancel"))
        threading.Thread(target=job.run, daemon=True).start()
        self.poll()

    def poll(self):
        job = self.job
        if job is None:
            return
        if not job.done:
            n, cur = job.progress()
            self.set_status("scanning" if job.kind == "scan" else "refreshing", n=format_number(n), path=cur)
            self.root.after(200, self.poll)
            return
        self.job = None
        self.btn_scan.configure(text=tr("scan"))
        if job.kind == "scan":
            self.finish_scan(job)
        else:
            self.finish_refresh(job)

    def finish_scan(self, job):
        new = job.result
        for r in list(self.roots):  # a new scan replaces the same folder or anything inside it
            if norm(r.path) == norm(new.path) or is_inside(r.path, new.path):
                self.drop_root(r)
        self.roots.append(new)
        iid = self.insert_row("", new)
        self.tree.item(iid, open=True)
        self.fill(new)
        self.sort_roots()
        self.tree.see(iid)
        self.update_summary()
        text = tr("scan_done", path=new.path, size=self.fmt(new.size), n=format_number(new.files),
                  files=tr("file_one" if new.files == 1 else "file_many"), s=time.time() - job.started)
        self.set_status_text(text + (tr("scan_cancelled") if job.cancelled else ""))

    def drop_root(self, r):
        self.roots.remove(r)
        if r.iid and self.tree.exists(r.iid):
            self.forget(r.iid)
            self.tree.delete(r.iid)

    def clear(self):
        if self.job:
            self.job.cancel()
        self.tree.delete(*self.tree.get_children())
        self.roots.clear()
        self.items.clear()
        self.sel.set("")
        self.update_summary()

    # ----- rows -----
    def values(self, node):
        if node.parent is None or node.deleted:
            pct = ""
        else:
            frac = node.size / (node.parent.size or 1)
            pct = f"{bar(frac)} {format_number(frac * 100, 1)}%"
        files = format_number(node.files) if isinstance(node, Folder) else ""
        return (self.fmt(node.size), pct, files, node.path, "↻")

    def label(self, node):
        if isinstance(node, Folder):
            text = "📁 " + (node.path if node.parent is None else node.name)
            if node.error:
                text += "  " + tr("unreadable")
        else:
            text = "📄 " + node.name
        if node.deleted:
            text += "  " + tr("deleted_tag")
        return text

    def set_row(self, node):
        if node.iid and self.tree.exists(node.iid):
            self.tree.item(node.iid, text=self.label(node), values=self.values(node),
                           tags=("deleted",) if node.deleted else ())

    def insert_row(self, parent_iid, node):
        iid = self.tree.insert(parent_iid, "end", text=self.label(node), values=self.values(node),
                               tags=("deleted",) if node.deleted else ())
        node.iid = iid
        self.items[iid] = node
        if isinstance(node, Folder) and (node.folders or node.file_list):
            self.tree.insert(iid, "end", text="…", tags=("marker",))
        return iid

    def update_all_rows(self):
        for node in self.items.values():
            self.set_row(node)

    def forget(self, iid):
        for child in self.tree.get_children(iid):
            self.forget(child)
        node = self.items.pop(iid, None)
        if node is not None and node.iid == iid:
            node.iid = None

    def unfilled(self, folder):
        kids = self.tree.get_children(folder.iid)
        return len(kids) == 1 and "marker" in self.tree.item(kids[0], "tags")

    def fill(self, folder):
        iid = folder.iid
        for child in self.tree.get_children(iid):
            self.forget(child)
        self.tree.delete(*self.tree.get_children(iid))
        for n in self.sorted_nodes(folder.folders + folder.file_list[:MAX_FILES]):
            self.insert_row(iid, n)
        rest = len(folder.file_list) - MAX_FILES
        if rest > 0:
            self.tree.insert(iid, "end", text=tr("more_files", n=format_number(rest)))

    def on_open(self, _e):
        node = self.items.get(self.tree.focus())
        if isinstance(node, Folder) and self.unfilled(node):
            self.fill(node)

    # ----- sorting -----
    def sorted_nodes(self, nodes):
        col, desc = self.order
        keys = {
            "#0": lambda n: n.name.casefold(),
            "size": lambda n: n.size,
            "pct": lambda n: n.size,
            "files": lambda n: n.files,
            "path": lambda n: n.path.casefold(),
        }
        return sorted(nodes, key=keys.get(col, keys["size"]), reverse=desc)

    def sort_roots(self):
        for i, r in enumerate(self.sorted_nodes(self.roots)):
            if r.iid:
                self.tree.move(r.iid, "", i)

    def reorder(self, folder):
        shown = [n for n in folder.folders + folder.file_list if n.iid]
        for i, n in enumerate(self.sorted_nodes(shown)):
            self.tree.move(n.iid, folder.iid, i)

    def sort_by(self, col):
        cur, desc = self.order
        self.order = (col, not desc) if col == cur else (col, col in ("size", "pct", "files"))
        self.update_headings()
        self.sort_roots()
        for node in list(self.items.values()):
            if isinstance(node, Folder) and node.iid and not self.unfilled(node):
                self.reorder(node)

    # ----- selection -----
    def selected(self):
        """Selected nodes, minus those already covered by a selected folder."""
        nodes = [self.items[i] for i in self.tree.selection() if i in self.items]
        ids = {id(n) for n in nodes}
        return [n for n in nodes if not any(id(a) in ids for a in ancestors(n.parent))]

    def on_select(self, _e=None):
        nodes = self.selected()
        if not nodes:
            self.sel.set("")
            return
        self.sel.set(tr("sel", n=len(nodes), size=self.fmt(sum(n.size for n in nodes))))

    def select_siblings(self, _e=None):
        focus = self.tree.focus()
        if focus:
            sibs = [i for i in self.tree.get_children(self.tree.parent(focus)) if i in self.items]
            self.tree.selection_set(sibs)
        return "break"

    def reveal(self, path):
        root = self.root_containing(path)
        if root is None:
            return
        node = root
        for part in os.path.relpath(path, root.path).split(os.sep):
            if self.unfilled(node):
                self.fill(node)
            self.tree.item(node.iid, open=True)
            nxt = next((h for h in node.folders + node.file_list
                        if os.path.normcase(h.name) == os.path.normcase(part)), None)
            if nxt is None:
                break
            node = nxt
        if node.iid is None:
            self.set_status("file_info", name=path, size=self.fmt(node.size))
            return
        self.tree.see(node.iid)
        self.tree.selection_set(node.iid)
        self.tree.focus(node.iid)

    # ----- actions -----
    def show_in_manager(self, event=None):
        if event is not None and self.refresh_column_hit(event):
            return
        node = self.items.get(self.tree.focus())
        if node is not None:
            open_in_file_manager(node)

    def copy_path(self):
        nodes = self.selected()
        if nodes:
            self.root.clipboard_clear()
            self.root.clipboard_append("\n".join(n.path for n in nodes))

    def context_menu(self, event):
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        if iid not in self.tree.selection():
            self.tree.selection_set(iid)
        self.tree.focus(iid)
        self.menu.tk_popup(event.x_root, event.y_root)

    def refresh_column_hit(self, event):
        return (self.tree.identify_region(event.x, event.y) == "cell"
                and self.tree.identify_column(event.x) == f"#{self.COLS.index('refresh') + 1}"
                and self.tree.identify_row(event.y) in self.items)

    def on_click(self, event):
        if self.refresh_column_hit(event):
            node = self.items[self.tree.identify_row(event.y)]
            self.refresh_nodes([node])
            return "break"

    def refresh_selected(self):
        self.refresh_nodes(self.selected())

    def refresh_nodes(self, nodes, note=""):
        ids = {id(n) for n in nodes}
        nodes = [n for n in nodes if not any(id(a) in ids for a in ancestors(n.parent))]
        if not nodes:
            return
        if self.job:
            self.set_status("busy")
            return
        self.start_job(Job("refresh", nodes=nodes, note=note))

    def top_of(self, node):
        for a in ancestors(node):
            if a.parent is None:
                return a

    def finish_refresh(self, job):
        if job.cancelled:
            self.set_status("refresh_cancelled")
            return
        total, gone, done = 0, 0, 0
        for node, fresh in job.results:
            if not any(r is self.top_of(node) for r in self.roots):
                continue  # cleared or replaced while refreshing
            dsize, _ = apply_fresh(node, fresh)
            total += dsize
            gone += fresh is None
            done += 1
            self.rebuild_rows(node)
            self.sync_up(node)
        self.update_summary()
        self.on_select()
        msg = job.note + tr("refresh_done", n=done, delta=format_delta(total, self.u()))
        if gone:
            msg += tr("refresh_gone", g=gone)
        self.set_status_text(msg + ".")

    def rebuild_rows(self, node):
        """Re-create the child rows of a node after its contents changed."""
        if not node.iid or not self.tree.exists(node.iid) or not isinstance(node, Folder):
            return
        kids = self.tree.get_children(node.iid)
        populated = bool(kids) and "marker" not in self.tree.item(kids[0], "tags")
        for k in kids:
            self.forget(k)
        self.tree.delete(*kids)
        if populated and (node.folders or node.file_list):
            self.fill(node)
        elif node.folders or node.file_list:
            self.tree.insert(node.iid, "end", text="…", tags=("marker",))

    def sync_up(self, start):
        """Redraw `start` and all ancestors, plus their visible children (percentages change)."""
        for a in ancestors(start):
            self.set_row(a)
            if isinstance(a, Folder):
                for c in a.folders + a.file_list[:MAX_FILES]:
                    self.set_row(c)
                if a.iid and not self.unfilled(a):
                    self.reorder(a)
        self.sort_roots()

    def delete_selected(self, recycle=True):
        if self.job:
            self.set_status("busy")
            return
        nodes = self.selected()
        if not nodes:
            return
        total = sum(n.size for n in nodes)
        lst = "\n".join(n.path for n in nodes[:12])
        if len(nodes) > 12:
            lst += "\n" + tr("and_more", n=len(nodes) - 12)
        if recycle:
            ok = messagebox.askyesno(tr("ask_recycle_title", bin=tr("bin")),
                                     tr("ask_recycle", n=len(nodes), size=self.fmt(total), list=lst, bin=tr("bin")))
        else:
            ok = messagebox.askyesno(tr("ask_delete_title"),
                                     tr("ask_delete", n=len(nodes), size=self.fmt(total), list=lst),
                                     icon="warning", default="no")
        if not ok:
            return
        self.set_status("deleting")
        self.root.update_idletasks()
        if recycle:
            if not move_to_trash([n.path for n in nodes]):
                self.set_status("no_trash")
                return
        else:
            for n in nodes:
                delete_permanently(n.path)

        gone = [n for n in nodes if not os.path.lexists(n.path)]
        left = [n for n in nodes if os.path.lexists(n.path)]
        freed = sum(n.size for n in gone)
        parents = []
        for n in gone:
            iid = n.iid
            remove_node(n)  # subtracts size and file count from every ancestor
            if n.parent is None:
                self.roots = [r for r in self.roots if r is not n]
            else:
                parents.append(n.parent)
            if iid and self.tree.exists(iid):
                self.forget(iid)
                self.tree.delete(iid)
        for p in parents:
            self.sync_up(p)
        self.update_summary()
        msg = tr("deleted_msg", n=len(gone), size=self.fmt(freed))
        if recycle and gone:
            msg += tr("in_bin", bin=tr("bin"))
        if left:
            msg += tr("failed", n=len(left))
        self.set_status_text(msg + ".")
        self.on_select()
        if left:  # partly deleted: measure again just those
            self.refresh_nodes(left, note=msg + ". ")


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # crisp text on scaled displays
    except Exception:
        pass
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
