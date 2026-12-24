"""Native EXE entry point, used by the Windows build."""
import sys
import traceback
from pathlib import Path


def main():
    checking = "--studio-build-check" in sys.argv[1:]
    try:
        import translator_app as studio
        if checking:
            # Verify bundled Tcl/Tk, Pillow and artwork without creating a Studio
            # instance or reading/writing configuration, history, or API keys.
            icon = Path(studio.__file__).with_name("PadlizsanStudio.ico")
            with studio.Image.open(icon) as picture:
                artwork = picture.convert("RGBA")
            root = studio.tk.Tk()
            try:
                root.withdraw()
                # Exercise the bundled Tk/Pillow bridge as well as the ICO decoder.
                # iconphoto avoids rejecting a valid EXE icon merely because a
                # particular Tk version cannot parse PNG-compressed ICO entries.
                photo = studio.ImageTk.PhotoImage(artwork, master=root)
                root.iconphoto(True, photo)
                root.update_idletasks()
            finally:
                root.destroy()
            return 0
        studio.main()
        return 0
    except Exception as error:
        if checking:
            if getattr(sys, "frozen", False):
                try:
                    Path(sys.executable).with_name("studio_build_error.txt").write_text(
                        traceback.format_exc(), encoding="utf-8")
                except OSError:
                    pass
        else:
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(
                    None, "A Padlizsán Studio indítása sikertelen.\n\n"
                    f"{type(error).__name__}: {error}\n\n"
                    "Futtasd újra az install.bat fájlt.",
                    "Padlizsán Studio", 0x10)
            except Exception:
                pass
        return 1


if __name__ == "__main__":
    sys.exit(main())
