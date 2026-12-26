"""Aufräumen nur im Haupt-Thread (cleaner.py). Start: python -m unittest discover tests"""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import cleaner  # noqa: E402
from appcase import AppCase, no_window  # noqa: E402

# Viele alte Variablen in Kreisen, dazu viele Threads, die beim Anlaufen genug anlegen, damit Python von selbst aufräumen würde.
# Läuft in einem eigenen Programm: Hängt es, endet es mit der Zeitgrenze und nimmt die anderen Tests nicht mit
STORM = """
import gc, sys, threading, tkinter as tk
sys.path.insert(0, sys.argv[1])
import cleaner
root = tk.Tk()
root.withdraw()
gc.set_threshold(5, 1, 1)
cleaner.start(root)
where = []

class Old(tk.StringVar):
    def __del__(self):
        where.append(threading.current_thread() is threading.main_thread())
        super().__del__()

def work():
    return [[n] for n in range(200)]

def storm():
    on = gc.isenabled()                 # nach cleaner.start aus
    for _ in range(300):
        gc.disable()                    # nicht schon hier aufräumen, erst im neuen Thread
        v = Old(root)
        v.me = v
        del v
        t = threading.Thread(target=work)
        if on:
            gc.enable()
        t.start()
        t.join()
    gc.collect()
    print(len(where), all(where))
    root.destroy()
root.after(0, storm)
root.mainloop()
"""


class Rules(unittest.TestCase):
    def test_slow_ones_come_less_often(self):
        self.assertEqual(cleaner.pause(0.001), cleaner.LEAST)
        self.assertAlmostEqual(cleaner.pause(0.11), 11)

    def test_many_threads_and_old_variables(self):
        if why := no_window():
            self.skipTest(why)
        got = subprocess.run([sys.executable, "-c", STORM, str(ROOT)], capture_output=True, text=True, timeout=60)
        self.assertEqual((got.stdout.strip(), got.returncode), ("300 True", 0), got.stderr)


class InTheTool(AppCase):
    def test_python_does_not_clean_up_by_itself(self):
        import gc
        self.assertFalse(gc.isenabled())


if __name__ == "__main__":
    unittest.main()
