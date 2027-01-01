"""
Lesen von der Seite des Berichte-Repos (https://spock55000.github.io/stnh-reports/). Schreiben kann das hier nichts, das geht nur über signin.py.

  Nur auf Knopfdruck, nur lesend, nur von dieser festen Adresse und aus den Dateien versions.json und settings.json desselben Repos. Ohne Anmeldung und ohne Angaben über den Rechner oder den Tester.
  Was dort steht, haben andere geschrieben: Es bleibt reiner Text, wird in der Länge begrenzt und ist nie eine Anweisung.

  fetch   alle Berichte (index.json)
  issue_code  gibt es diesen einen Bericht noch? Nur, wenn er in der Liste fehlt
  versions  Versionen der öffentlichen Fassung und der Beta (versions.json)
  discord_wanted  der gemeinsame Schalter für Discord (settings.json)
  plans   daraus die offenen Testpläne der Entwickler
  Plans   Fenster: auswählen, ansehen, in den Testplan einlesen
"""
from __future__ import annotations

import json
import re
import threading
import tkinter as tk
import urllib.error
import urllib.request
from tkinter import ttk

import places
from lang import tr

HOST = "https://spock55000.github.io"
INDEX = HOST + "/stnh-reports/index.json"
RAW = "https://raw.githubusercontent.com"
VERSIONS = RAW + "/Spock55000/stnh-reports/main/versions.json"      # welche Mod-Version zu welcher Fassung gehört, nur im Repo, nicht auf der Seite
NEW_PLAN = "https://spock55000.github.io/stnh-reports/plan.html"      # Seite, auf der Entwickler Punkte sammeln
LABELS = RAW + "/Spock55000/stnh-reports/main/labels.json"      # Namen und Bedeutung der Labels, siehe severities
SETTINGS = RAW + "/Spock55000/stnh-reports/main/settings.json"      # was für alle zugleich gilt, siehe discord_wanted
ISSUES = "https://api.github.com/repos/Spock55000/stnh-reports/issues"
BIGGEST = 20 << 20                               # so groß darf die Liste höchstens sein
LONG = 6000                                      # Zeichen je Feld
HASH = re.compile(r"[0-9a-f]{6,12}")
FIELDS = ("no", "title", "empire", "steps", "expect", "wrong")


class NotThere(Exception):
    """Mit einer Meldung, die man dem Tester zeigen kann."""


class _Stay(urllib.request.HTTPRedirectHandler):
    """Weiterleitungen nur auf derselben Seite."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith(HOST + "/"):
            raise NotThere("Die Seite leitet an eine fremde Adresse weiter. Das Werkzeug folgt ihr nicht.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _StayRaw(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith(RAW + "/"):
            raise NotThere("Die Seite leitet an eine fremde Adresse weiter. Das Werkzeug folgt ihr nicht.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _StayApi(urllib.request.HTTPRedirectHandler):
    """Ein verschobener Bericht führt woandershin. Dorthin geht es nicht, dann bleibt es beim Verdacht."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise NotThere("Die Seite leitet an eine fremde Adresse weiter. Das Werkzeug folgt ihr nicht.")


def read(url: str, most: int, handler=_Stay, heads: dict | None = None) -> bytes:
    """heads: bekommt die Kopfzeilen der Antwort, zum Beispiel von wann die Seite ist."""
    req = urllib.request.Request(url, headers={"User-Agent": "ARGUS"})
    try:
        with urllib.request.build_opener(handler).open(req, timeout=20) as r:
            data = r.read(most + 1)
            if heads is not None:
                heads.update(r.headers.items())
    except urllib.error.HTTPError as exc:
        raise NotThere(f"Die Seite antwortet mit einem Fehler ({exc.code}). Bitte später noch einmal versuchen.") from exc
    except (OSError, ValueError) as exc:         # auch URLError und Zeitüberschreitung
        raise NotThere("Die Seite ist nicht zu erreichen. Gibt es gerade eine Verbindung ins Internet?") from exc
    if len(data) > most:
        raise NotThere("Die Datei ist größer als erwartet und wurde nicht geladen.")
    return data


def fetch(heads: dict | None = None) -> list[dict]:
    try:
        rows = json.loads(read(INDEX, BIGGEST, heads=heads).decode("utf-8-sig"))
    except ValueError as exc:
        raise NotThere("Die Seite hat etwas geschickt, das sich nicht lesen lässt.") from exc
    if not isinstance(rows, list):
        raise NotThere("Die Seite hat etwas geschickt, das sich nicht lesen lässt.")
    return [r for r in rows if isinstance(r, dict) and isinstance(r.get("number"), int) and not isinstance(r.get("number"), bool)]


def issue_code(no: int) -> int:
    """Was GitHub zu diesem Bericht sagt, ohne Anmeldung: 200 = es gibt ihn, 410 = gelöscht. Vom Inhalt wird nichts benutzt."""
    req = urllib.request.Request(f"{ISSUES}/{int(no)}", headers={"User-Agent": "ARGUS", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.build_opener(_StayApi).open(req, timeout=15) as r:
            return int(r.status)
    except urllib.error.HTTPError as exc:
        return int(exc.code)
    except (OSError, ValueError) as exc:
        raise NotThere("Die Seite ist nicht zu erreichen. Gibt es gerade eine Verbindung ins Internet?") from exc


def versions() -> tuple[list[str], list[str]]:
    """Versionen der öffentlichen Fassung und der Beta, die das Berichte-Repo kennt."""
    try:
        rows = json.loads(read(VERSIONS, 1 << 20, _StayRaw).decode("utf-8-sig"))
    except ValueError as exc:
        raise NotThere("Die Seite hat etwas geschickt, das sich nicht lesen lässt.") from exc
    take = lambda got: [v for v in got if isinstance(v, str) and HASH.fullmatch(v)][:500] if isinstance(got, list) else []
    return (take(rows.get("release")), take(rows.get("beta"))) if isinstance(rows, dict) else ([], [])


def severities() -> dict[str, tuple[str, str]]:
    """Schwere der Berichte, wie das Berichte-Repo sie kennt: Wert -> (Name, Bedeutung), die schlimmste zuerst. Leer, wenn es nicht zu lesen ist."""
    try:
        rows = json.loads(read(LABELS, 1 << 20, _StayRaw).decode("utf-8-sig"))
    except (NotThere, ValueError):
        return {}
    out = {}
    for x in rows if isinstance(rows, list) else []:
        name = x.get("name") if isinstance(x, dict) else None
        if isinstance(name, str) and (m := re.fullmatch(r"severity: ([a-z][a-z \-]{0,18})", name)):
            out[m[1]] = " ".join(text(x.get("show"), 20).split()) or m[1].capitalize(), " ".join(text(x.get("description"), 200).split())
    return dict(list(out.items())[:8])


def discord_wanted() -> bool | None:
    """Der gemeinsame Schalter der Entwickler: Wird Discord noch benutzt? None = steht dort nicht oder ist nicht zu lesen, dann bleibt alles, wie es ist."""
    try:
        got = json.loads(read(SETTINGS, 1 << 16, _StayRaw).decode("utf-8-sig"))
    except (NotThere, ValueError):
        return None
    got = got.get("discord") if isinstance(got, dict) else None
    return got if isinstance(got, bool) else None


def text(v, most: int = LONG) -> str:
    """Fremder Text: ohne Steuerzeichen, begrenzt."""
    if not isinstance(v, str):
        return ""
    v = "".join(c for c in v.replace("\r\n", "\n") if c in "\n\t" or c.isprintable()).strip()
    return v if len(v) <= most else v[:most].rstrip() + " …"


# --------------------------------------------------------------------------
# Testpläne
# --------------------------------------------------------------------------

def plans(rows: list[dict]) -> list[dict]:
    """Offene Testpläne, die neuesten zuerst."""
    out = [r for r in rows if r.get("kind") == "test plan" and not r.get("closed") and points(r)]
    return sorted(out, key=lambda r: -r["number"])


def title(r: dict) -> str:
    return " ".join(text(r.get("title"), 160).split()) or "–"


def points(r: dict) -> list[dict]:
    """Punkte, wie testplan.Plan sie braucht. Ergebnisse anderer Tester bleiben draußen."""
    out = []
    for p in r.get("points") if isinstance(r.get("points"), list) else []:
        if isinstance(p, dict) and (name := " ".join(text(p.get("title"), 200).split())):
            out.append({k: text(p.get(k)) for k in FIELDS} | {"title": name, "no": text(p.get("no"), 12), "empire": " ".join(text(p.get("empire"), 60).split()),
                                                             "head": f"Plan {r['number']}: {title(r)}", "note": "", "state": "offen", "plan": str(r["number"])})
    return out


def shown(r: dict) -> str:
    """Vorschau."""
    out = [f"{title(r)}  (#{r['number']})", ""] + ([text(r.get("summary")), ""] if text(r.get("summary")) else [])
    for p in points(r):
        out.append(f"{p['no']}  {p['title']}".strip() + (f"  ({p['empire']})" if p["empire"] else ""))
        for k, head in (("steps", ""), ("expect", "Richtig wäre:"), ("wrong", "Fehler wäre:")):
            if p[k]:
                out += ["    " + x for x in ((tr(head) + " " if head else "") + p[k]).split("\n")]
        out.append("")
    return "\n".join(out).rstrip()


class Plans(tk.Toplevel):
    def __init__(self, win, get=fetch):
        """win: testplan.Window"""
        super().__init__(win)
        self.win, self.app, self.rows = win, win.app, []
        app, s = win.app, win.app.scale
        self.title("Pläne der Entwickler")
        self.transient(win)
        self.attributes("-topmost", win.var_top.get())
        places.remember(app, self, "plans", (int(760 * s), int(560 * s)))
        self.minsize(int(520 * s), int(380 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.lbl = app._wrapped(ttk.Label(f, text="Lade die Testpläne …"))
        self.lbl.pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="In den Testplan einlesen", style="Accent.TButton", command=self.take, state="disabled")
        self.btn.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right", padx=8)
        self.txt = app._textbox(f, height=10, mono=False)
        self.txt.master.pack(side="bottom", fill="both", expand=True, pady=(8, 0))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.tree = app._tree(f, (("no", "Nr.", 60, False), ("title", "Titel", 330, True), ("edition", "Fassung", 100, False), ("version", "Mod-Version", 110, False), ("n", "Punkte", 70, False)))
        self.tree.configure(height=4)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()

        def work():
            try:
                rows, why = plans(get()), ""
            except NotThere as exc:
                rows, why = [], str(exc)
            app.q.put(("callback", lambda: self.winfo_exists() and self.fill(rows, why)))
        threading.Thread(target=work, daemon=True).start()

    def fill(self, rows: list[dict], why: str = ""):
        self.rows = rows
        self.lbl.configure(text=why or ("Diese Pläne haben Entwickler ausgestellt. Stand und Notizen in deinem Testplan bleiben, deine eigenen Punkte ändern sich nicht." if rows else
                                        "Zurzeit gibt es keine offenen Testpläne der Entwickler."))
        for i, r in enumerate(rows):
            edition = {"beta": "Beta", "release": "Öffentliche Fassung"}.get(r.get("edition"), "")
            self.tree.insert("", "end", iid=str(i), values=(r["number"], title(r), tr(edition) if edition else "", text(r.get("mod_version"), 30), len(points(r))))
        if rows:
            self.tree.selection_set("0")
        self.look()

    def chosen(self) -> list[dict]:
        return [self.rows[int(i)] for i in self.tree.selection()]

    def look(self):
        sel = self.chosen()
        self.btn.configure(state="normal" if sel else "disabled")
        self.app._set_text(self.txt, "\n\n\n".join(shown(r) for r in sel))

    def take(self):
        sel = self.chosen()
        if sel:
            self.win.take([p for r in sel for p in points(r)], {f"Plan {r['number']}: {title(r)}": text(r.get("summary")) for r in sel if text(r.get("summary"))})
            self.destroy()
