"""
Sechs Bereiche statt neun Reiter. Die Seiten selbst liegen weiter im einen Notebook (app.main), app.main.select(…) geht also überall wie bisher. Hier steht nur, was zusammengehört.

  AREAS   Bereich -> was darin liegt: Seiten und Fenster. Ein Fenster (Testplan, Partien, MIDAS) steht als Eintrag neben den Seiten, ein Klick öffnet es
  Areas   die Bereiche als Buch für tabstrip.Strip: Welcher ist offen, wie heißt er, in welcher Reihenfolge?
  Inside  dasselbe für die Einträge des offenen Bereichs

Alle Stufen haben dieselben Orte. Was es nur in „Experte“ gibt, fehlt in den anderen, und an seiner Stelle steht MORE mit dem Weg dorthin.
"""
from __future__ import annotations

from dataclasses import dataclass

import role
from lang import tr

ORDER = "area_order"                             # Einstellung: eigene Reihenfolge der Bereiche


@dataclass(frozen=True)
class Item:
    key: str
    name: str = ""                               # leer: Es ist eine Seite, ihr Name steht im Notebook
    hint: str = ""
    expert: bool = False                         # gibt es nur in „Experte“
    window: bool = False
    dev: bool = False                            # gibt es nur in der Rolle „Entwickler“


@dataclass(frozen=True)
class Area:
    key: str
    name: str
    hint: str
    items: tuple[Item, ...]


MORE = "more"
AREAS = (
    Area("start", "🏠 Start", "Was möchtest du tun? Und was wartet auf dich?", (Item("start"),)),
    Area("case", "🐞 Fall", "Ein Fehler von der Beschreibung bis zum fertigen Bericht.", (Item("bug"), Item("rep"))),
    Area("cases", "📋 Meldungen", "Alle deine Fälle mit Status, und der Abgleich mit dem Berichte-Repo.", (Item("tasks", "✅ Aufgaben", "Offene Berichte der Reihe nach: Stelle im Code, Nachstellen, Spielstand, und mit einem Klick übernehmen.", dev=True), Item("cases"))),
    Area("check", "🔬 Mod prüfen", "Sucht Fehler in der ganzen Mod: im Log, in den Texten, in den Events.",
         (Item("log"), Item("loc", expert=True), Item("audit", expert=True), Item("midas", "🔬 MIDAS", "Die Großprüfung: Python und Claude gehen die ganze Mod nach festen Regeln durch.", expert=True, window=True))),
    Area("test", "🧪 Testen", "Was du im Spiel prüfen willst, und womit.",
         (Item("plan", "✅ Testplan", "Deine Liste mit Punkten, die du im Spiel prüfen willst.", window=True), Item("plays", "🎮 Partien", "Deine gesicherten Partien: was wann gespielt wurde, und ab wann das Spiel langsamer wurde.", window=True),
          Item("test", expert=True), Item("text", expert=True))),
    Area("versions", "🔄 Versionen", "Was hat sich zwischen zwei Fassungen der Mod oder von Stellaris geändert?", (Item("news"), Item("vanilla", "🌌 Stellaris", "Vergleicht zwei Fassungen des Grundspiels.", expert=True, window=True))),
)
TASKS = "✅ Aufgaben"                             # so heißt „Meldungen“ bei Entwicklern
EASY = ("start", "case", "cases")                # Anfänger: dieselben Orte, nur weniger davon
DEV_ORDER = ("start", "cases", "check", "versions", "test", "case")


def of(page: str) -> Area | None:
    """Zu welchem Bereich gehört diese Seite?"""
    return next((a for a in AREAS if any(i.key == page for i in a.items)), None)


def order(cfg: dict) -> list[Area]:
    """Eigene Reihenfolge, sonst die zur Rolle. Was darin fehlt, steht an seinem gewöhnlichen Platz dahinter."""
    own = cfg.get(ORDER)
    want = [str(k) for k in own] if isinstance(own, list) and own else list(DEV_ORDER) if role.of(cfg) == role.DEV else []
    return sorted(AREAS, key=lambda a: want.index(a.key) if a.key in want else len(want) + AREAS.index(a))


class Areas:
    """Gibt sich wie ein Notebook, soweit tabstrip.Strip eins braucht."""

    def __init__(self, app, pages: dict[str, str]):
        """pages: Schlüssel -> Seite im Notebook"""
        self.app, self.pages, self.keys, self.last = app, pages, {p: k for k, p in pages.items()}, {}

    def now(self) -> Area:
        """Der offene Bereich."""
        if self.app.mode == "anfaenger":
            return next(a for a in AREAS if a.key == self.app.easy_at())
        key = self.keys.get(str(self.app.main.select()), "")
        area = of(key) or AREAS[1]
        self.last[area.key] = key                            # beim Zurückkommen ist wieder dieselbe Seite offen
        return area

    def open(self, i: Item) -> bool:
        return (not i.expert or self.app.expert) and (not i.dev or role.of(self.app.cfg) == role.DEV)

    def inside(self, a: Area) -> list[Item]:
        return [i for i in a.items if self.open(i)]

    def lacks(self, a: Area) -> list[Item]:
        """Was es in „Experte“ zusätzlich gäbe. Von der Ansicht einer anderen Rolle ist hier keine Rede."""
        return [i for i in a.items if not self.open(i) and not i.dev]

    # ---------- wie ein Notebook ----------
    def tabs(self) -> list[str]:
        return [a.key for a in order(self.app.cfg)]

    def tab(self, key: str, what: str) -> str:
        a = next(x for x in AREAS if x.key == key)
        return ("normal" if self.inside(a) and (self.app.mode != "anfaenger" or key in EASY) else "hidden") if what == "state" else tr(self.german(key))

    def german(self, key: str) -> str:
        a = next(x for x in AREAS if x.key == key)
        return TASKS if key == "cases" and role.of(self.app.cfg) == role.DEV else a.name

    def hint(self, key: str) -> str:
        return next(x.hint for x in AREAS if x.key == key)

    def select(self, key: str = "") -> str:
        if not key:
            return self.now().key
        if self.app.mode == "anfaenger":
            self.app.show_easy(key)
            return key
        a = next(x for x in AREAS if x.key == key)
        there = [i.key for i in self.inside(a) if not i.window]
        want = self.last.get(key) if self.last.get(key) in there else there[0] if there else ""
        if want:
            self.app.main.select(self.pages[want])
        elif self.inside(a):                                 # hier gibt es nur Fenster
            self.app.open_item(self.inside(a)[0].key)
        return key

    def move(self, key: str, before: str) -> None:
        """Mit der Maus umsortiert. before leer = ans Ende"""
        now = [k for k in self.tabs() if k != key]
        now.insert(now.index(before) if before in now else len(now), key)
        self.app.cfg[ORDER] = now
        self.app.save_cfg()

    def bind(self, *a, **k):
        return self.app.main.bind(*a, **k)


class Inside:
    """Die Einträge des offenen Bereichs. Nur einer: Dann braucht es die Zeile nicht."""

    def __init__(self, areas: Areas):
        self.areas, self.app = areas, areas.app
        self.items = {i.key: i for a in AREAS for i in a.items}

    def needed(self) -> bool:
        a = self.areas.now()
        return len(self.areas.inside(a)) + len(self.areas.lacks(a)) > 1 and a.key != "case"           # im Fall führt die Leiste links, siehe caseview.py

    def tabs(self) -> list[str]:
        return [*self.items, MORE]

    def tab(self, key: str, what: str) -> str:
        if what == "state":
            a = self.areas.now()
            on = bool(self.areas.lacks(a)) if key == MORE else self.items[key] in self.areas.inside(a)
            return "normal" if on else "hidden"
        if key == MORE:
            return "＋ " + tr("Mehr in „Experte“")
        i = self.items[key]
        return tr(i.name) if i.window else str(self.app.main.tab(self.areas.pages[key], "text"))

    def german(self, key: str) -> str:
        return "＋ Mehr in „Experte“" if key == MORE else self.items[key].name or self.app.strip_german(self.areas.pages[key])

    def hint(self, key: str) -> str:
        if key == MORE:
            return tr("In dieser Stufe fehlt hier:") + " " + ", ".join(self.tab(i.key, "text").strip().partition(" ")[2] for i in self.areas.lacks(self.areas.now())) + ". " + tr("Ein Klick wechselt zu „Experte“.")
        return self.items[key].hint

    def select(self, key: str = "") -> str:
        if not key:
            return self.areas.keys.get(str(self.app.main.select()), "")
        if key == MORE:
            self.app.more_of_this()
        elif self.items[key].window:
            self.app.open_item(key)
        else:
            self.app.main.select(self.areas.pages[key])
        return key

    def bind(self, *a, **k):
        return self.app.main.bind(*a, **k)
