"""Aufgeräumte Oberfläche (flow.py): Nichts ist verschwunden, nichts abgeschnitten. Start: python -m unittest discover tests"""
import sys
import time
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import flow  # noqa: E402
import lang  # noqa: E402
import areas  # noqa: E402
import look  # noqa: E402
import tips  # noqa: E402
from appcase import AppCase  # noqa: E402

# Alle Knöpfe und Haken des Hauptfensters in 1.101.0, vor dem Aufräumen
STARTS = ("📋 Nachricht 1 (", "▶ Schritt 1/")                  # der Rest hängt vom Fall ab
BEFORE = [
    "Alle zeigen",
    "Andere Datei …",
    "Anderen Spielstand wählen …",
    "Ansehen",
    "Anzeigen",
    "Aus Fehlersuche",
    "Beschreibung fehlt",
    "Beta",
    "CSV",
    "CSV-Export",
    "DE fehlt",
    "Datei-Fehler",
    "Dateien …",
    "Doppelt",
    "Fall öffnen",
    "Fehlt EN + DE",
    "Fehlversuche kurz erwähnen",
    "Gegenprüfung durch zweiten Durchgang",
    "Herausnehmen",
    "In den Bericht:",
    "In die Felder laden",
    "Laden",
    "Langer Bericht: kurzer Beitrag, Rest als Datei",
    "Leeren",
    "Lösung in der Testmod getestet",
    "Markierte als Textkorrektur speichern",
    "Mehr Funktionen …",
    "Neuester",
    "Nur mit Skriptstelle",
    "Nur neue",
    "Original aus STNH laden",
    "Platzhaltertext",
    "Problem und Ursache als Kasten",
    "Schreibweise",
    "Testmod einrichten",
    "Textkorrektur speichern",
    "Unübersetzt",
    "Protokoll",
    "Verweis ins Leere",
    "Weiter ▶",
    "Wählen …",
    "auch Nebensächliches",
    "auch Reste aus Vanilla",
    "error.log anhängen:",
    "game.log-Auszug",
    "nur diese",
    "nur fehlende / unübersetzte",
    "nur was meine Fälle oder die Testmod betrifft",
    "Öffentliche Fassung (Steam-Workshop)",
    "✎ Bearbeiten",
    "✎ Kopie anlegen und bearbeiten",
    "Σ Aus dem ganzen Fall …",
    "„Fehlt EN + DE“ nur mit Beleg",
    "→ Bugreport",
    "→ Bugreport (getestete Lösung)",
    "→ Fall anlegen",
    "→ Sammelbericht",
    "↗",
    "↗ Beitrag",
    "↗ Forum",
    "↗ stnh_bugs_forum in Discord öffnen",
    "↶ Deutsch zurück",
    "↺ Original",
    "↺ ungetestet",
    "↺ von vorn",
    "↻",
    "⇦ Aus Fehlersuche übernehmen",
    "⌨ Mit Taste F8",
    "⏹ Abbrechen",
    "ⓘ",
    "▶",
    "▶  Auswerten",
    "▶  Prüfen",
    "▶  Scannen",
    "▶ A mit B vergleichen",
    "▾ Vorschau",
    "▾ Weniger Felder",
    "◀",
    "◀ Zurück",
    "☁  Mit Claude analysieren",
    "☁ Fragen",
    "⚖ Vorsortieren …",
    "⚙ Einstellungen",
    "✅ Testplan",
    "✓ funktioniert",
    "✓ im Spiel geprüft",
    "✕",
    "✗ funktioniert nicht",
    "⤢ Großes Fenster",
    "⧉",
    "⧉ Zusammenlegen …",
    "＋ In die Sammlung",
    "＋ Neuer Bericht",
    "＋ Neuer Fall",
    "🌐 Felder ins Englische (lokal)",
    "🌐 Sprachlücken …",
    "🌐 Wiki",
    "🏷 Tags …",
    "🏷 Ändern …",
    "👁 Bild lesen",
    "👁 Vorschau",
    "💡 Aus diesem Fall …",
    "💡 Kein Fehler? Neuer Vorschlag",
    "💡 Neuer Vorschlag",
    "💬 Kommentar übersetzen",
    "💾 Spielstände auswerten …",
    "📂 Debug",
    "📊 Benchmarks",
    "📋",
    "📋 Bild aus Zwischenablage",
    "📋 Kopieren",
    "📋 Prompt kopieren",
    "📦  Paket-Ordner erstellen und öffnen",
    "🔁 Bitte nachtesten?",
    "🔁 Ähnliche Fehler suchen",
    "🔎  Im Mod suchen",
    "🔎  Suchen",
    "🔬 MIDAS – Großprüfung …",
    "🖥  Lokal analysieren",
    "🖥 Lokal übersetzen",
    "🖼 Bilder prüfen",
    "🖼 Datei …",
    "🗑 Verwerfen"
]


class Rows(AppCase):
    def row(self, width):
        w = tk.Toplevel(self.app)
        w.geometry(f"{width}x200")
        fr = ttk.Frame(w)
        fr.pack(fill="x")
        return w, fr

    def settle(self, w):
        for _ in range(4):
            w.update()

    def test_a_full_row_breaks_and_comes_back(self):
        w, fr = self.row(1200)
        label, box = ttk.Label(fr, text="Suche:"), ttk.Entry(fr, width=30)
        buttons = [ttk.Button(fr, text=f"Ein langer Knopf {n}") for n in range(4)]
        label.pack(side="left")
        box.pack(side="left", padx=4)
        for b in buttons[:3]:
            b.pack(side="left")
        buttons[3].pack(side="right")
        flow.Wrap(fr)
        self.settle(w)
        before = [(x.winfo_x(), x.winfo_y(), x.winfo_width()) for x in (label, box, *buttons)]
        self.assertEqual({x.winfo_manager() for x in buttons}, {"pack"})                       # genug Platz: unberührt
        w.geometry("330x200")
        self.settle(w)
        self.assertTrue(all(x.winfo_x() >= 0 and x.winfo_x() + x.winfo_width() <= fr.winfo_width() and x.winfo_y() + x.winfo_height() <= fr.winfo_height() for x in (label, box, *buttons)))
        self.assertLess(abs((label.winfo_y() + label.winfo_height() / 2) - (box.winfo_y() + box.winfo_height() / 2)), 3)      # Beschriftung bleibt bei ihrem Feld
        self.assertGreater(len({x.winfo_y() for x in buttons}), 1)
        w.geometry("1200x200")
        self.settle(w)
        self.assertEqual([(x.winfo_x(), x.winfo_y(), x.winfo_width()) for x in (label, box, *buttons)], before)

    def test_something_new_in_a_broken_row(self):
        w, fr = self.row(200)
        a, b, c = (ttk.Button(fr, text=f"Ein langer Knopf {n}") for n in range(3))
        a.pack(side="left")
        b.pack(side="left")
        flow.Wrap(fr)
        self.settle(w)
        flow.free(fr)
        c.pack(side="left")
        a.pack_forget()
        self.settle(w)
        self.assertEqual((bool(a.winfo_ismapped()), bool(b.winfo_ismapped()), bool(c.winfo_ismapped())), (False, True, True))
        self.assertNotEqual(b.winfo_y(), c.winfo_y())


class NeverEnding(AppCase):
    """Zwei Teile, die sich gegenseitig ändern, dürfen das Fenster nicht anhalten."""

    def test_two_parts_that_never_agree(self):
        w = tk.Toplevel(self.app)
        w.geometry("300x200")
        fr = ttk.Frame(w)
        fr.pack(fill="x")
        for n in range(2):
            ttk.Button(fr, text=f"Knopf {n}").pack(side="left")
        wrap, runs = flow.Wrap(fr), []

        def layout():
            wrap._job = None
            runs.append(1)
            wrap.later()                                     # als hätte sich schon wieder etwas geändert
        wrap.layout = layout
        self.addCleanup(setattr, wrap, "later", lambda: None)
        wrap.later()
        w.update_idletasks()                                 # käme ohne die Bremse nie zurück
        self.assertLessEqual(len(runs), flow.Calm.MOST + 2)

    def test_language_and_form_before_the_search_was_ever_seen(self):
        app, runs = self.app, []
        real = flow.Wrap.layout
        with mock.patch.object(flow.Wrap, "layout", lambda s: (runs.append(s), real(s))):
            app.set_mode("anfaenger")
            app.deiconify()
            app.update()
            for change in (lambda: app.set_language("en"), lambda: app.set_theme(form=look.ROUND), lambda: app.set_theme(form=look.CLASSIC), lambda: app.set_language("de")):
                change()
                end = time.time() + 0.5
                while time.time() < end:
                    app.update()
                    time.sleep(0.01)
                runs.clear()
                end = time.time() + 0.5
                while time.time() < end:
                    app.update()
                    time.sleep(0.01)
                self.assertEqual(len(runs), 0)               # es ist Ruhe eingekehrt
                hint = tips.Tip(next(w for w in app._widgets(app) if isinstance(w, ttk.Button) and w.winfo_viewable()), "Hinweis")
                hint.show()
                self.assertTrue(hint.win.winfo_exists())
                hint.hide()


    def test_rows_that_were_hidden_while_everything_changed(self):
        """Wie ein Rollbereich auf einem verdeckten Reiter."""
        w = tk.Toplevel(self.app)
        w.geometry("260x300")
        book = ttk.Notebook(w)
        book.pack(fill="both", expand=True)
        page = ttk.Frame(book)
        book.add(page, text="a")
        book.add(ttk.Frame(book), text="b")
        roll = flow.Scroll(page)
        roll.pack(fill="both", expand=True)
        fr = ttk.Frame(roll.body)
        fr.pack(fill="x")
        buttons = [ttk.Button(fr, text=f"Kurz {n}") for n in range(3)]
        for b in buttons:
            b.pack(side="left")
        flow.Wrap(fr)

        def settle():
            end = time.time() + 0.4
            while time.time() < end:
                w.update()
                time.sleep(0.01)
        settle()
        book.select(1)
        settle()
        for b in buttons:
            b.configure(text="Ein ziemlich langer Knopf")
        flow.renew(w)
        settle()
        book.select(0)
        settle()
        self.assertEqual(len({b.winfo_y() for b in buttons}), 3)
        self.assertTrue(all(b.winfo_width() >= b.winfo_reqwidth() and b.winfo_y() + b.winfo_height() <= fr.winfo_height() for b in buttons))


class Stack(AppCase):
    def test_only_what_grows_gives_way(self):
        w = tk.Toplevel(self.app)
        w.geometry("300x400")
        box = ttk.Frame(w)
        box.pack(fill="both", expand=True)
        a, lst, b = ttk.Button(box, text="oben"), tk.Listbox(box, height=10), ttk.Button(box, text="unten")
        a.pack(anchor="w")
        lst.pack(fill="both", expand=True)
        b.pack(fill="x", pady=(6, 0))
        flow.stack(box, 20)
        for size in ("300x400", "300x110"):
            w.geometry(size)
            for _ in range(4):
                w.update()
            self.assertEqual((a.winfo_height(), b.winfo_height()), (a.winfo_reqheight(), b.winfo_reqheight()), size)
            self.assertLessEqual(b.winfo_y() + b.winfo_height(), box.winfo_height())
            self.assertGreaterEqual(lst.winfo_height(), 20)
        self.assertLess(lst.winfo_height(), lst.winfo_reqheight())


class Scroll(AppCase):
    def test_only_when_it_does_not_fit(self):
        w = tk.Toplevel(self.app)
        s = flow.Scroll(w)
        s.pack(fill="both", expand=True)
        rows = [ttk.Entry(s.body) for _ in range(12)]
        for x in rows:
            x.pack(fill="x")

        def size(g):
            w.geometry(g)
            for _ in range(5):
                w.update()
        size("300x900")
        self.assertFalse(s.scrolls())
        self.assertEqual(s.body.winfo_height(), s.canvas.winfo_height())
        size("300x120")
        self.assertTrue(s.scrolls())
        self.assertGreaterEqual(s.body.winfo_height(), s.body.winfo_reqheight())
        size("300x900")
        more = [ttk.Entry(s.body) for _ in range(60)]        # wächst, während das Fenster gleich bleibt
        for x in more:
            x.pack(fill="x")
        size("300x900")
        self.assertTrue(s.scrolls())
        self.assertGreaterEqual(s.body.winfo_height(), s.body.winfo_reqheight())
        self.assertTrue(more[-1].winfo_ismapped())
        for x in more:
            x.destroy()
        size("300x120")
        s._focus(mock.Mock(widget=rows[-1]))
        w.update()
        self.assertLessEqual(rows[-1].winfo_rooty() + rows[-1].winfo_height(), s.canvas.winfo_rooty() + s.canvas.winfo_height() + 1)
        size("300x900")
        self.assertFalse(s.scrolls())


class InTheTool(AppCase):
    def names(self):
        out = set()
        for w in self.app._widgets(self.app):
            if isinstance(w, (ttk.Button, ttk.Checkbutton)):
                out.add(str(lang._shown.get(w, w.cget("text"))))
        return out

    def test_every_button_is_still_there(self):
        names = self.names()
        names |= {i.name for a in areas.AREAS for i in a.items}                  # Testplan und Partien stehen seit 1.316 als Eintrag bei den Bereichen
        names |= {p[0]() if callable(p[0]) else p[0] for p in self.app.case_bar.parts if p}      # seit 1.320 unter „Mehr“
        self.assertEqual([x for x in BEFORE if x not in names], [])
        self.assertEqual([x for x in STARTS if not any(n.startswith(x) for n in names)], [])

    @staticmethod
    def up(w, top):
        """Von w bis unter top. Ist davon etwas mit Absicht ausgeblendet, fehlt kein Platz."""
        while w is not top:
            yield w
            w = w.master

    def tight(self):
        bad = []
        for w in self.app._widgets(self.app):
            if not isinstance(w, (ttk.Button, ttk.Label, ttk.Checkbutton, ttk.Entry)) or w.winfo_toplevel() is not self.app:
                continue
            p = w.nametowidget(w.winfo_parent())
            if not w.winfo_viewable():                       # ganz ohne Platz zeigt Tk es gar nicht erst
                top = w
                while top.master is not None and not top.master.winfo_viewable():
                    top = top.master                         # vielleicht fehlt schon die ganze Zeile
                if top.winfo_manager() in ("pack", "grid") and all(x.winfo_manager() for x in self.up(w, top)) and ("ohne Platz", str(top)[-40:]) not in bad:
                    bad.append(("ohne Platz", str(top)[-40:]))
                continue
            if isinstance(p, ttk.Entry) or isinstance(w, ttk.Label) and not str(w.cget("text")).strip():      # Platzhalter in Feldern, leere Zeilen
                continue
            need = 60 if isinstance(w, ttk.Entry) else w.winfo_reqwidth()
            if w.winfo_x() < 0 or w.winfo_x() + w.winfo_width() > p.winfo_width() + 1 or w.winfo_width() < need - 2 or w.winfo_height() < w.winfo_reqheight() - 2:
                bad.append((str(w.cget("text"))[:40] if "text" in w.keys() else type(w).__name__, str(w)[-40:],
                            f"{w.winfo_width()} x {w.winfo_height()}, nötig {w.winfo_reqwidth()} x {w.winfo_reqheight()}, Rahmen {p.winfo_width()} x {p.winfo_height()}"))
        return bad

    def test_nothing_is_cut_off_in_the_smallest_window(self):
        app = self.app
        app.deiconify()
        app._on_engines((["qwen3.8:27b"], True))
        for form, code in ((look.ROUND, "de"), (look.CLASSIC, "fi")):
            app.set_language(code)
            app.set_theme(form=form)
            app.geometry("{}x{}".format(*app.minsize()))
            for tab in app.main.tabs():
                app.main.select(tab)
                end = time.time() + 2                        # Umbrechen ändert Höhen, danach ordnet sich der Rest neu
                app.update()
                while self.tight() and time.time() < end:
                    app.update()
                    time.sleep(0.02)
                with self.subTest(form=form, code=code, tab=app.main.tab(tab, "text")):       # alle Reiter ansehen, nicht nur bis zum ersten Fund
                    waits = [str(w.row)[-40:] for w in flow.Hidden.of(app).rows if w.row.winfo_viewable()]
                    self.assertEqual((self.tight(), waits), ([], []))
        app.set_language("de")

    def test_the_main_window_comes_to_rest(self):
        """Mit seiner eigenen Größe, ohne dass jemand eine vorgibt: Eine Reihe mit einem gewöhnlich gepackten Rest rechnete einmal ohne Ende."""
        app, real, calls = self.app, flow.Wrap.layout, []
        app.deiconify()
        with mock.patch.object(flow.Wrap, "layout", lambda s: (calls.append(1), real(s))[1]):
            for page in app.main.tabs():
                app.main.select(page)
                end = time.time() + .5
                while time.time() < end:
                    app.tk.dooneevent(2)
                calls.clear()
                end = time.time() + .3
                while time.time() < end:
                    app.tk.dooneevent(2)
                self.assertLess(len(calls), 40, page)

    def test_a_wrapping_line_never_goes_round_in_circles(self):
        """Bis 1.193.0 stand MIDAS bei bestimmten Breiten still: ein- und zweizeilig im Wechsel, ohne Ende."""
        win = tk.Toplevel(self.app)
        row = ttk.Frame(win)
        row.pack(fill="x")
        ttk.Button(row, text="Trefferquote …").pack(side="right")
        rate = ttk.Frame(row)
        rate.pack(side="left", fill="x", expand=True)
        line = ttk.Frame(rate)
        line.pack(fill="x")
        ttk.Button(line, text="1 Verdachtsfall wartet auf ein Urteil").pack(side="right", padx=(8, 0))
        text = self.app._wrapped(ttk.Label(line, text="Ohne KI gefundene Verdachtsfälle: 0 von 0 geprüften Funden bestätigt, 1 offen."))
        text.pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Rat im Spielstand …").pack(side="right")      # bekommt seinen Platz zuletzt, das war der Auslöser
        self.app.update()
        one = self.app.tk.dooneevent                         # 2 = nicht warten, wie update()
        text.configure(wraplength=2000)
        self.app.update_idletasks()
        need = row.winfo_reqwidth()                          # so breit müsste das Fenster für eine Zeile sein. Knapp darunter lief es im Kreis
        for wide in range(need - 6, need + 2):
            win.geometry(f"{wide}x200")
            self.app.update()
            for steps in range(20):                          # zwei Umbrüche kurz nacheinander: Der zweite kommt, bevor der erste überall angekommen ist
                room = text.winfo_width() - 4
                text.configure(wraplength=room + 4)
                for _ in range(steps):
                    one(2)
                text.configure(wraplength=room - 4)
                end = time.time() + 2
                while one(2):
                    self.assertLess(time.time(), end, (wide - need, steps))
        win.destroy()

    def test_cancel_only_while_something_runs(self):
        app = self.app
        app.deiconify()
        app.update()
        self.assertFalse(app.btn_cancel.winfo_ismapped() or app.progress.winfo_ismapped())
        for _ in range(2):
            app._set_busy(True, "Läuft")
            app.update()
            self.assertTrue(app.btn_cancel.winfo_ismapped() and app.progress.winfo_ismapped())
            self.assertEqual(str(app.btn_cancel.cget("state")), "normal")
            self.assertLess(app.btn_cancel.winfo_x(), 40)                                      # ganz links, sofort zu finden
            app._set_busy(False)
            app.update()
            self.assertFalse(app.btn_cancel.winfo_ismapped())
            self.assertTrue(app.lbl_mod.winfo_ismapped() or app.header.find_withtag("mod"))

    def test_bar_for_selected_rows_does_not_move_the_table(self):
        app, page = self.app, self.app.cases_page
        app.CASES.mkdir(exist_ok=True)
        for n in range(3):
            (app.CASES / f"2026-12-1{n}_120000.json").write_text('{"when": "2026-12-10 12:00", "title": "t", "desc": "x", "status": "Entwurf"}', encoding="utf-8")
        app.deiconify()
        app.main.select(app.page_cases)
        app.refresh_cases()
        page.fill()
        for _ in range(3):
            app.update()
        at = page.tree.winfo_rooty()
        self.assertFalse(page.cmb_set.winfo_ismapped())
        self.assertTrue(page.bar.hint.winfo_ismapped())
        page.tree.selection_set(page.tree.get_children()[:2])
        app.update()
        self.assertTrue(all(w.winfo_ismapped() for w in (page.cmb_set, page.btn_many_local, page.btn_many_claude, page.btn_triage, page.btn_merge, page.cmb_model, page.cmb_review)))
        self.assertEqual((page.tree.winfo_rooty(), page.var_marked.get()), (at, "2 markiert"))
        page.tree.selection_set(())
        app.update()
        self.assertEqual((page.tree.winfo_rooty(), bool(page.cmb_set.winfo_ismapped())), (at, False))


if __name__ == "__main__":
    unittest.main()
