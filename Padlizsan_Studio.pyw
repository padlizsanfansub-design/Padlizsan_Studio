"""Ablakos (konzol nélküli) indító. Nincs új függőség."""
import os
import subprocess
import sys
from pathlib import Path


def show_startup_error(message):
    # pythonw alatt nincs konzol, ezért a hibát natív ablakban tesszük láthatóvá.
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, message, "Padlizsán Studio – Indítási hiba", 0x10)
            return
        except Exception:
            pass
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Padlizsán Studio – Indítási hiba", message, parent=root)
        root.destroy()
    except Exception:
        if sys.stderr is not None:
            print(message, file=sys.stderr)


def launch():
    folder = Path(__file__).resolve().parent
    if os.name == "nt":
        app_dir = folder / "Studio_APP" / "PadlizsanStudio"
        app_exe = app_dir / "PadlizsanStudio.exe"
        if app_exe.is_file() and (app_dir / ".studio-app-ready").is_file() and "--python-mode" not in sys.argv:
            subprocess.Popen([str(app_exe)], cwd=str(folder), creationflags=subprocess.CREATE_NO_WINDOW)
            return 0
        # Fallback for development/troubleshooting. The daily shortcut always uses the EXE.
        pythonw = folder / "venv" / "Scripts" / "pythonw.exe"
        if not pythonw.is_file():
            show_startup_error("A Studio virtuális Python-környezete még nincs telepítve.\n\n"
                               "Futtasd az install.bat fájlt, majd indítsd az asztali Padlizsán Studio ikont.")
            return 1
        # A .pyw fájlra dupla kattintva a társított globális Python indulhat.
        # Ebben az esetben automatikusan a projekthez tartozó ablakos interpreterre váltunk.
        if Path(sys.prefix).resolve() != (folder / "venv").resolve() or Path(sys.executable).name.lower() != "pythonw.exe":
            if "--studio-venv" in sys.argv:
                show_startup_error("Nem sikerült a Studio ablakos Python-környezetére váltani.\n"
                                   "Futtasd újra az install.bat fájlt.")
                return 1
            subprocess.Popen([str(pythonw), str(Path(__file__).resolve()), "--studio-venv"] + (["--python-mode"] if "--python-mode" in sys.argv else []),
                             cwd=str(folder), creationflags=subprocess.CREATE_NO_WINDOW)
            return 0
    os.chdir(folder)
    from translator_app import main
    main()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(launch())
    except Exception as exc:
        show_startup_error("A Padlizsán Studio nem tudott elindulni.\n\n"
                           f"{type(exc).__name__}: {exc}\n\n"
                           "Ellenőrizd a Python 3.11 telepítését, majd szükség esetén futtasd az install.bat fájlt.")
        sys.exit(1)
