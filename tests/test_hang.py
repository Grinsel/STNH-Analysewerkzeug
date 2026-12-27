"""Hält ein offenes Menü oder ein festgehaltenes Fenster unter Windows das Werkzeug an? Mit echten Fenstern in einem eigenen Prozess, nur auf GitHub. Start: python -m unittest discover tests"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHILD = r'''
import ctypes, json, sys, threading, time, tkinter as tk
from pathlib import Path
sys.path.insert(0, ROOT)
import crash, winstate
debug, what = Path(sys.argv[1]), sys.argv[2]
u = ctypes.windll.user32
root = tk.Tk(); root.geometry("300x200+20+20"); root.update()
menu = tk.Menu(root, tearoff=0); menu.add_command(label="a")
seen, notes, beats, states = [], [], [], []
run = crash.Run(debug, "1", seen.append, hang=1.5)
run.note = lambda kind, text: notes.append(text)
run.start()
def alive():
    run.beat(); beats.append(time.monotonic()); root.after(50, alive)
alive()
thread, frame = threading.get_native_id(), int(root.wm_frame(), 16)
def drive():
    time.sleep(1)
    if what == "move":
        u.PostMessageW(frame, 0x0112, 0xF010, 0)
    for _ in range(16):
        time.sleep(.25)
        if s := winstate.look(thread):
            states.append((s.menu, s.moving))
    for _ in range(40):
        s = winstate.look(thread)
        if not s or not s.held:
            break
        for hwnd in (s.owner or frame, frame):
            u.PostMessageW(hwnd, 0x001F, 0, 0); u.PostMessageW(hwnd, 0x0100, 0x1B, 0)
        time.sleep(.2)
    time.sleep(1)
    over.append(1)
over = []
threading.Thread(target=drive, daemon=True).start()
if what == "menu":
    root.after(900, lambda: menu.tk_popup(60, 60))
def end():
    root.destroy() if over else root.after(100, end)
end()
root.mainloop()
run.stop()
log = debug / "haenger.log"
print("ERGEBNIS" + json.dumps({"gap": max(b - a for a, b in zip(beats, beats[1:])), "states": states, "notes": notes, "seen": seen, "log": log.read_text(encoding="utf-8") if log.exists() else ""}))
'''


@unittest.skipUnless(sys.platform == "win32" and os.environ.get("GITHUB_ACTIONS"), "öffnet echte Fenster, darum nur auf GitHub")
class Modal(unittest.TestCase):
    def play(self, what):
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable, "-X", "utf8", "-c", CHILD.replace("ROOT", repr(str(ROOT)), 1), d, what], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertIn("ERGEBNIS", p.stdout, p.stderr[-2000:])
        got = json.loads(p.stdout.split("ERGEBNIS")[1])
        print(f"\n{what}: längste Pause {got['gap']:.1f} s, Zustände {sorted(set(map(tuple, got['states'])))}, Protokoll {got['notes']}")
        return got

    def test_a_menu_or_a_held_window_is_never_a_failure(self):
        for what, at in (("menu", 0), ("move", 1)):
            with self.subTest(what):
                got = self.play(what)
                self.assertTrue(any(s[at] for s in got["states"]), got)                       # Windows nennt den Zustand
                self.assertEqual((got["log"], got["seen"]), ("", []))
                if got["gap"] > 2:
                    self.assertIn("Kein Fehler", got["notes"][0])


if __name__ == "__main__":
    unittest.main()
