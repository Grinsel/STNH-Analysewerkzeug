"""Stimmen die Anleitungen? Start: python -m unittest discover tests"""
import ast
import re
import sys
import tempfile
import time
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import gui  # noqa: E402
import guide  # noqa: E402
import guidesite  # noqa: E402
import guidewords  # noqa: E402
import online  # noqa: E402
from appcase import AppCase  # noqa: E402

FILES = [ROOT / "ANLEITUNG.md", *sorted((ROOT / "anleitung").glob("*.md"))]              # Deutsch, daraus entstehen alle anderen
OTHERS = sorted((ROOT / "anleitung").glob("*/*.md"))                                    # anleitung/<Sprache>/<Stufe>.md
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


def sections(f: Path) -> list[str]:
    """Text je Überschrift, davor leer."""
    return re.split(r"(?m)^#{1,3} ", f.read_text(encoding="utf-8"))


class Guides(unittest.TestCase):
    def test_every_button_is_called_like_this(self):
        """Fett sind in den Anleitungen nur Namen aus dem Werkzeug."""
        exact, made = in_the_code()
        for f in FILES:
            names = {b for line in f.read_text(encoding="utf-8").splitlines() for b in re.findall(r"\*\*(.+?)\*\*", re.sub(r"`[^`]*`", "x", line))}
            with self.subTest(file=f.name):
                self.assertEqual(sorted(b for b in names if plain(b) not in exact and not any(p.fullmatch(b) or p.fullmatch(plain(b)) for p in made)), [])

    def test_every_link_leads_somewhere(self):
        for f in (*FILES, *OTHERS):
            for to in re.findall(r"\]\(([^)\s]+)\)", f.read_text(encoding="utf-8")):
                with self.subTest(file=f.relative_to(ROOT).as_posix(), to=to):
                    if to.startswith("http"):
                        self.assertTrue(to.startswith("https://"))
                        continue
                    name, _, at = to.partition("#")
                    there = (f.parent / name).resolve() if name else f
                    self.assertTrue(there.is_file())
                    if at:
                        self.assertIn(at, [mark for _, _, mark in guidesite.Guide(there, "", "").heads])

    def test_translations_say_the_same_and_name_the_buttons_right(self):
        """Gleich viele Abschnitte, Listenpunkte, Bilder und Tabellenzeilen, derselbe Code, und jeder Knopf heißt wie im Werkzeug in dieser Sprache."""
        code = lambda t: Counter(re.findall(r"`([^`]+)`", t))
        shape = lambda t: [len(re.findall(rx, t, re.M)) for rx in (r"^> ", r"^- ", r"^  - ", r"^\d+\. ", r"^\|", r"^!\[")]
        for f in OTHERS:
            lang, german = f.parent.name, ROOT / "anleitung" / f.name
            here, there = sections(f), sections(german)
            with self.subTest(file=f"{lang}/{f.name}"):
                self.assertIn(lang, guidesite.LANGUAGES)
                self.assertEqual([d for d, _, _ in guidesite.Guide(f, "", "").heads], [d for d, _, _ in guidesite.Guide(german, "", "").heads])
            for mine, de in zip(here, there):
                with self.subTest(file=f"{lang}/{f.name}", part=de.split("\n")[0]):
                    self.assertEqual(shape(mine), shape(de))
                    self.assertEqual(code(mine), code(de))
                    wanted, open_ = Counter(), 0
                    for b in guidewords.bolds(de):
                        said = guidewords.name(b, lang)
                        wanted.update([plain(said)] if said else [])
                        open_ += not said                        # heißt überall gleich oder steht nicht als Ganzes in der Tabelle
                    got = Counter(plain(b) for b in guidewords.bolds(mine))
                    self.assertEqual(wanted - got, Counter(), "fehlt")
                    self.assertEqual(sum((got - wanted).values()), open_, f"zu viel: {got - wanted}")

    def test_the_tab_for_the_cases_has_its_own_name(self):
        """„Meldungen“ ist der Reiter. Allein steht das Wort im Werkzeug auch für andere Nachrichten und heißt dann in vielen Sprachen anders."""
        for f in OTHERS:
            tab = guidewords.name("📋 Meldungen", f.parent.name).replace("📋", "").strip()
            for mine, de in zip(sections(f), sections(ROOT / "anleitung" / f.name)):
                if n := de.count("„Meldungen“"):
                    with self.subTest(file=f"{f.parent.name}/{f.name}", part=de.split("\n")[0]):
                        self.assertGreaterEqual(mine.count(tab[:6]), n)               # nur der Anfang: Finnisch beugt ihn und schreibt „Ilmoitukset-välilehti“

    def test_every_language_has_the_first_one(self):
        for lang in guidesite.LANGUAGES:
            if lang != "de" and any(f.parent.name == lang for f in OTHERS):
                self.assertTrue((ROOT / "anleitung" / lang / "anfaenger.md").is_file(), lang)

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
            for answer, target in ((b'{"guide": 1}', f"https://spock55000.github.io/STNH-Analysewerkzeug/de/{mode}.html"), (b"<html>", f"https://github.com/Spock55000/STNH-Analysewerkzeug/blob/master/anleitung/{mode}.md"), (None, f"https://github.com/Spock55000/STNH-Analysewerkzeug/blob/master/anleitung/{mode}.md")):
                self.app.guide_there, asked = False, []

                def read(url, most):
                    asked.append(url)
                    if answer is None:
                        raise online.NotThere("Die Seite ist nicht zu erreichen.")
                    return answer
                with self.subTest(mode=mode, answer=answer), mock.patch.object(guide.webbrowser, "open") as go, mock.patch.object(online, "read", read), mock.patch.object(guide.show, "__defaults__", (read,)):
                    self.app.show_guide()
                    end = time.time() + 5
                    while not go.called and time.time() < end:
                        self.app.update()
                        time.sleep(.01)
                    go.assert_called_once_with(target)
                    self.assertEqual(asked, ["https://spock55000.github.io/STNH-Analysewerkzeug/stand.json"])

    def test_the_language_of_the_tool_counts(self):
        with mock.patch.object(guide.lang, "current", "tlh"):
            self.assertEqual(guide.language(), "en")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(guide, "FOLDER", Path(d)):
            for n in ("fr/anfaenger.md", "en/anfaenger.md", "en/experte.md"):
                (Path(d) / n).parent.mkdir(exist_ok=True)
                (Path(d) / n).write_text("x", encoding="utf-8")
            self.assertEqual([guide.file(*x) for x in (("fr", "anfaenger"), ("fr", "experte"), ("fr", "fortgeschritten"), ("de", "experte"))], ["fr/anfaenger.md", "en/experte.md", "fortgeschritten.md", "experte.md"])


if __name__ == "__main__":
    unittest.main()
