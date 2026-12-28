"""Stimmen die Anleitungen? Start: python -m unittest discover tests"""
import ast
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import gui  # noqa: E402
from appcase import AppCase  # noqa: E402

FILES = [ROOT / "ANLEITUNG.md", *sorted((ROOT / "anleitung").glob("*.md"))]
plain = lambda s: re.sub(r"\s+", " ", re.sub(r"[\s….:]+$", "", s.strip()))


def in_the_code() -> tuple[set[str], list[re.Pattern]]:
    """Alle Texte des Werkzeugs. Was der Code erst zusammensetzt, zum Beispiel mit einer Zahl, als Muster."""
    exact, made = set(), []
    for p in (*ROOT.glob("*.py"), *ROOT.glob("*.pyw")):
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) < 200:
                exact.add(plain(n.value))
            if isinstance(n, ast.JoinedStr) and any(isinstance(v, ast.Constant) and len(v.value.strip(" :…")) > 2 for v in n.values):
                if isinstance(n.values[0], ast.Constant) and len(n.values[0].value) > 8:
                    exact.add(plain(re.sub(r"\s*\($", "", n.values[0].value)))
                made.append(re.compile("".join(re.escape(re.sub(r"\s+", " ", v.value)) if isinstance(v, ast.Constant) else ".{1,12}" for v in n.values)))
    return exact, made


def anchor(head: str) -> str:
    """So macht GitHub aus einer Überschrift das Ziel eines Links."""
    return re.sub(r"[^\w\- ]", "", head.strip().lower()).replace(" ", "-")


class Guides(unittest.TestCase):
    def test_every_button_is_called_like_this(self):
        """Fett sind in den Anleitungen nur Namen aus dem Werkzeug."""
        exact, made = in_the_code()
        for f in FILES:
            names = {b for line in f.read_text(encoding="utf-8").splitlines() for b in re.findall(r"\*\*(.+?)\*\*", re.sub(r"`[^`]*`", "x", line))}
            with self.subTest(file=f.name):
                self.assertEqual(sorted(b for b in names if plain(b) not in exact and not any(p.fullmatch(b) or p.fullmatch(plain(b)) for p in made)), [])

    def test_every_link_leads_somewhere(self):
        for f in FILES:
            for to in re.findall(r"\]\(([^)\s]+)\)", f.read_text(encoding="utf-8")):
                with self.subTest(file=f.name, to=to):
                    if to.startswith("http"):
                        self.assertTrue(to.startswith("https://"))
                        continue
                    name, _, at = to.partition("#")
                    there = (f.parent / name).resolve() if name else f
                    self.assertTrue(there.is_file())
                    if at:
                        self.assertIn(at, [anchor(h) for h in re.findall(r"^#+ (.+)$", there.read_text(encoding="utf-8"), re.M)])

    def test_the_first_one_stays_short_and_every_level_has_one(self):
        words = re.sub(r"!\[.*?\]\(.*?\)", "", (ROOT / "anleitung" / "anfaenger.md").read_text(encoding="utf-8")).split()
        self.assertLess(len(words), 1000)                    # zwei Seiten
        self.assertEqual({f.stem for f in FILES[1:]}, set(gui.MODES))


class InTheTool(AppCase):
    def test_long_sentences_wrap_in_a_narrow_window(self):
        app, b = self.app, self.app.beginner
        app.set_mode("anfaenger")
        app.deiconify()
        for wide in (1300, 900):
            app.geometry(f"{wide}x760")
            for step in range(4):
                b.go(step)
                app.update()
                app.update()
                for w, left in b.long:
                    if w.winfo_viewable():
                        self.assertLessEqual(w.winfo_x() + w.winfo_reqwidth(), b.pages[step].winfo_width() + 1, (wide, step, str(w.cget("text"))[:40]))

    def test_the_button_opens_the_guide_for_the_level(self):
        for mode in gui.MODES:
            self.app.set_mode(mode)
            with mock.patch.object(gui.webbrowser, "open") as go:
                self.app.show_guide()
            go.assert_called_once_with(f"https://github.com/Spock55000/STNH-Analysewerkzeug/blob/master/anleitung/{mode}.md")


if __name__ == "__main__":
    unittest.main()
