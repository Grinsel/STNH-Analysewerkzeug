import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import gui  # noqa: E402
except Exception:  # noqa: BLE001 – ohne Konsole verschwände das Werkzeug sonst ohne ein Wort
    import traceback
    text, saved = traceback.format_exc(), None
    try:
        import trouble
        saved = trouble.emergency(HERE, trouble.version_here(HERE), text)
    except Exception:  # noqa: BLE001
        pass
    from tkinter import Tk, messagebox
    Tk().withdraw()
    messagebox.showerror("A.R.G.U.S.", "Das Werkzeug startet nicht:\n\n" + text.strip().splitlines()[-1] + ("\n\nEin Bericht zum Weitergeben liegt hier, ohne deinen Namen:\n" + str(saved) if saved else ""))
    sys.exit(1)

gui.main()
