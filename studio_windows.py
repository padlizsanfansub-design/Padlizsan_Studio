"""Padlizsán Studio Windows shell identity and taskbar/window icons."""
import os
from pathlib import Path

APP_USER_MODEL_ID = "Padlizsanfansub.PadlizsanStudio.Desktop"


def set_app_identity():
    """Give the Studio a persistent, version-independent taskbar identity."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        api = ctypes.WinDLL("shell32", use_last_error=True)
        fn = api.SetCurrentProcessExplicitAppUserModelID
        fn.argtypes = [ctypes.c_wchar_p]
        fn.restype = ctypes.c_long  # HRESULT
        return fn(APP_USER_MODEL_ID) == 0
    except Exception:
        # The GUI must remain usable even on a restricted Windows environment.
        return False


def _apply_native_icons(root, path):
    """Set big/small WM_SETICON on the actual Win32 top-level HWND.

    Tk's winfo_id points at the client HWND; GetAncestor gets the wrapper.
    Win32 pointer types are explicitly declared for 64-bit Python.
    """
    if os.name != "nt":
        return False
    try:
        import ctypes as c
        from ctypes import wintypes as w
        u = c.WinDLL("user32", use_last_error=True)
        u.GetAncestor.argtypes = [w.HWND, w.UINT]
        u.GetAncestor.restype = w.HWND
        u.GetSystemMetrics.argtypes = [c.c_int]
        u.GetSystemMetrics.restype = c.c_int
        u.LoadImageW.argtypes = [w.HINSTANCE, w.LPCWSTR, w.UINT, c.c_int, c.c_int, w.UINT]
        u.LoadImageW.restype = w.HANDLE
        u.SendMessageW.argtypes = [w.HWND, w.UINT, c.c_size_t, c.c_ssize_t]
        u.SendMessageW.restype = c.c_ssize_t
        hwnd = u.GetAncestor(root.winfo_id(), 2) or root.winfo_id()  # GA_ROOT
        if not hwnd:
            return False
        icons = getattr(root, "_padlizsan_native_icons", None)
        if icons is None:
            icons = {}
            root._padlizsan_native_icons = icons
        for kind, cx, cy in ((1, 11, 12), (0, 49, 50)):  # ICON_BIG / ICON_SMALL
            if kind not in icons:
                width = u.GetSystemMetrics(cx) or (32 if kind else 16)
                height = u.GetSystemMetrics(cy) or (32 if kind else 16)
                icon = u.LoadImageW(None, str(path), 1, width, height, 0x0010)  # IMAGE_ICON, LR_LOADFROMFILE
                if icon:
                    icons[kind] = icon
            if kind in icons:
                # The icon handles stay valid for the lifetime of the process.
                u.SendMessageW(hwnd, 0x0080, kind, icons[kind])  # WM_SETICON
        return bool(icons)
    except Exception:
        return False


def set_window_icon(root, path):
    """Set Tk's default icon for all windows, then reinforce native taskbar icons."""
    if os.name != "nt":
        return False
    path = Path(path).resolve()
    if not path.is_file():
        return False
    success = False
    try:
        root.iconbitmap(default=str(path))
        root.iconbitmap(str(path))
        success = True
    except Exception:
        # Some Windows/Tk combinations may not support the default option.
        try:
            root.iconbitmap(str(path))
            success = True
        except Exception:
            pass
    if not success:
        # Some Tk builds reject PNG-compressed ICO entries even though the
        # Windows shell accepts the file. Decode them with the existing Pillow.
        try:
            from PIL import Image, ImageTk
            with Image.open(path) as source:
                image = source.convert("RGBA")
            root._padlizsan_icon_photo = ImageTk.PhotoImage(image, master=root)
            root.iconphoto(True, root._padlizsan_icon_photo)
            success = True
        except Exception:
            pass
    # On a newly created Tk window the native wrapper may not yet be ready.
    # Run after initial layout and on the root's map/remap, not on all child widgets.
    def on_map(event):
        if event.widget is root:
            _apply_native_icons(root, path)
    try:
        root.bind("<Map>", on_map, add="+")
        root.after_idle(lambda: _apply_native_icons(root, path))
    except Exception:
        pass
    return success
