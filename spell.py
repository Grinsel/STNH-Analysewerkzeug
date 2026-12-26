"""
Einfache Rechtschreibprüfung für Deutsch und Englisch, ohne KI und ohne Internet.

  words      Wörter eines Textes, ohne Schlüssel, Pfade, Befehle und Text in Anführungszeichen
  Words      kennt ein Wort: Wörterbuch von Windows (winspell.py), Wortschatz der Spieltexte, gemerkte Wörter
  Watch      unterstreicht Unbekanntes in den Feldern, Rechtsklick zeigt Vorschläge und „Wort merken“

Deutsch prüft Windows. Das englische Wörterbuch fehlt in einem deutschen Windows oft, dann gilt der Wortschatz der englischen Texte von Mod
und Grundspiel (rund 70.000 Wörter). Geprüft wird erst, wenn beim Tippen eine Pause ist, und in kleinen Portionen. Geändert wird nie etwas von selbst.
"""
from __future__ import annotations

import difflib
import re
import threading
import time
import tkinter as tk
from pathlib import Path

import bugsearch
import winspell
from lang import tr

WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
SKIP = re.compile(r"```.*?(?:```|\Z)|`[^`\n]*`|„[^“”\"\n]*[“”\"]|“[^”\n]*”|\"[^\"\n]*\"|»[^«\n]*«|\[[^\]\n]*\]|\$[^$\s]*\$|§.|£\w*£?|https?://\S+|"
                  r"\S*[\\/]\S*|\S*\w[_.@=<>]\w\S*|\S*\d\S*|" + re.escape(bugsearch.READ_MARK) + r".*\Z", re.S)
FAULT = "spell"                                  # Name der Markierung
EXTRA = set("append archive checkbox savegame savegames playlist precondition proofread quotation remark retest retested spanish portuguese subtitle summarise summarised typo typos underlined unpacking untitled "
            "whitespace writable markdown git github discord ollama workaround reproducible reproduce screenshot screenshots tooltip tooltips localisation localization stnh changelog hotfix modder modding "
            "beta spielstand spielstände mod mods bug bugs bugreport".split())
ENDS = (("s", ""), ("es", ""), ("ed", ""), ("ed", "e"), ("d", ""), ("ing", ""), ("ing", "e"), ("ly", ""), ("er", ""), ("ies", "y"), ("ied", "y"), ("'s", ""), ("’s", ""))
PORTION, PAUSE = 40, 700                         # neue Wörter auf einmal; Millisekunden zwischen zwei Blicken


def words(text: str) -> list[tuple[int, str]]:
    """(Stelle, Wort). Abkürzungen in Großbuchstaben, Namen wie „MacBook“ und Kurzes zählen nicht."""
    text = SKIP.sub(lambda m: " " * len(m[0]), text)
    out = []
    for m in WORD.finditer(text):
        w = m[0]
        if len(w) < 3 or re.search(r"[^\W\d_]*[a-zäöüß][A-ZÄÖÜ]", w) or w.isupper():
            continue
        out.append((m.start(), w))
    return out


class Words:
    """Was als richtig gilt. known muss im Hauptthread laufen, weil das Wörterbuch von Windows daran hängt."""

    def __init__(self, own: list[str]):
        self.books = winspell.open(["de-DE", "en-US", "en-GB"]) or {}
        self.own, self.game, self.ready = {w.casefold() for w in own}, set(), False
        self._seen: dict[str, bool] = {}

    @property
    def able(self) -> bool:
        """Ohne deutsches Wörterbuch wäre alles rot."""
        return "de-DE" in self.books

    def learn(self, texts) -> None:
        """Wortschatz der Spieltexte, im Hintergrund. In Portionen, damit die Oberfläche nicht stockt."""
        found: set[str] = set()
        for n, text in enumerate(texts):
            found.update(w.casefold() for w in WORD.findall(re.sub(r"\$[^$]*\$|\[[^\]]*\]|£\w+|§.|\\n", " ", text)))
            if n % 200 == 0:
                time.sleep(0.001)
        self.game = found
        self._seen = {}
        self.ready = True

    def remember(self, word: str) -> None:
        self.own.add(word.casefold())
        self._seen = {}

    def seen(self, word: str) -> bool:
        return word in self._seen

    def known(self, word: str) -> bool:
        if word not in self._seen:
            self._seen[word] = self._look(word)
        return self._seen[word]

    def _look(self, word: str) -> bool:
        low = word.casefold()
        if low in self.own or low in EXTRA or low in self.game:
            return True
        if any(low.endswith(end) and len(low) - len(end) > 2 and low[:-len(end)] + more in self.game for end, more in ENDS):
            return True
        return any(not book.wrong(word) for book in self.books.values())

    def suggest(self, word: str, limit: int = 5) -> list[str]:
        """Von Windows und aus dem Wortschatz, die ähnlichsten zuerst."""
        low, out = word.casefold(), []
        for book in self.books.values():
            out += book.suggest(word, limit)
        near = [w for w in self.game if w[:1] == low[:1] and abs(len(w) - len(low)) <= 2]
        out += [w.capitalize() if word[:1].isupper() else w for w in difflib.get_close_matches(low, near, 4, 0.8)]
        rank = lambda w: -difflib.SequenceMatcher(None, low, w.casefold()).ratio()
        return sorted(dict.fromkeys(w for w in out if w != word), key=rank)[:limit]


def _units(text: str) -> int:
    """Länge, wie Tk sie zählt: Ein Emoji sind dort bis Tk 8.6 zwei Zeichen, ab Tk 9 eines."""
    return len(text) if tk.TkVersion >= 9 else len(text.encode("utf-16-le")) // 2


class Watch:
    def __init__(self, app):
        self.app, self.words, self.job = app, None, None
        self.fields: list[tk.Text] = []
        self.entries: dict[tk.Entry, list[tk.Frame]] = {}
        self.last: dict[str, str] = {}                       # Feld -> Text beim vorigen Blick
        self.checked: dict[str, str] = {}                    # Feld -> Text, der fertig geprüft ist

    # ---------- Felder ----------
    def text(self, t: tk.Text):
        self.fields.append(t)
        t.tag_configure(FAULT, underline=True, underlinefg="#ff4d4d")
        t.bind("<Button-3>", lambda e: self.menu_text(t, e), add="+")

    def entry(self, e: tk.Entry):
        """Ein einzeiliges Feld kann nichts unterstreichen: Darum liegen dünne rote Striche darunter."""
        self.entries[e] = []
        e.faults = []
        e.bind("<Key>", lambda _: self._wipe(e), add="+")
        e.bind("<Configure>", lambda _: self.forget(e), add="+")
        e.bind("<Button-3>", lambda ev: self.menu_entry(e, ev), add="+")

    def forget(self, w=None):
        """Beim nächsten Blick neu prüfen."""
        if w is None:
            self.checked.clear()
        else:
            self.checked.pop(str(w), None)

    # ---------- An und aus ----------
    @property
    def on(self) -> bool:
        return bool(self.app.cfg.get("spell", True))

    def start(self):
        """Nur, wenn es eingeschaltet ist und Windows ein deutsches Wörterbuch hat."""
        if self.on and self.words is None:
            self.words = Words(self.app.cfg.get("spell_words") or [])
            if self.words.able:
                self._learn()
        if self.on and self.words.able and self.job is None:
            self.job = self.app.after(PAUSE, self._tick)

    def stop(self):
        if self.job is not None:
            self.app.after_cancel(self.job)
            self.job = None
        for t in self.fields:
            t.tag_remove(FAULT, "1.0", "end")
        for e in self.entries:
            self._wipe(e)
        self.forget()

    def _learn(self):
        app, words_ = self.app, self.words
        roots, index = [app.var_mod.get(), app.var_game.get()], app.index

        def texts():
            if index is not None:
                for lang in ("german", "english"):
                    yield from [e.text for e in list(index.entries.get(lang, {}).values())]
                return
            for root in roots:
                for lang in ("german", "english"):
                    folder = Path(root or "?") / "localisation" / lang
                    for p in folder.rglob("*.yml") if folder.is_dir() else ():
                        try:
                            raw = p.read_text(encoding="utf-8-sig", errors="replace")
                        except OSError:
                            continue
                        yield from re.findall(r'"(.*)"', raw)

        def work():
            words_.learn(texts())
            self.checked = {}
        threading.Thread(target=work, daemon=True).start()

    # ---------- Prüfen ----------
    def _tick(self):
        self.job = self.app.after(PAUSE, self._tick)
        if self.words.ready:
            self.look()

    def look(self, wait: bool = True) -> bool:
        """Alle sichtbaren Felder. wait: Erst prüfen, wenn der Text seit dem vorigen Blick gleich blieb, also beim Tippen eine Pause ist.
        Ergebnis: alles fertig?"""
        budget = PORTION
        for w in [*self.fields, *self.entries]:
            try:
                if wait and not w.winfo_viewable():
                    continue
                now = w.get("1.0", "end-1c") if isinstance(w, tk.Text) else w.get()
            except tk.TclError:
                continue
            key = str(w)
            before, self.last[key] = self.last.get(key), now
            if self.checked.get(key) == now or (wait and before != now):
                continue
            found = words(now)
            fresh = [x for x in dict.fromkeys(x for _, x in found) if not self.words.seen(x)]
            for x in fresh[:budget]:
                self.words.known(x)
            if len(fresh) > budget:                          # der Rest kommt gleich, die Oberfläche bleibt frei
                if wait:
                    self.app.after_cancel(self.job)
                    self.job = self.app.after(20, self._tick)
                return False
            budget -= len(fresh)
            typing = self._cursor(w, now)
            wrong = [(at, x) for at, x in found if not self.words.known(x) and not at <= typing <= at + len(x)]
            (self._mark_text if isinstance(w, tk.Text) else self._mark_entry)(w, now, wrong)
            self.checked[key] = now if typing < 0 or not any(at <= typing <= at + len(x) and not self.words.known(x) for at, x in found) else ""
        return True

    def _cursor(self, w, now: str) -> int:
        """Stelle der Schreibmarke, wenn dort gerade getippt wird, sonst -1. Ein halbes Wort ist noch kein Fehler."""
        try:
            if self.app.focus_get_safe() is not w:
                return -1
            return len(w.get("1.0", "insert")) if isinstance(w, tk.Text) else int(w.index("insert"))
        except tk.TclError:
            return -1

    def _mark_text(self, t: tk.Text, now: str, wrong: list[tuple[int, str]]):
        t.tag_remove(FAULT, "1.0", "end")
        for at, x in wrong:
            line, start = now.count("\n", 0, at) + 1, now.rfind("\n", 0, at) + 1
            col = _units(now[start:at])
            t.tag_add(FAULT, f"{line}.{col}", f"{line}.{col + _units(x)}")

    def _wipe(self, e: tk.Entry):
        for m in self.entries.get(e, ()):
            m.place_forget()
        e.faults = []
        self.forget(e)

    def _mark_entry(self, e: tk.Entry, now: str, wrong: list[tuple[int, str]]):
        self._wipe(e)
        e.faults, marks, width, n = wrong, self.entries[e], e.winfo_width(), 0
        for at, x in wrong:
            a, b = e.bbox(_units(now[:at])), e.bbox(_units(now[:at + len(x)]) - 1)
            if not a or not b or a[0] < 0 or a[0] >= width:
                continue
            if n == len(marks):
                marks.append(tk.Frame(e, height=2, bg="#ff4d4d", bd=0))
            marks[n].place(x=a[0], y=min(a[1] + a[3], e.winfo_height() - 3), width=max(4, min(b[0] + b[2], width - 3) - a[0]), height=2)
            n += 1

    # ---------- Rechtsklick ----------
    def menu_text(self, t: tk.Text, ev):
        at = t.index(f"@{ev.x},{ev.y}")
        if FAULT not in t.tag_names(at):
            return None
        a, b = t.tag_prevrange(FAULT, f"{at}+1c")
        return self._popup(ev, t.get(a, b), lambda new: self._put_text(t, a, b, t.get(a, b), new))

    def menu_entry(self, e: tk.Entry, ev):
        at = int(e.index(f"@{ev.x}"))
        hit = next(((s, x) for s, x in getattr(e, "faults", []) if _units(e.get()[:s]) <= at <= _units(e.get()[:s + len(x)])), None)
        if not hit:
            return None
        return self._popup(ev, hit[1], lambda new: self._put_entry(e, *hit, new))

    def menu(self, word: str, put) -> tk.Menu:
        p = self.app.pal
        m = tk.Menu(self.app, tearoff=False, bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"], disabledforeground=p["muted"], relief="flat")
        ideas = self.words.suggest(word)
        for x in ideas:
            m.add_command(label=x, command=lambda x=x: put(x))
        if not ideas:
            m.add_command(label=tr("Kein Vorschlag"), state="disabled")
        m.add_separator()
        m.add_command(label=tr("Wort merken") + f": {word}", command=lambda: self.remember(word))
        return m

    def _popup(self, ev, word: str, put) -> str:
        m = self.menu(word, put)
        try:
            m.tk_popup(ev.x_root, ev.y_root)
        finally:
            m.grab_release()
        return "break"

    def _put_text(self, t: tk.Text, a: str, b: str, old: str, new: str):
        if t.get(a, b) != old:                               # inzwischen geändert
            return
        t.edit_separator()                                   # Strg + Z nimmt genau das zurück, Löschen und Einfügen zusammen
        t.configure(autoseparators=False)
        t.replace(a, b, new)
        t.configure(autoseparators=True)
        t.edit_separator()
        self.forget(t)
        t.event_generate("<KeyRelease>")                     # Vorschau des Berichts nachziehen

    def _put_entry(self, e: tk.Entry, at: int, old: str, new: str):
        now = e.get()
        if now[at:at + len(old)] != old:
            return
        self._wipe(e)
        start = _units(now[:at])
        e.delete(start, start + _units(old))
        e.insert(start, new)

    def remember(self, word: str):
        app = self.app
        app.cfg["spell_words"] = sorted({*(app.cfg.get("spell_words") or []), word}, key=str.casefold)
        app.save_cfg()
        self.words.remember(word)
        self.forget()
        app.var_info.set(f"„{word}“ ist gemerkt und wird nicht mehr unterstrichen.")
