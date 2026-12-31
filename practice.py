"""
Abgleichen üben: dasselbe Fenster wie sonst, aber mit erfundenen Berichten und Fällen in einem eigenen Ordner, der beim Schließen verschwindet.

  Room    steht an der Stelle des Werkzeugs. Durchgereicht wird nur, was zum Zeichnen nötig ist. Alles andere gibt es hier nicht, darum kann nichts die echten Fälle ändern
  Window  das Fenster mit dem Hinweis oben. Was ins Netz oder an echte Fälle ginge, sagt stattdessen, was sonst geschähe
"""
from __future__ import annotations

import json
import shutil
import tempfile
import time
from pathlib import Path
from tkinter import ttk

import cases as cs
import pullcase
import reposync

SHOW = {"scale", "natural", "pal", "look", "q", "texts", "texts_extra", "mode", "expert", "version", "_wrapped", "_tree", "_textbox", "_set_text", "apply_theme", "after", "after_idle"}
FIRST = 990001                                   # solche Nummern gibt es im Repo nicht
ONLY = "Das ist eine Übung. Sonst ginge hier das nächste Fenster auf."


class _Nothing:
    """Nimmt alles an und tut nichts."""

    def __call__(self, *a, **k):
        return None

    def __getattr__(self, name):
        return self


class Room:
    COMPARE = "↔ Mit anderer Fassung vergleichen"

    def __init__(self, app):
        self._app = app
        self.app_dir = Path(tempfile.mkdtemp(prefix="argus_uebung_"))
        self.CASES, self.SUGGESTIONS = self.app_dir / "faelle", self.app_dir / "vorschlaege"
        self.cfg = {k: v for k, v in app.cfg.items() if k in ("tags", "language")} | {"mods": []}
        self.repo = reposync.Store(self.app_dir / "repo.json")
        self.cases_page = self.report_page = self.activity = _Nothing()
        self.locked, self.same_title, self.known_cases = False, {}, []
        rows = build(self.CASES, self.repo)
        self.known = cs.CaseIndex(self.CASES)
        self.rows = rows
        self.refresh_cases()

    def __getattr__(self, name):
        if name in SHOW:
            return getattr(self._app, name)
        return _Nothing()

    def refresh_cases(self):
        self.known_cases = self.known.all()

    def case_id(self, create: bool = True) -> str:
        return ""

    def set_option(self, key, value):
        self.cfg[key] = value

    def close(self):
        shutil.rmtree(self.app_dir, ignore_errors=True)


def build(folder: Path, repo: reposync.Store) -> list[dict]:
    """Je Lage im Fenster wenigstens ein Beispiel."""
    folder.mkdir(parents=True)
    today, before = time.strftime("%Y-%m-%d"), time.strftime("%Y-%m-%d", time.localtime(time.time() - 5 * 86400))
    rows = []

    def report(title: str, status: str, **more) -> dict:
        r = {"number": FIRST + len(rows), "kind": "bug", "title": title, "status": status, "reporter": "Example", "edition": "beta", "mod_version": "aaaa1111", "created": before, "tags": ["Bug"],
             "history": [{"date": before, "status": "open"}, {"date": today, "status": status}]} | more
        rows.append(r)
        return r

    def case(n: int, title: str, status: str, r: dict | None = None, was: tuple[str, str] | None = None):
        key = f"2026-01-01_12000{n}"
        (folder / f"{key}.json").write_text(json.dumps({"title": title, "desc": "Example", "status": status, "sent": True, "report": pullcase.address(r) if r else "", "bugreport": {"vars": {"title": title}, "txt": {}}}), encoding="utf-8")
        if was:
            repo.base[key] = {"mine": was[0], "theirs": was[1]}
    case(1, "Example: ship has no name", "gemeldet", report("Example: ship has no name", "fixed"), ("gemeldet", "gemeldet"))
    case(2, "Example: wrong picture in an event", "gemeldet", report("Example: wrong picture in an event", "confirmed"), ("gemeldet", "gemeldet"))
    case(3, "Example: building costs nothing", "bitte nachtesten", report("Example: building costs nothing", "to be fixed"), ("gemeldet", "gemeldet"))
    case(4, "Example: text is cut off", "bestätigt", report("Example: text is cut off", "open"), ("gemeldet", "gemeldet"))
    case(5, "Example: only on this PC", "gemeldet")
    report("Example: new report from somebody else", "open")
    report("Example: another new report", "confirmed", notes=[])
    rows[1]["notes"] = [{"by": "Example Dev", "team": True, "date": today, "text": "Can you tell me which empire you played?"}]
    repo.me = "Tester"
    return rows


class _NoAccount:
    login = ""

    def __getattr__(self, name):
        return _Nothing()


class Window(reposync.Window):
    def __init__(self, app):
        self.room = Room(app)
        super().__init__(self.room, lambda: (self.room.rows, ""), _NoAccount(), lambda no: True, parent=app)
        self.title("Abgleichen üben")
        self.btn_still_all.pack_forget()
        note = app._wrapped(ttk.Label(self, text="Übung mit erfundenen Berichten. Klicke dich ruhig durch: Nichts davon wird gespeichert, nichts geht ins Repo, deine Fälle bleiben unberührt.", style="Head.TLabel", foreground=app.pal["warn"], padding=(14, 10, 14, 0)))
        note.pack(side="top", fill="x", before=self.pack_slaves()[0])
        self.bind("<Destroy>", lambda e: e.widget is self and self.room.close(), add="+")

    def loaded(self, got, why: str):
        super().loaded(got, why)
        self.lbl.configure(text="So sieht das Fenster aus, wenn es etwas zu tun gibt.")

    def _only(self, *a, **k):
        self.told.configure(text=ONLY)

    still = push = post = open_case = tell = tell_all = files = _only

    def hear(self):
        self.heard([a.id for a in self.picked()])
        self.told.configure(text="Das ist eine Übung. Sonst stünde die Nachricht jetzt im Verlauf deines Falls.")
