"""Eine Farbregel für alles (G331): Rot nur für Kaputtes und für das, was sich nicht mehr rückgängig machen lässt. Die Regel steht in look.py. Start: python -m unittest discover tests"""
import ast
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

import look  # noqa: E402
from appcase import AppCase  # noqa: E402

GONE = re.compile(r"[Ll]ösch|Verwerfen|Papierkorb|🗑|✕")                   # danach ist etwas weg
# Wo sonst noch Rot steht, wie oft und warum. Neu dazu kommt nur, was wirklich kaputt oder verloren ist
RED = {
    ("gui.py", "Stop.TButton"): (1, "„⏹ Abbrechen“ wirft die laufende Antwort weg"),
    ("gui.py", "bad"): (2, "Fehler im Testplan, Zeilen aus dem error.log"),
    ("gui.py", "SmallBad.TButton"): (1, "Fehler im Werkzeug selbst"),
    ("benchpage.py", "bad"): (1, "falsche Antwort"),
    ("checkup.py", "bad"): (1, "Prüfung nicht bestanden"),
    ("logwin.py", "bad"): (3, "Fehler im Werkzeug selbst"),
    ("pages.py", "bad"): (1, "die Datei in der Testmod ist veraltet und ersetzt die neue"),
    ("pages.py", "SmallStop.TButton"): (1, "„Verwerfen …“"),
    ("settings.py", "bad"): (1, "der Schlüssel wurde abgelehnt"),
    ("scriptedit.py", "bad"): (2, "nicht gespeichert"),
    ("testplan.py", "bad"): (1, "nicht gespeichert"),
}


def reds() -> dict[tuple[str, str], list[str]]:
    """(Datei, Farbe oder Stil) -> die Zeilen dazu. Knöpfe, deren Name schon sagt, dass etwas weg ist, fehlen."""
    out: dict[tuple[str, str], list[str]] = {}
    for f in sorted(ROOT.glob("*.py")):
        if f.name == "look.py":                              # dort entsteht die Farbe
            continue
        src = f.read_text(encoding="utf-8")
        tree, lines, up = ast.parse(src), src.splitlines(), {}
        for n in ast.walk(tree):
            for c in ast.iter_child_nodes(n):
                up[c] = n
        for n in ast.walk(tree):
            if not isinstance(n, ast.Constant) or n.value not in ("bad", "SmallBad.TButton", *look.STOPS):
                continue
            at, call = n, None
            while at in up and call is None:
                at = up[at]
                call = at if isinstance(at, (ast.Call, ast.Tuple)) and any(isinstance(x, ast.Constant) and isinstance(x.value, str) and x is not n for x in ast.walk(at)) else None
            if n.value in look.STOPS and call is not None and GONE.search(ast.get_source_segment(src, call) or ""):
                continue
            if n.value == "bad":
                line = lines[n.lineno - 1]
                if not re.search(r"pal\[|p\[|\btell\(|colour in", line):
                    continue                                 # nur der Name einer Marke im Text
            if (said := f"{n.lineno}: {lines[n.lineno - 1].strip()[:140]}") not in (got := out.setdefault((f.name, n.value), [])):
                got.append(said)
    return out


class Red(unittest.TestCase):
    def test_only_for_what_is_broken_or_lost(self):
        got = reds()
        self.assertEqual({k: v for k, v in got.items() if len(v) > RED.get(k, (0,))[0]}, {}, "Rot heißt kaputt oder nicht mehr rückgängig zu machen, siehe look.py. Sonst: orange = zu tun, grau = Auskunft")
        self.assertEqual({k: n for k, (n, _) in RED.items() if len(got.get(k, ())) < n}, {}, "steht in RED, ist aber nicht mehr da")

    def test_cancel_is_never_red(self):
        for f in ROOT.glob("*.py"):
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if re.search(r'text="(Abbrechen|Schließen|Anhalten)"', line):
                    self.assertFalse(any(s in line for s in look.STOPS), f"{f.name}:{n}")


class InTheTool(AppCase):
    def test_headings_do_not_look_like_links(self):
        app = self.app
        for name in look.THEMES:
            app.set_theme(name)
            for style in ("Head.TLabel", "Step.TLabel"):
                self.assertEqual(str(app.style.lookup(style, "foreground")), app.pal["fg"], (name, style))

    def test_the_rule_is_in_the_guide(self):
        for f in (ROOT / "anleitung").rglob("fortgeschritten.md"):
            part = f.read_text(encoding="utf-8").split("\n## 16.")[0].split("\n### ")[-1]
            self.assertEqual(len(re.findall(r"(?m)^- ", part)), 5, f)


if __name__ == "__main__":
    unittest.main()
