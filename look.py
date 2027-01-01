"""
Aussehen des Werkzeugs an einer Stelle: Farben, Formen, Schilder und Kopfzeile. Neue Fenster übernehmen alles von selbst.

  THEMES, FORMS   Farbe und Form, frei zu kombinieren. „Klassisch“ sieht aus wie bis 1.99
  Look            stellt die Stile von ttk ein. Runde Ecken sind kleine Bilder, die das Werkzeug selbst malt: Tk dehnt die Mitte und lässt die Ecken stehen.
                  „Eckig“ sind dieselben Bilder mit Radius 0. Beim Umschalten bekommen sie einen neuen Inhalt, es entstehen keine weiteren
  Pills           der Status als farbiges Schild mit Wort in einer Tabelle
  Header          Kopfzeile in Nachtblau mit Sternen

Zum Ändern: RADIUS, PAD, CALL und die Farben in THEMES und PILLS.
"""
from __future__ import annotations

import base64
import struct
import tkinter as tk
import weakref
import zlib
from tkinter import font as tkfont
from tkinter import ttk

import bars
import brand
import faces
import flow
import touch
import glance
import tips

# --------------------------------------------------------------------------
# Farben und Formen
# --------------------------------------------------------------------------

# „Schwarz“ ist das frühere Dunkel. DARK: Titelleiste und Zeilenfarben in der dunklen Fassung. Die Sternen-Designs haben die Farben des Berichte-Repos
THEME_NAMES = {"light": "Hell", "lightgray": "Hellgrau", "gray": "Grau", "black": "Schwarz", "blue": "Dunkelblau", "starday": "Sternentag", "starnight": "Sternennacht", "contrast": "Hoher Kontrast"}
DARK = ("gray", "black", "blue", "starnight", "contrast")
THEMES = {
    "light": dict(bg="#f3f3f3", fg="#1b1b1b", field="#ffffff", border="#c8c8c8", sel="#cce4ff",
                  selfg="#000000", head="#e6e6e6", muted="#555555", accent="#1f4e79", hit="#ffe08a",
                  ok="#1e7e34", bad="#a71d2a", warn="#b35900", button="#e4e4e4", active="#d6d6d6"),
    "lightgray": dict(bg="#d2d5d8", fg="#141414", field="#e3e5e8", border="#a5aab0", sel="#a6caf0",
                      selfg="#000000", head="#c4c8cc", muted="#41454a", accent="#123f66", hit="#ffd766",
                      ok="#125220", bad="#8a1220", warn="#713700", button="#c2c6ca", active="#b1b6bb"),
    "gray": dict(bg="#3a3c40", fg="#f1f1f1", field="#46494e", border="#5f636a", sel="#4a6d99",
                 selfg="#ffffff", head="#4c4f55", muted="#c3c6cb", accent="#a3cfff", hit="#776400",
                 ok="#7ee08d", bad="#ffaba6", warn="#f4c377", button="#50545a", active="#5f646c"),
    "black": dict(bg="#1e1f22", fg="#e3e3e3", field="#2b2d31", border="#3b3d44", sel="#3d5a80",
                  selfg="#ffffff", head="#2f3136", muted="#a0a0a0", accent="#79b8ff", hit="#6b5a00",
                  ok="#3fb950", bad="#f85149", warn="#e3a33a", button="#33353b", active="#40434a"),
    "blue": dict(bg="#0b1424", fg="#dfe7f3", field="#121e33", border="#26385a", sel="#27528a",
                 selfg="#ffffff", head="#172642", muted="#93a4bf", accent="#7db7ff", hit="#5c5200",
                 ok="#45c463", bad="#ff7b74", warn="#e8ad4c", button="#1a2b4a", active="#25395f"),
    "starday": dict(bg="#eef1f6", fg="#1a1f29", field="#ffffff", border="#cdd5e1", sel="#cfe2ff",
                    selfg="#000000", head="#dfe5ee", muted="#4f5a6a", accent="#0b4f96", hit="#ffe08a",
                    ok="#176f30", bad="#a71d2a", warn="#8a4300", button="#ffffff", active="#e2e8f2"),
    "starnight": dict(bg="#0b0f18", fg="#e6eaf2", field="#141a26", border="#2c3750", sel="#1f3f75",
                      selfg="#ffffff", head="#1b2333", muted="#9ba7b8", accent="#86bdff", hit="#5c5200",
                      ok="#45c463", bad="#ff7b74", warn="#f0b45a", button="#1b2333", active="#2a3650"),
    "contrast": dict(bg="#000000", fg="#ffffff", field="#0a0a0a", border="#8a8a8a", sel="#ffd60a",
                     selfg="#000000", head="#2b2b2b", muted="#d6d6d6", accent="#ffd60a", hit="#5c5200",
                     ok="#4cff7a", bad="#ff8a80", warn="#ffd60a", button="#2b2b2b", active="#444444"),
}
# Bei Farbschwäche: gut und schlecht in Blau und Orange statt in Grün und Rot (Reihenfolge ok, bad, warn). tests/test_colours.py rechnet nach, ob man sie unterscheidet
SAFE = {"light": ("#0a55b0", "#a83c00", "#6a5800"), "lightgray": ("#083f86", "#7c2c00", "#4c4000"), "gray": ("#9fd0ff", "#ffb27a", "#ffe98a"), "black": ("#6db3ff", "#ff944d", "#ffe16b"),
        "blue": ("#74b6ff", "#ff9a57", "#ffe16b"), "starday": ("#0a55b0", "#a23a00", "#665400"), "starnight": ("#74b6ff", "#ff9a57", "#ffe16b"), "contrast": ("#8cc8ff", "#ff9d5c", "#fff3a0")}
# Eine Regel für alles, tests/test_colour_rule.py prüft sie:
#   bad     rot: kaputt, oder nicht mehr rückgängig zu machen. Weinrote Knöpfe (STOPS) beenden, verwerfen oder löschen, das hat Spock in Runde 33 so entschieden
#   warn    orange: Du musst etwas tun, ebenso CALL, der Hauptknopf
#   ok      grün: fertig
#   accent  blau: anklickbar oder ausgewählt. Überschriften sind darum nicht blau
#   muted   grau: nur zur Information
# Farbe steht nie allein, immer mit Wort oder Zeichen. Die Schilder der Status bleiben wie im Berichte-Repo
# Beim Vergleichen: Fläche für „nur in A“ (blau) und „nur in B“ (türkis). Nicht rot und grün, denn kaputt ist daran nichts. Verschieden hell, und auch bei Rot-, Grün- und Blauschwäche
# auseinanderzuhalten, tests/test_colours.py rechnet es nach. Davor steht immer − oder +
SIDES = {"light": ("#b4cbff", "#29a79b"), "lightgray": ("#a2bbf0", "#24a397"), "gray": ("#0b379b", "#29787a"), "black": ("#0e3183", "#116c65"), "blue": ("#033097", "#06706d"),
         "starday": ("#b4cbff", "#29a79b"), "starnight": ("#052d8a", "#087672"), "contrast": ("#022984", "#028074")}
STOPS = ("Stop.TButton", "SmallStop.TButton", "TouchStop.TButton", "SkyStop.TButton")      # Sky: im Kopf, dort liegt Nachtblau hinter den Ecken
CLASSIC, SQUARE, ROUND = "classic", "square", "round"
FORMS = {CLASSIC: "Klassisch", SQUARE: "Eckig", ROUND: "Rund"}
FIRST = ("starnight", ROUND)                      # Farbe und Form beim ersten Start und nach „Auf Standard zurücksetzen“
RADIUS = {SQUARE: 0, ROUND: 8}                   # bei Vergrößerung 1, alles hier wird mit app.scale malgenommen
PAD = 4                                          # Abstand zwischen Rahmen und Inhalt bei Textfeldern und Tabellen
CALL, CALL_LIT, CALL_INK = "#ffb24a", "#ffc879", "#1b1f24"      # Orange für den wichtigsten Knopf je Seite und den nächsten Schritt

STOP, STOP_LIT, STOP_INK = "#8c1c3a", "#a02446", "#ffffff"      # Weinrot für Abbrechen, Anhalten, Verwerfen und Löschen. „Schließen“ bleibt neutral
SAFE_STOP = "#4a1238", "#5f1c4a"                 # dasselbe bei Farbschwäche, wie beim Schild „abgelehnt“

NEW, SEEN, BUSY, DONE, NO, DRAFT = ("#b34700", "#ffffff"), ("#f2c200", "#1b1f24"), ("#7cc8f5", "#1b1f24"), ("#1a7f37", "#ffffff"), ("#8c1c3a", "#ffffff"), ("#5d6675", "#ffffff")
NEAR = ("#a6e3a1", "#1b1f24")                     # hellgrün: fast fertig. Unterscheidet sich auch bei Farbschwäche von allen anderen
HALF = ("#8822ff", "#ffffff")                     # violett: teilweise. Dieselbe Farbe wie im Berichte-Repo, für beide nachgerechnet
ASKS, TWIN = ("#1f3fa8", "#ffffff"), ("#8c959f", "#000000")      # Rückfrage und Duplikat, wie im Berichte-Repo
PILLS = {"Entwurf": DRAFT, "bereit": BUSY, "gemeldet": NEW, "angesehen": SEEN, "bestätigt": SEEN, "Rückfrage": ASKS, "angenommen": BUSY, "in Entwicklung behoben": BUSY, "bitte nachtesten": BUSY, "teilweise behoben": HALF, "Tester sagt: behoben": NEAR,
         "so gewollt": NO, "Bedienfehler": NO, "abgelehnt": NO, "Duplikat": TWIN, "behoben": DONE}
SAFE_PILLS = {ASKS: ("#000090", "#ffffff"), TWIN: ("#a8a8a8", "#000000"), DONE: ("#0b4f96", "#ffffff"), NO: ("#4a1238", "#ffffff")}
SKY = ("#0a1030", "#24407f")                     # Verlauf der Kopfzeile, in allen Farben gleich


def palette(theme: str) -> dict:
    return THEMES[theme] | (dict(zip(("ok", "bad", "warn"), SAFE[theme])) if glance.safe else {})


def sides(text: tk.Text, app, one: str, two: str) -> None:
    """Zeilen, die es nur auf einer Seite gibt. one, two: ihre Marken im Text."""
    for tag, back in zip((one, two), SIDES[app.cfg["theme"]]):
        text.tag_configure(tag, background=back, foreground=app.pal["fg"])
    text.tag_raise("sel")                                    # Markiertes bleibt zu sehen


def soft(word: str, pal: dict) -> str:
    """Die Farbe eines Status als leise Fläche für eine ganze Zeile, leer = ohne."""
    got = pill(word)
    return "#%02x%02x%02x" % mix(rgb(pal["field"]), rgb(got[0]), .22) if got else ""


def stop() -> tuple[str, str]:
    """(Fläche, Fläche unter der Maus) der weinroten Knöpfe"""
    return SAFE_STOP if glance.safe else (STOP, STOP_LIT)


def pill(word: str) -> tuple[str, str] | None:
    """(Farbe, Schrift) für einen Status, None ohne Schild."""
    got = PILLS.get(word)
    return SAFE_PILLS.get(got, got) if glance.safe else got


# --------------------------------------------------------------------------
# Malen
# --------------------------------------------------------------------------

def rgb(colour: str) -> tuple[int, int, int]:
    return int(colour[1:3], 16), int(colour[3:5], 16), int(colour[5:7], 16)


def mix(a: tuple, b: tuple, part: float) -> tuple[int, int, int]:
    """part = 0: a, 1: b"""
    return tuple(round(x + (y - x) * part) for x, y in zip(a, b))


def png(rows: list[bytes], width: int, alpha: bool = False) -> bytes:
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, len(rows), 8, 6 if alpha else 2, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(b"".join(b"\0" + r for r in rows), 1)) + chunk(b"IEND", b"")


def box(width: int, height: int, radius: int, line: int, fill: str, edge: str, around: str = "") -> bytes:
    """Rechteck mit runden Ecken als PNG. Nur die Ecke wird je Bildpunkt gerechnet. around: Farbe dahinter, leer = durchsichtig."""
    inner, border, outer = rgb(fill), rgb(edge), rgb(around) if around else None
    r = min(radius, width // 2, height // 2)
    put = (lambda c, a=1.0: bytes((*c, round(a * 255)))) if outer is None else (lambda c, a=1.0: bytes(mix(outer, c, a)))
    solid = lambda c: bytes((*c, 255)) if outer is None else bytes(c)
    rows = []
    for y in range((height + 1) // 2):
        left = b""
        for x in range(r):
            if y >= r:
                left += solid(border if x < line else inner)
                continue
            far = ((r - x - .5) ** 2 + (r - y - .5) ** 2) ** .5
            shown, deep = min(1, max(0, r - far + .5)), min(1, max(0, r - line - far + .5))
            left += put(mix(border, inner, deep), shown)
        n = 4 if outer is None else 3
        right = b"".join(left[i:i + n] for i in range(len(left) - n, -1, -n))
        room = width - 2 * r
        if y < line:
            mid = solid(border) * room
        elif r >= line:
            mid = solid(inner) * room
        else:
            mid = solid(border) * line + solid(inner) * (room - 2 * line) + solid(border) * line
        rows.append(left + mid + right)
    return png(rows + rows[:height // 2][::-1], width, outer is None)


# --------------------------------------------------------------------------
# Stile
# --------------------------------------------------------------------------

class Look:
    MIDDLE, LONG = 48, 400                       # so hoch und so breit ist die gedehnte Mitte: je größer, desto weniger Kacheln muss Tk malen. Knöpfe und Felder sind viel breiter als hoch
    SIDES = ("n", "s", "w", "e")
    THEME = "stnh"                               # eigenes Thema von ttk neben „clam“: So bleibt „Klassisch“ unberührt
    COPIED = (".", "TButton", "TMenubutton", "TCheckbutton", "TRadiobutton", "TEntry", "TCombobox", "TSpinbox", "TNotebook", "TNotebook.Tab", "TLabelframe", "TProgressbar", "TPanedwindow", "Sash", "TScrollbar",
              "Treeview", "Treeview.Heading", "Heading")

    def __init__(self, app):
        self.app, self.style = app, app.style
        self.boxes: "weakref.WeakSet[ttk.Frame]" = weakref.WeakSet()      # Rahmen um Textfelder und Tabellen
        self.images: dict[str, tk.PhotoImage] = {}
        self.pills: dict[tuple, tk.PhotoImage] = {}
        self.line: tk.PhotoImage | None = None               # Trennlinie zwischen den Überschriften einer Tabelle
        self.arrows = {on: tk.PhotoImage(master=app, width=round(11 * app.scale), height=round(8 * app.scale)) for on in (False, True)}      # ▾, ohne und mit Filter

    @property
    def form(self) -> str:
        return self.app.cfg["form"]

    @property
    def modern(self) -> bool:
        return self.form != CLASSIC

    @property
    def radius(self) -> int:
        return round(RADIUS.get(self.form, 0) * self.app.scale)

    def frame(self, parent) -> ttk.Frame:
        """Rahmen um ein Textfeld oder eine Tabelle: Beide können selbst nicht rund sein."""
        f = ttk.Frame(parent, style="Box.TFrame", padding=self._inside())
        self.boxes.add(f)
        return f

    def _inside(self) -> int:
        return max(2, round(PAD * self.app.scale)) if self.modern else 0

    # ---------- Bilder ----------
    def _paint(self):
        """Dieselben Bilder mit den Farben und dem Radius von jetzt."""
        p, s = self.app.pal, self.app.scale
        line, border = max(1, round(s)), max(2, round(max(RADIUS.values()) * s))
        soft = "#%02x%02x%02x" % mix(rgb(p["field"]), rgb(p["bg"]), .5)
        looks = {"button": (p["button"], p["border"]), "button_lit": (p["active"], p["border"]), "button_off": (p["bg"], p["border"]), "button_focus": (p["button"], p["accent"]),
                 "call": (CALL, CALL), "call_lit": (CALL_LIT, CALL_LIT), "call_focus": (CALL, p["fg"]), "stop": (stop()[0], stop()[0]), "stop_lit": (stop()[1], stop()[1]), "stop_focus": (stop()[0], p["fg"]), "on": (p["sel"], p["accent"]), "on_focus": (p["sel"], p["fg"]), "field": (p["field"], p["border"]), "field_focus": (p["field"], p["accent"]),
                 "field_off": (soft, p["border"]), "tab": (p["bg"], p["bg"]), "tab_lit": (p["head"], p["head"]), "tab_on": (p["sel"], p["sel"])}
        wide, high = 2 * border + self.LONG, 2 * border + self.MIDDLE
        looks |= {"sky_" + n: looks[n] for n in ("button", "button_lit", "button_off", "button_focus", "field", "field_off", "field_focus")}      # dieselben für den Kopf: Um die runden Ecken liegt dort das Blau
        for name, (fill, edge) in looks.items():
            data = base64.b64encode(box(wide, high, self.radius, line, fill, edge, SKY[1] if name.startswith("sky_") else p["bg"]))
            if name in self.images:
                self.images[name].configure(data=data)
            else:
                self.images[name] = tk.PhotoImage(master=self.app, data=data)
        # Der Rahmen um Textfelder und Tabellen besteht nur aus seinen vier Rändern. Die Mitte verdeckt ohnehin der Inhalt, sie zu malen kostete auf einem großen Bildschirm fast 100 ms je Seite
        for side, part in zip(self.SIDES, ((0, 0, wide, border), (0, high - border, wide, high), (0, border, border, high - border), (wide - border, border, wide, high - border))):
            img = self.images.setdefault(f"edge_{side}", tk.PhotoImage(master=self.app))
            img.configure(width=part[2] - part[0], height=part[3] - part[1])
            img.tk.call(img, "copy", self.images["field"], "-from", *part, "-to", 0, 0)

    def _create(self):
        """Eigenes Thema: Grundwerte von „clam“, andere Bilder und Aufbauten."""
        st = self.style
        base = {n: (st.configure(n) or {}, st.map(n) or {}) for n in self.COPIED}
        st.theme_create(self.THEME, parent="clam")
        st.theme_use(self.THEME)
        for name, (options, states) in base.items():
            st.configure(name, **options)
            st.map(name, **states)
        self._paint()
        i, border, line = self.images, max(2, round(max(RADIUS.values()) * self.app.scale)), max(1, round(self.app.scale))
        opts = {"border": border, "padding": line, "sticky": "nswe", "width": 2 * border, "height": 2 * border}      # sonst wäre alles mindestens so groß wie das Bild
        inner = opts | {"padding": (line, 2 * line, max(line, border // 2), 2 * line)}                               # der Pfeil der Auswahlliste bleibt innerhalb der Rundung
        st.element_create("Look.button", "image", i["button"], ("disabled", i["button_off"]), ("active", i["button_lit"]), ("focus", i["button_focus"]), **opts)
        st.element_create("Look.call", "image", i["call"], ("disabled", i["button_off"]), ("active", i["call_lit"]), ("focus", i["call_focus"]), **opts)
        st.element_create("Look.stop", "image", i["stop"], ("disabled", i["button_off"]), ("active", i["stop_lit"]), ("focus", i["stop_focus"]), **opts)
        st.element_create("Look.on", "image", i["on"], **opts)
        st.element_create("Look.pick", "image", i["on"], ("focus", i["on_focus"]), **opts)
        st.element_create("Look.field", "image", i["field"], ("disabled", i["field_off"]), ("focus", i["field_focus"]), **inner)
        st.element_create("Sky.button", "image", i["sky_button"], ("disabled", i["sky_button_off"]), ("active", i["sky_button_lit"]), ("focus", i["sky_button_focus"]), **opts)
        st.element_create("Sky.field", "image", i["sky_field"], ("disabled", i["sky_field_off"]), ("focus", i["sky_field_focus"]), **inner)
        for side in self.SIDES:
            flat = side in "ns"
            st.element_create(f"Look.{side}", "image", i[f"edge_{side}"], border=(border, 0) if flat else 0, sticky="we" if flat else "ns", **({"width": 2 * border} if flat else {"height": 1}))
        st.element_create("Look.tab", "image", i["tab"], ("selected", i["tab_on"]), ("active", i["tab_lit"]), **opts)
        self._layouts()

    def _lines(self):
        """Dünne Linie am rechten Rand jeder Überschrift. Dort zieht man die Spalte breiter. Entsteht einmal in „clam“, das eigene Thema erbt sie."""
        p, st = self.app.pal, self.style
        wide = max(1, round(self.app.scale))
        if self.line is None:
            self.line = tk.PhotoImage(master=self.app, width=wide, height=8)
            before = st.theme_use()
            st.theme_use("clam")
            st.element_create("Head.line", "image", self.line, border=0, sticky="ns", width=wide)
            cell, *rest = st.layout("Treeview.Heading")
            st.layout("Treeview.Heading", [cell, ("Head.line", {"side": "right", "sticky": "ns"}), *rest])
            st.theme_use(before)
        for on, img in self.arrows.items():                  # ▾ zum Filtern, eingeschaltet als Trichter in der Farbe des Themas
            w, h, colour = img.width(), img.height(), p["accent"] if on else p["muted"]
            for y in range(h):
                half = max(w / 2 * (1 - y / (h * .7)), w / 9 if on else 0)
                if half >= .5:
                    img.put(colour, to=(round(w / 2 - half), y, max(round(w / 2 + half), round(w / 2 - half) + 1), y + 1))
        self.line.put("#%02x%02x%02x" % mix(rgb(p["head"]), rgb(p["muted"]), .6), to=(0, 0, wide, 8))

    def _layouts(self):
        st = self.style
        inside = lambda element, pad, child: [(element, {"sticky": "nswe", "children": [(pad, {"sticky": "nswe", "children": [(child, {"sticky": "nswe"})]})]})]
        st.layout("TButton", inside("Look.button", "Button.padding", "Button.label"))
        st.layout("Accent.TButton", inside("Look.call", "Button.padding", "Button.label"))
        for name in STOPS:
            st.layout(name, inside("Look.stop", "Button.padding", "Button.label"))
        for name in ("TouchOn.TButton", "TouchLowOn.TButton"):
            st.layout(name, inside("Look.on", "Button.padding", "Button.label"))
        st.layout("Pick.TButton", inside("Look.pick", "Button.padding", "Button.label"))
        st.layout("TMenubutton", [("Look.button", {"sticky": "nswe", "children": [("Menubutton.indicator", {"side": "right", "sticky": ""}),
                                                                                  ("Menubutton.padding", {"sticky": "we", "children": [("Menubutton.label", {"side": "left", "sticky": ""})]})]})])
        menu = st.layout("TMenubutton")
        st.layout("Sky.TButton", inside("Sky.button", "Button.padding", "Button.label"))
        st.layout("Sky.TMenubutton", [("Sky.button", menu[0][1])])
        st.layout("Sky.TEntry", inside("Sky.field", "Entry.padding", "Entry.textarea"))
        st.layout("TEntry", inside("Look.field", "Entry.padding", "Entry.textarea"))
        st.layout("TCombobox", [("Look.field", {"sticky": "nswe", "children": [("Combobox.downarrow", {"side": "right", "sticky": "ns"}),
                                                                               ("Combobox.padding", {"sticky": "nswe", "children": [("Combobox.textarea", {"sticky": "nswe"})]})]})])
        st.layout("TNotebook.Tab", inside("Look.tab", "Notebook.padding", "Notebook.label"))
        for name in ("Strip.TLabel", "Area.TLabel"):
            st.layout(name, inside("Look.tab", "Label.padding", "Label.label"))
        st.layout("Box.TFrame", [(f"Look.{x}", {"side": {"n": "top", "s": "bottom", "w": "left", "e": "right"}[x], "sticky": "we" if x in "ns" else "ns"}) for x in self.SIDES])

    # ---------- Einstellen ----------
    def apply(self):
        """Nach jedem Wechsel von Farbe oder Form."""
        want = self.THEME if self.modern else "clam"
        self._lines()
        if self.modern and self.THEME not in self.style.theme_names():
            self._create()
        elif self.modern:
            self._paint()
        if self.style.theme_use() != want:
            self.style.theme_use(want)
        self._common()
        if self.modern:
            self._modern()
        for f in list(self.boxes):
            try:
                f.configure(padding=self._inside())
            except tk.TclError:                              # Fenster ist schon zu
                self.boxes.discard(f)
        self.pills.clear()

    def _common(self):
        app = self.app
        p, s = app.pal, self.style
        f_ui, f_bold = ("Segoe UI", 10), ("Segoe UI", 10, "bold")
        app.configure(bg=p["bg"])
        flow.Back.paint(p["bg"])
        s.configure(".", background=p["bg"], foreground=p["fg"], fieldbackground=p["field"], font=f_ui,
                    bordercolor=p["border"], lightcolor=p["bg"], darkcolor=p["bg"], troughcolor=p["field"],
                    selectbackground=p["sel"], selectforeground=p["selfg"], insertcolor=p["fg"])
        s.configure("TFrame", background=p["bg"])
        s.configure("TLabel", background=p["bg"], foreground=p["fg"])
        s.configure("Muted.TLabel", foreground=p["muted"])
        s.configure("Hint.TLabel", foreground=p["muted"], background=p["field"])   # Platzhalter in Eingabefeldern
        s.configure("Head.TLabel", font=f_bold, foreground=p["fg"])
        s.configure("Step.TLabel", font=f_bold, foreground=p["fg"], padding=(0, 1))
        s.configure("NextStep.TLabel", font=f_bold, foreground=p["bg"], background=p["warn"], padding=(6, 1))
        s.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        s.configure("Badge.TLabel", font=f_bold, padding=(8, 2))
        s.configure("TButton", background=p["button"], foreground=p["fg"], bordercolor=p["border"],
                    lightcolor=p["button"], darkcolor=p["button"], padding=(10, 4), focuscolor=p["button"])
        s.map("TButton", background=[("disabled", p["bg"]), ("active", p["active"])],
              foreground=[("disabled", p["muted"])])
        s.configure("Small.TButton", font=("Segoe UI", 8), padding=(int(8 * app.scale), int(1 * app.scale)))
        s.configure("SmallBad.TButton", font=("Segoe UI", 8, "bold"), padding=(int(8 * app.scale), int(1 * app.scale)), foreground=p["bad"])
        s.configure("SmallNew.TButton", font=("Segoe UI", 8, "bold"), padding=(int(8 * app.scale), int(1 * app.scale)), foreground=p["accent"])
        s.configure("Accent.TButton", font=f_bold)
        red, lit = stop()
        for name in STOPS:
            s.configure(name, background=red, foreground=STOP_INK, bordercolor=red, lightcolor=red, darkcolor=red, focuscolor=STOP_INK)
            s.map(name, background=[("disabled", p["bg"]), ("active", lit)], foreground=[("disabled", p["muted"])])
        s.configure("SmallStop.TButton", font=("Segoe UI", 8), padding=(int(8 * app.scale), int(1 * app.scale)))
        s.configure("TouchStop.TButton", font=("Segoe UI", 13, "bold"), padding=(int(12 * app.scale), int(16 * app.scale)))
        s.configure("Touch.TButton", font=("Segoe UI", 13, "bold"), padding=(int(12 * app.scale), int(16 * app.scale)))      # auch mit dem Finger zu treffen
        s.configure("TouchOn.TButton", font=("Segoe UI", 13, "bold"), padding=(int(12 * app.scale), int(16 * app.scale)), background=p["sel"], foreground=p["selfg"])
        s.map("TouchOn.TButton", background=[("active", p["sel"])])
        s.configure("TouchLow.TButton", font=("Segoe UI", 11, "bold"), padding=(int(6 * app.scale), int(4 * app.scale)))      # dieselben, wenn wenig Platz ist
        s.configure("TouchLowOn.TButton", font=("Segoe UI", 11, "bold"), padding=(int(6 * app.scale), int(4 * app.scale)), background=p["sel"], foreground=p["selfg"])
        s.map("TouchLowOn.TButton", background=[("active", p["sel"])])
        s.configure("Choice.TButton", focuscolor=p["accent"])                              # eines von mehreren Bildern: Auch bei „Klassisch“ sieht man, wo Tab gerade steht
        s.configure("Pick.TButton", font=f_bold, background=p["sel"], foreground=p["selfg"], bordercolor=p["accent"], focuscolor=p["selfg"])      # gewählt, aber nicht der wichtigste Knopf
        s.map("Pick.TButton", background=[("active", p["sel"])], foreground=[])
        s.configure(touch.BAR, arrowsize=int(30 * app.scale))
        s.configure("Touch.Treeview", rowheight=int(36 * app.scale), font=("Segoe UI", 11))
        s.configure("Lists.Treeview", rowheight=int(52 * app.scale), font=("Segoe UI", 11))      # zwei Zeilen Text
        s.configure("TMenubutton", background=p["button"], foreground=p["fg"], bordercolor=p["border"], arrowcolor=p["fg"],
                    lightcolor=p["button"], darkcolor=p["button"], padding=(10, 4))
        s.map("TMenubutton", background=[("active", p["active"])])
        s.configure("TCheckbutton", background=p["bg"], foreground=p["fg"], indicatorbackground=p["field"],
                    indicatorforeground=p["fg"], indicatorsize=int(13 * app.scale))
        s.map("TCheckbutton", background=[("active", p["bg"])], indicatorforeground=[("selected", p["selfg"])],
              indicatorbackground=[("selected", p["sel"]), ("active", p["active"])])
        # Gewählt ist ganz gefüllt, nicht gewählt ist leer. Ohne eigene Farben nähme „clam“ Weiß für den leeren, im Dunkeln sähe es genau falsch herum aus
        s.configure("TRadiobutton", background=p["bg"], foreground=p["fg"], indicatorbackground=p["field"], indicatorforeground=p["field"], indicatorsize=int(13 * app.scale),
                    upperbordercolor=p["muted"], lowerbordercolor=p["muted"])
        s.map("TRadiobutton", background=[("active", p["bg"])], foreground=[("disabled", p["muted"])],
              indicatorbackground=[("selected", p["accent"]), ("active", p["active"])], indicatorforeground=[("selected", p["accent"]), ("active", p["active"])])
        s.configure("TEntry", fieldbackground=p["field"], foreground=p["fg"], insertcolor=p["fg"])
        s.configure("TCombobox", fieldbackground=p["field"], foreground=p["fg"], background=p["button"],
                    arrowcolor=p["fg"])
        s.map("TCombobox", fieldbackground=[("readonly", p["field"])], foreground=[("readonly", p["fg"])])
        app.option_add("*TCombobox*Listbox.background", p["field"])
        app.option_add("*TCombobox*Listbox.foreground", p["fg"])
        app.option_add("*TCombobox*Listbox.selectBackground", p["sel"])
        app.option_add("*TCombobox*Listbox.selectForeground", p["selfg"])
        s.configure("Treeview", background=p["field"], fieldbackground=p["field"], foreground=p["fg"],
                    rowheight=int(24 * app.scale), bordercolor=p["border"])
        s.map("Treeview", background=[("selected", p["sel"])], foreground=[("selected", p["selfg"])])
        s.configure("Treeview.Heading", background=p["head"], foreground=p["fg"], font=f_bold,
                    bordercolor=p["border"], lightcolor=p["head"], darkcolor=p["head"])
        s.map("Treeview.Heading", background=[("active", p["active"])])
        s.configure("TNotebook", background=p["bg"], bordercolor=p["border"], tabmargins=(2, 4, 2, 0))
        s.configure("TNotebook.Tab", background=p["head"], foreground=p["muted"], padding=(14, 5),
                    bordercolor=p["border"], lightcolor=p["head"])
        s.map("TNotebook.Tab", background=[("selected", p["field"])], foreground=[("selected", p["fg"])])
        s.layout("Bare.TNotebook.Tab", [])                    # nur die Seiten, die Reiter darüber sind tabstrip.Strip
        s.configure("Bare.TNotebook", tabmargins=0)
        s.configure("Strip.TLabel", background=p["head"], foreground=p["muted"], font=f_bold, padding=(12, 4), bordercolor=p["border"], relief="flat")
        s.map("Strip.TLabel", background=[("selected", p["field"]), ("active", p["active"])], foreground=[("selected", p["fg"])])
        s.configure("Next.TLabel", background="#%02x%02x%02x" % mix(rgb(p["bg"]), rgb(p["accent"]), .24), foreground=p["fg"], font=f_bold, padding=(10, 4))      # „Als Nächstes“ im Fall
        s.configure("Card.TFrame", background=p["field"])      # die Karten der Startseite
        s.configure("Card.TLabel", background=p["field"], foreground=p["muted"])
        s.configure("CardHead.TLabel", background=p["field"], foreground=p["fg"], font=f_bold)
        s.configure("CardBig.TLabel", background=p["field"], foreground=p["fg"], font=("Segoe UI", 12, "bold"))
        sky = SKY[1] if self.modern else p["bg"]
        s.configure("Sky.TFrame", background=sky)
        for name in ("TLabel", "TButton", "TMenubutton", "TEntry"):      # die Ecken zeigen, was dahinter liegt
            s.configure(f"Sky.{name}", background=sky if self.modern or name == "TLabel" else p["button"])
        if not self.modern:                                  # im kleinsten Fenster zählt jeder Bildpunkt: drei Zeilen über dem Inhalt
            for name in ("TButton", "TMenubutton"):
                s.configure(f"Sky.{name}", padding=(10, 1))
            s.configure("Strip.TLabel", padding=(12, 1))
        s.configure("Area.TLabel", background=p["head"], foreground=p["muted"], font=("Segoe UI", 11, "bold"), padding=(12, 3), bordercolor=p["border"], relief="flat")      # die Bereiche, eine Stufe größer als das, was darin liegt
        s.map("Area.TLabel", background=[("selected", p["field"]), ("active", p["active"])], foreground=[("selected", p["fg"])])
        s.configure("TPanedwindow", background=p["bg"])
        s.configure("Grip.TFrame", background=p["border"])
        app.column.canvas.configure(bg=p["bg"])
        app.report_page.scroll.canvas.configure(bg=p["bg"])
        app.report_page.more.canvas.configure(bg=p["bg"])
        s.configure("Sash", sashthickness=int(8 * app.scale), gripcount=int(12 * app.scale), background=p["border"], bordercolor=p["fg"], lightcolor=p["border"])
        for way in ("Vertical", "Horizontal"):               # breiter, auch mit dem Finger zu greifen
            s.configure(f"Grip.TPanedwindow.{way}.Sash", sashthickness=int(14 * app.scale), gripcount=int(20 * app.scale))
            s.configure(f"Wide.TPanedwindow.{way}.Sash", sashthickness=int(22 * app.scale), gripcount=int(24 * app.scale), bordercolor=p["muted"])      # im Testplan, der steht oft auf einem Touchscreen
        grip = "#%02x%02x%02x" % mix(rgb(p["muted"]), rgb(p["button"]), .5)               # der Griff hebt sich von der Bahn ab
        for orient in ("Vertical", "Horizontal"):
            s.configure(f"{orient}.TScrollbar", background=grip, troughcolor=p["bg"], arrowsize=round(bars.WIDE * app.scale),
                        bordercolor=p["bg"], arrowcolor=p["fg"], lightcolor=grip, darkcolor=grip)
            s.map(f"{orient}.TScrollbar", background=[("disabled", p["bg"]), ("active", p["muted"])],
                  arrowcolor=[("disabled", p["border"])])
        s.configure("TProgressbar", background=p["accent"], troughcolor=p["field"])

    def _modern(self):
        """Was bei „Eckig“ und „Rund“ anders ist als bei „Klassisch“."""
        p, s, k = self.app.pal, self.style, self.app.scale
        px = lambda *v: tuple(round(x * min(k, 1.5)) for x in v)      # bei starker Vergrößerung nicht ganz mit, sonst passen die Reihen nicht mehr ins Fenster
        round_ = self.form == ROUND                          # „Eckig“ hat dasselbe Thema, der Aufbau muss also auch zurück
        s.layout("NextStep.TLabel", [("Look.call", {"sticky": "nswe", "children": [("Label.padding", {"sticky": "nswe", "children": [("Label.label", {"sticky": "nswe"})]})]})] if round_ else s.layout("TLabel"))
        # Alle Schritte gleich hoch: Ein gewöhnliches Schild hat oben und unten einen Rahmen von 2, die runde Fläche stattdessen den Rand des Bildes
        line = max(1, round(k))
        s.configure("NextStep.TLabel", foreground=CALL_INK, background=p["bg"] if round_ else CALL, padding=(6, 2) if round_ else (6, 1))
        s.configure("Step.TLabel", padding=(0, line if round_ else 1))
        s.map("TButton", background=[], foreground=[("disabled", p["muted"])])
        s.configure("TButton", padding=px(8, 3), background=p["bg"])
        s.configure("Small.TButton", padding=px(7, 1))
        s.configure("SmallBad.TButton", padding=px(7, 1))
        s.configure("SmallNew.TButton", padding=px(7, 1))
        s.configure("Accent.TButton", foreground=CALL_INK)
        for name in STOPS:
            s.configure(name, background=p["bg"], foreground=STOP_INK)
            s.map(name, background=[], foreground=[("disabled", p["muted"])])
        s.configure("SmallStop.TButton", padding=px(7, 1))
        s.configure("SkyStop.TButton", background=SKY[1])
        s.map("Accent.TButton", foreground=[("disabled", p["muted"])])
        s.map("TouchOn.TButton", background=[])
        s.map("TouchLowOn.TButton", background=[])
        s.configure("TMenubutton", padding=px(8, 3), background=p["bg"])
        s.map("TMenubutton", background=[])
        s.configure("TEntry", padding=px(4, 2), background=p["bg"])
        s.configure("Box.TFrame", background=p["field"])
        flat = {"bordercolor": p["field"], "lightcolor": p["field"], "darkcolor": p["field"]}
        s.configure("TCombobox", padding=px(4, 2), background=p["field"], arrowcolor=p["fg"], **flat)
        s.map("TCombobox", background=[], fieldbackground=[], bordercolor=[], lightcolor=[], darkcolor=[], foreground=[("disabled", p["muted"]), ("readonly", p["fg"])], arrowcolor=[("disabled", p["muted"])])
        s.configure("Treeview", **flat)
        s.map("Treeview", bordercolor=[], lightcolor=[], background=[("selected", p["sel"])], foreground=[("selected", p["selfg"])])
        s.configure("Treeview.Heading", bordercolor=p["head"], relief="flat")
        s.configure("TNotebook", bordercolor=p["bg"], lightcolor=p["bg"], darkcolor=p["bg"], tabmargins=(0, 0, 0, round(4 * k)))
        s.configure("TNotebook.Tab", padding=px(8, 3), background=p["bg"])
        s.map("TNotebook.Tab", background=[], foreground=[("selected", p["selfg"])], expand=[], padding=[], lightcolor=[])
        s.configure("Strip.TLabel", padding=px(9, 5), background=p["bg"])
        s.map("Strip.TLabel", background=[], foreground=[("selected", p["selfg"])])
        s.configure("Area.TLabel", padding=px(12, 6), background=p["bg"])
        s.map("Area.TLabel", background=[], foreground=[("selected", p["selfg"])])
        for name in ("TButton", "TMenubutton", "TEntry"):
            s.map(f"Sky.{name}", background=[])

    # ---------- Schilder ----------
    def pill(self, colour: str, width: int, height: int) -> tk.PhotoImage:
        key = (colour, width, height)
        if key not in self.pills:
            self.pills[key] = tk.PhotoImage(master=self.app, data=base64.b64encode(box(width, height, height // 2 if self.form == ROUND else 0, 0, colour, colour)))
        return self.pills[key]


# --------------------------------------------------------------------------
# Kopfzeile
# --------------------------------------------------------------------------

STARS = ((.03, .2, 1), (.075, .9, 1), (.197, .22, 1), (.237, .1, 1), (.316, .07, 2), (.354, .47, 1), (.405, .56, 2), (.467, .16, 1), (.489, .1, 1), (.507, .92, 1), (.543, .33, 2), (.557, .08, 1), (.583, .28, 1),
         (.61, .74, 1), (.652, .7, 2), (.71, .12, 1), (.722, .28, 1), (.781, .5, 2), (.828, .67, 1), (.85, .6, 1), (.877, .07, 2), (.935, .1, 1), (.972, .8, 1))


BIG, SMALL = ("Segoe UI", 14, "bold"), ("Segoe UI", 9)      # die Schriften im Kopf


class Header(tk.Canvas):
    """Name, Mod-Version und Spielversion auf Nachtblau, daneben der Mod-Ordner, rechts die Bedienelemente. Nur bei „Eckig“ und „Rund“."""
    HIGH, LEAST = 40, 190                        # LEAST: so viel Platz bekommt der Mod-Ordner wenigstens, ehe er umbricht

    def __init__(self, app):
        super().__init__(app, highlightthickness=0, borderwidth=0, bg=SKY[0], height=round(self.HIGH * app.scale))
        self.app, self.line, self.row = app, "", None
        self.left = self.end = 0                             # Hier endet der Name, und hier beginnen die Bedienelemente. Dazwischen liegt der Himmel
        self.busy = False                                    # solange etwas läuft, reicht die Zeile mit „Abbrechen“ bis an den Namen
        self._job, self._drawn, self._known, self._tall = None, None, set(), 0
        self.bind("<Configure>", lambda e: self.place_row())
        self.tag_bind("mod", "<Button-1>", lambda e: app.show_settings("folders"))      # nur der Text, daneben tut ein Klick nichts
        self.tag_bind("mod", "<Enter>", lambda e: self.configure(cursor="hand2"))
        self.tag_bind("mod", "<Leave>", lambda e: self.configure(cursor=""))
        tips.ItemTip(self, "mod", lambda: app.tip_mod.text)

    def ink(self, warn: bool = False) -> str:
        """Schriftfarbe für das, was auf dem Kopf liegt. Auf dem Nachtblau ist sie in jeder Farbe dieselbe."""
        return (CALL if warn else "#c9d6f5") if self.app.look.modern else self.app.pal["warn" if warn else "muted"]

    def hold(self, row: tk.Misc):
        """Die Bedienelemente rechts vom Namen. „Klassisch“ hat keinen Kopf, dort sind sie eine gewöhnliche Zeile."""
        self.row = row
        self.seat()
        if self.app.look.modern:
            row.pack_forget()
            if not self.find_withtag("row"):
                self.create_window(0, 0, window=row, anchor="nw", tags="row")
                row.bind("<Configure>", self.later, add="+")
            self.place_row()
        else:
            self.delete("row")
            others = [w for w in self.app.pack_slaves() if w is not row]
            row.pack(side="top", fill="x", **({"before": others[0]} if others else {}))

    def seat(self, busy: bool | None = None):
        """Der Mod-Ordner: auf dem Kopf gezeichnet, damit Verlauf und Sterne um ihn herum zu sehen sind. Bei „Klassisch“ ein Feld in der Zeile."""
        self.busy = self.busy if busy is None else busy
        w = self.app.lbl_mod
        want = not self.busy and not self.app.look.modern
        if want != bool(w.winfo_manager()):
            flow.free(self.app.top_row)
            w.pack(side="left") if want else w.pack_forget()      # nur so breit wie sein Text
        self.place_row()

    def later(self, _=None):
        if self._job is None:
            self._job = self.after_idle(self.place_row)

    def place_row(self):
        self._job = None
        if not self.winfo_exists() or not self.app.look.modern:
            return
        s, wide = self.app.scale, self.winfo_width()
        self._measure()
        self.end, high = wide, round(self.HIGH * s)
        text = "" if self.busy or self.row is None else str(self.app.lbl_mod.cget("text"))
        if self.row is not None and self.find_withtag("row"):
            for w in self.row.winfo_children():              # andere Sprache oder Rolle: Die Knöpfe werden breiter oder schmaler
                if w not in self._known:
                    self._known.add(w)
                    w.bind("<Configure>", self.later, add="+")
            need = min(self._wide(text), round(self.LEAST * s)) + round(12 * s) if text else 0
            room = wide - self.left - need
            self.end = self.left if self.busy else wide - max(1, min(room, self.row.wrap.natural()))
            high = max(high, self.row.winfo_reqheight())
            self.coords("row", self.end, 0)
            self.itemconfigure("row", width=max(1, wide - self.end))
        ink = str(self.app.lbl_mod.cget("foreground")) if text else ""
        if (now := (wide, high, self.left, self.end, text, ink, self.line, s)) != self._drawn:
            self._drawn = now
            self.draw()
        if text and (box := self.bbox("mod")):               # eine lange Warnung bricht um
            high = max(high, box[3] - box[1] + round(4 * s))
        if self.find_withtag("row"):
            self.itemconfigure("row", height=high)
        if self.winfo_pixels(self.cget("height")) != high:
            self.configure(height=high)                      # das meldet sich wieder als <Configure>
        elif self.winfo_height() != self._tall:
            self.draw()

    def _wide(self, text: str) -> int:
        return max(faces.wide(self, SMALL, x) for x in text.split("\n"))

    def _measure(self):
        """Wo der Name beginnt und wo er endet."""
        s = self.app.scale
        self._img = brand.small(self.app, brand.chosen(self.app.cfg), round(32 * s))
        self._name = round(12 * s) + (self._img.width() if self._img else 0)
        self.left = self._name + max(faces.wide(self, BIG, brand.DOTTED), faces.wide(self, SMALL, self.line)) + round(12 * s)

    def show(self, line: str = ""):
        """An die oberste Stelle, oder weg."""
        self.line = line or self.line
        on = self.app.look.modern
        if on and not self.winfo_manager():
            others = self.app.pack_slaves()
            self.pack(side="top", fill="x", **({"before": others[0]} if others else {}))
        elif not on:
            self.pack_forget()
        if self.row is not None:                             # nach einem Wechsel der Form liegt er auf dem Kopf oder ist wieder eine eigene Zeile
            self.hold(self.row)
        else:
            self.place_row()

    def draw(self):
        s, wide, high = self.app.scale, self.winfo_width(), self.winfo_height()
        self._tall = high
        self._measure()
        self.configure(cursor="")
        for i in self.find_all():
            if "row" not in self.gettags(i):
                self.delete(i)
        end = self.end if self.row is not None else wide     # hinter den Bedienelementen ist die Fläche einfarbig, sonst sähe man die Ecken der Knöpfe
        a, b, n = rgb(SKY[0]), rgb(SKY[1]), 96
        for k in range(n):
            self.create_rectangle(end * k // n, 0, end * (k + 1) // n + 1, high, outline="", fill="#%02x%02x%02x" % mix(a, b, k / (n - 1)))
        self.create_rectangle(end, 0, wide, high, outline="", fill=SKY[1])
        if self._img:
            self.create_image(round(6 * s), high // 2, image=self._img, anchor="w")
        self.create_text(self._name, round(13 * s), text=brand.DOTTED, anchor="w", fill="#ffffff", font=BIG)
        self.create_text(self._name, round(30 * s), text=self.line, anchor="w", fill="#c9d6f5", font=SMALL)
        box = None
        if self.row is not None and not self.busy:
            self.create_text(self.left, high // 2, text=self.app.lbl_mod.cget("text"), anchor="w", fill=str(self.app.lbl_mod.cget("foreground")) or self.ink(), font=SMALL,
                             width=max(1, end - self.left - round(8 * s)), tags="mod")
            box = self.bbox("mod")
        gap = round(3 * s)
        for x, y, size in STARS:                             # verteilt über das freie Stück zwischen Name und Bedienelementen, nie hinter Schrift
            r = max(1, round(size * s * .6))
            x, y = self.left + x * (end - self.left), y * high
            if x + r < end and not (box and box[0] - gap < x + r and x < box[2] + gap and box[1] - gap < y + r and y < box[3] + gap):
                self.create_oval(x, y, x + r, y + r, outline="", fill="#ffffff" if size == 1 else "#ffe9c4", tags="star")
