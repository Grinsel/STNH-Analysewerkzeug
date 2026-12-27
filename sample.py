"""
Vorschaubilder für „Aussehen“: ein kleines Fenster in Farbe und Form, wie sie eingestellt wären.

Gemalt wird mit look.png, also ohne Zusatzpakete. Jedes Bild ist ein PhotoImage und wird neu gefüllt, wenn es anders aussehen soll.
"""
from __future__ import annotations

import base64
import tkinter as tk

import look

WIDE, HIGH = 124, 66                             # bei Vergrößerung 1


class Sheet:
    """Kleine Fläche für Rechtecke mit runden Ecken, in Bildpunkten."""

    def __init__(self, width: int, height: int, colour: str):
        self.width, self.rows = width, [bytearray(bytes(look.rgb(colour)) * width) for _ in range(height)]

    def rect(self, x: float, y: float, w: float, h: float, colour: str, radius: float = 0) -> None:
        x, y, w, h = round(x), round(y), max(1, round(w)), max(1, round(h))
        c, r = look.rgb(colour), min(round(radius), w // 2, h // 2)
        for j in range(max(0, y), min(len(self.rows), y + h)):
            row, up = self.rows[j], min(j - y, y + h - 1 - j)
            skip = r if up < r else 0
            a, b = max(0, x + skip), min(self.width, x + w - skip)
            if b > a:
                row[3 * a:3 * b] = bytes(c) * (b - a)
            for i in range(skip):                # nur die Ecken einzeln
                part = min(1, max(0, r - ((r - i - .5) ** 2 + (r - up - .5) ** 2) ** .5 + .5))
                for at in (x + i, x + w - 1 - i):
                    if part and 0 <= at < self.width:
                        row[3 * at:3 * at + 3] = bytes(look.mix(tuple(row[3 * at:3 * at + 3]), c, part))


def draw(theme: str, form: str, scale: float) -> bytes:
    """PNG"""
    p, modern, s = look.palette(theme), form != look.CLASSIC, scale
    r = 5 * s if form == look.ROUND else 0
    wide, high = round(WIDE * s), round(HIGH * s)
    sheet = Sheet(wide, high, p["bg"])
    box = lambda x, y, w, h, c, radius=0: sheet.rect(x * s, y * s, w * s, h * s, c, radius)
    top = 4
    if modern:                                   # Kopfzeile mit Sternen
        for k in range(wide):
            sheet.rect(k, 0, 1, 12 * s, "#%02x%02x%02x" % look.mix(look.rgb(look.SKY[0]), look.rgb(look.SKY[1]), k / wide))
        for x, y, size in look.STARS[::2]:
            sheet.rect(x * wide, y * 12 * s, size * s * .7, size * s * .7, "#ffffff")
        top = 16
    for n, x in enumerate((5, 28, 51)):          # Reiter
        box(x, top, 20, 8, p["sel"] if n == 0 else p["head"], r * .6)
        box(x + 4, top + 3, 12, 2, p["selfg"] if n == 0 else p["muted"])
    y, h = top + 12, HIGH - top - 17
    box(5, y, WIDE - 10, h, p["border"], r)      # Tabelle
    sheet.rect(5 * s + 1, y * s + 1, (WIDE - 10) * s - 2, h * s - 2, p["field"], r)
    rows = int((h - 4) // 9)
    for n in range(rows):
        at = y + 3 + 9 * n
        if n == 1:
            box(7, at - 1, WIDE - 14, 8, p["sel"])
        box(11, at + 2, (44, 52, 36, 48, 40)[n % 5], 2, p["selfg"] if n == 1 else p["fg"])
        status = ("behoben", "gemeldet", "angenommen", "bestätigt", "Entwurf")[n % 5]
        if modern:
            box(70, at, 20, 6, look.pill(status)[0], r * .6)
        else:
            box(70, at + 2, 16, 2, p["muted"])
    box(WIDE - 29, HIGH - 16, 20, 8, look.CALL if modern else p["button"], r * .6)      # wichtigster Knopf
    return look.png([bytes(x) for x in sheet.rows], wide)


def show(app, name: str, theme: str, form: str) -> tk.PhotoImage:
    """name: jedes Bild gibt es einmal, beim nächsten Aufruf bekommt es nur einen neuen Inhalt."""
    kept: dict[str, tuple[tuple, tk.PhotoImage]] = app.__dict__.setdefault("samples", {})
    looks, (before, img) = (theme, form, look.glance.safe), kept.get(name, ((), None))
    if before != looks:
        data = base64.b64encode(draw(theme, form, app.scale))
        if img:
            img.configure(data=data)
        else:
            img = tk.PhotoImage(master=app, data=data)
        kept[name] = looks, img
    return img
