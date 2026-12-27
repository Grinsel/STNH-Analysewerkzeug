"""Tabellen sortieren und anspringen (tables.py), Suche in Texten (textfind.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import tkinter as tk
import unittest
import unittest.mock
from pathlib import Path
from types import SimpleNamespace
from tkinter import ttk

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import audit  # noqa: E402
import look  # noqa: E402
import similar  # noqa: E402
import tablefilter  # noqa: E402
import tables  # noqa: E402
import textfind  # noqa: E402
from appcase import AppCase  # noqa: E402


class Values(unittest.TestCase):
    def order(self, *cells):
        return sorted(cells, key=tables.value)

    def test_by_value_not_by_text(self):
        self.assertEqual(self.order("100", "9", "12"), ["9", "12", "100"])
        self.assertEqual(self.order("01.02.2026", "24.12.2025", "24.12.2025 10:00"), ["24.12.2025", "24.12.2025 10:00", "01.02.2026"])
        self.assertEqual(self.order("2 MB", "900 KB", "1,5 MB"), ["900 KB", "1,5 MB", "2 MB"])
        self.assertEqual(self.order("a.txt : 10", "a.txt : 9", "B.txt : 1"), ["a.txt : 9", "a.txt : 10", "B.txt : 1"])
        self.assertEqual(self.order("Zebra", "ähnlich", "Apfel"), ["ähnlich", "Apfel", "Zebra"])

    def test_cells_with_only_a_sign(self):
        self.assertEqual(self.order("☐", "☑", "☐", "☑"), ["☑", "☑", "☐", "☐"])
        self.assertEqual(self.order("✗", "✓"), ["✓", "✗"])
        self.assertEqual(self.order("⚠ zweitens", "erstens"), ["erstens", "⚠ zweitens"])      # vor einem Wort zählt das Zeichen weiter nicht

    def test_three_clicks(self):
        self.assertEqual(tables.turn("a", None), ("a", False))
        self.assertEqual(tables.turn("a", ("a", False)), ("a", True))
        self.assertIsNone(tables.turn("a", ("a", True)))
        home = ("day", True)
        self.assertEqual([tables.turn("x", home, home), tables.turn("x", ("x", False), home), tables.turn("x", ("x", True), home)], [("x", False), ("x", True), home])
        self.assertEqual([tables.turn("day", home, home), tables.turn("day", ("day", False), home)], [("day", False), home])


class InTheTool(AppCase):
    def tree(self, rows):
        t = self.app._tree(ttk.Frame(self.app), (("name", "Titel", 100, True), ("n", "Texte", 50, False)))
        for i, r in enumerate(rows):
            t.insert("", "end", iid=str(i), values=r)
        return t

    def test_ctrl_a_marks_every_visible_row(self):
        t = self.tree([("a", 1), ("b", 2), ("c", 3)])
        inner = [t.insert("1", "end", values=("b1", 0)), t.insert("1", "end", values=("b2", 0))]
        self.assertEqual(t.table.mark_all(), "break")
        self.assertEqual(t.selection(), ("0", "1", "2"))
        t.item("1", open=True)
        t.table.mark_all()
        self.assertEqual(set(t.selection()), {"0", "1", "2", *inner})
        t.selection_set("0")
        t.configure(selectmode="browse")                    # hier gibt es nur eine Zeile
        self.assertIsNone(t.table.mark_all())
        self.assertEqual(t.selection(), ("0",))
        self.assertTrue(t.bind("<Control-a>") and t.bind("<Control-A>"))

    def test_ctrl_a_in_the_whole_window_but_not_in_text_fields(self):
        w = tk.Toplevel(self.app)
        t = self.app._tree(w, (("name", "Titel", 100, True),))
        rows = tuple(t.insert("", "end", values=(x,)) for x in "ab")
        text, entry, box, button = tk.Text(w), ttk.Entry(w), ttk.Combobox(w, state="readonly"), ttk.Button(w)
        pressed = tables.mark_from_anywhere(w, t)            # ohne echte Taste: Dafür müsste der Test den Fokus an sich reißen
        for x in (text, entry):
            self.assertIsNone(pressed(SimpleNamespace(widget=x)))
            self.assertEqual(t.selection(), ())
        for x in (box, button, w):
            t.selection_set(())
            self.assertEqual(pressed(SimpleNamespace(widget=x)), "break")
            self.assertEqual(t.selection(), rows)
        self.assertTrue(w.bind("<Control-a>"))

    def names(self, t, parent=""):
        return [t.set(i, t["columns"][0]) for i in t.get_children(parent)]

    def head(self, t, col):
        return str(t.tk.call(t._w, "heading", col, "-text"))

    def test_click_sorts_and_third_click_restores(self):
        t = self.tree([("th_b", 9), ("Abc", 100), ("", 1), ("th_a", 12)])
        t.selection_set("0")
        t.table.click("n")
        self.assertEqual((self.names(t), self.head(t, "n")), (["", "th_b", "th_a", "Abc"], "Texte ▲"))
        t.table.click("n")
        self.assertEqual((self.names(t), self.head(t, "n")), (["Abc", "th_a", "th_b", ""], "Texte ▼"))
        t.table.click("n")
        self.assertEqual((self.names(t), self.head(t, "n")), (["th_b", "Abc", "", "th_a"], "Texte"))
        for want in (["Abc", "th_a", "th_b", ""], ["th_b", "th_a", "Abc", ""]):              # Leeres immer am Ende
            t.table.click("name")
            self.assertEqual(self.names(t), want)
        self.assertEqual(t.selection(), ("0",))

    def test_second_column_with_shift(self):
        t = self.tree([("b", 2), ("a", 1), ("c", 1), ("a", 2), ("", 1)])
        rows = lambda: [(t.set(i, "name"), t.set(i, "n")) for i in t.get_children()]

        def shift(col):
            t.table.click(col, more=True)
        t.table.click("n")
        shift("name")
        self.assertEqual((rows(), self.head(t, "n"), self.head(t, "name")), ([("a", "1"), ("c", "1"), ("", "1"), ("a", "2"), ("b", "2")], "Texte ▲1", "Titel ▲2"))
        shift("name")
        self.assertEqual((rows(), self.head(t, "name")), ([("c", "1"), ("a", "1"), ("", "1"), ("b", "2"), ("a", "2")], "Titel ▼2"))
        shift("n")                                          # die erste dreht sich, die zweite bleibt
        self.assertEqual((rows()[0], self.head(t, "n")), (("b", "2"), "Texte ▼1"))
        t.insert("", "end", iid="neu", values=("z", 2))
        self.app.update()
        self.assertEqual(rows()[0], ("z", "2"))              # auch nach dem Nachfüllen
        shift("name")
        self.assertEqual((self.head(t, "n"), self.head(t, "name")), ("Texte ▼", "Titel"))     # beim dritten Mal fällt sie weg
        shift("name")
        t.table.click("name")                               # ein normaler Klick sortiert nur nach dieser Spalte
        self.assertEqual((t.table.keys, self.head(t, "n")), ([("name", False)], "Texte"))

    def test_order_of_more_columns(self):
        more = tables.turn_more
        self.assertEqual(more([("a", False)], "a"), [("a", True)])
        self.assertEqual(more([("a", True)], "a"), [("a", False)])                            # allein fällt sie nicht weg
        self.assertEqual(more([("a", True), ("b", True)], "a"), [("b", True)])
        self.assertEqual(more([("a", False), ("b", False), ("c", False)], "d"), [("a", False), ("b", False), ("d", False)])

    def test_pages_with_their_own_order(self):
        app, page = self.app, self.app.cases_page
        ids = []
        for title, status in (("b", "gemeldet"), ("a", "Entwurf"), ("a", "gemeldet")):
            app.new_case()
            app.txt_desc.insert("1.0", title)
            app.report_page.vars["title"].set(title)
            app.save_case()
            app.report_page.set_status(status)
            ids.append(app.case_id())
        page.sort_by("title")
        page.sort_by("status", True)
        self.assertEqual(list(page.tree.get_children()), [ids[1], ids[2], ids[0]])
        page.sort_by("status", True)
        self.assertEqual((list(page.tree.get_children()), self.head(page.tree, "status")), ([ids[2], ids[1], ids[0]], "Status ▼2"))
        app.tree.table.click("key", more=True)
        app.tree.table.click("ort", more=True)
        self.assertEqual(app.tree.table.keys, [("key", False), ("ort", False)])

    def test_a_real_click_on_the_heading(self):
        w = tk.Toplevel(self.app)
        w.geometry("400x200")
        t = self.app._tree(w, (("name", "Titel", 200, True), ("n", "Texte", 100, False)))
        t.insert("", "end", values=("a", 1))
        w.update()
        t.wide.layout()                                     # sonst stehen die Spalten noch nicht an ihrem Platz
        w.update()
        y = next(y for y in range(30) if t.identify_region(20, y) == "heading")
        for x, state in ((20, 0), (t.winfo_width() - 30, 1)):
            for kind in ("<ButtonPress-1>", "<ButtonRelease-1>"):
                t.event_generate(kind, x=x, y=y + 3, state=state)
            end = time.time() + 5                           # Tk sortiert erst kurz danach
            while not any(c == ("n" if state else "name") for c, _ in t.table.keys) and time.time() < end:
                w.update()
        self.assertEqual(t.table.keys, [("name", False), ("n", False)])
        t.event_generate("<ButtonPress-1>", x=20, y=y + 3)
        t.event_generate("<ButtonRelease-1>", x=20, y=y + 3)
        end = time.time() + 5
        while len(t.table.keys) > 1 and time.time() < end:
            w.update()
        self.assertEqual(len(t.table.keys), 1)
        self.assertIn("Umschalt + Klick", tables.Table.HINT)
        with unittest.mock.patch.object(tables.tips.HeadTip, "show") as show:                 # erst nach kurzem Warten über der Kopfzeile
            t.event_generate("<Motion>", x=20, y=y + 3)
            end = time.time() + 5
            while not show.called and time.time() < end:
                w.update()
            self.assertTrue(show.called)

    def test_refilled_list_stays_sorted(self):
        t = self.tree([("b", 1), ("a", 2)])
        t.table.click("name")
        t.delete(*t.get_children())
        for i, r in enumerate((("z", 1), ("c", 2), ("m", 3))):
            t.insert("", "end", iid=str(i), values=r)
        self.app.update()
        self.assertEqual(self.names(t), ["c", "m", "z"])
        t.table.click("name"), t.table.click("name")
        self.assertEqual(self.names(t), ["z", "c", "m"])

    def test_every_list_sorts(self):
        app = self.app
        for t in (app.tree, app.bug_tree, app.text_page.tree, app.testmod_page.tree, app.log_page.tree, app.audit_page.tree, app.cases_page.tree, app.news_page.tree):
            for col in t.table.cols:
                with self.subTest(tree=str(t), col=col):
                    self.assertTrue(str(t.heading(col, "command")))
                    t.table.click(col)
                    self.assertRegex(self.head(t, col), "[▲▼]$")
        self.assertFalse(str(app.deps_page.tree.heading("#0", "command")))                  # dort zeigt die Reihenfolge die Verschachtelung

    def test_groups_keep_their_place(self):
        page = self.app.audit_page
        page.issues = [audit.Issue(k, audit.SURE, n, "events/a.txt", line, 1, "") for k, n, line in
                       ((audit.KINDS[0], "b", 10), (audit.KINDS[0], "a", 9), (audit.KINDS[1], "d", 1), (audit.KINDS[1], "c", 2))]
        page.visible = lambda new=None: page.issues
        page.fill()
        t = page.tree
        groups = t.get_children()
        t.table.click("#0")
        self.assertEqual((t.get_children(), [[t.item(i, "text") for i in t.get_children(g)] for g in groups]), (groups, [["a", "b"], ["c", "d"]]))
        t.table.click("ort"), t.table.click("ort")
        self.assertEqual([[t.item(i, "text") for i in t.get_children(g)] for g in groups], [["b", "a"], ["c", "d"]])

    def test_cases_page_shows_arrow_and_returns_to_newest_first(self):
        page = self.app.cases_page
        self.assertEqual(self.head(page.tree, "day"), "Angelegt ▼")
        for want in ("Titel ▲", "Titel ▼", "Titel"):
            page.tree.table.click("title")
            self.assertEqual(self.head(page.tree, "title"), want)
        self.assertEqual((page.tree.table.now, self.head(page.tree, "day")), (("day", True), "Angelegt ▼"))
        self.app.set_language("en")
        try:
            self.assertRegex(self.head(page.tree, "day"), r"^Created.* ▼$")
        finally:
            self.app.set_language("de")

    def test_typing_jumps(self):
        t = self.tree([("Zeta", 1), ("th_b", 2), ("Theta", 3), ("  ✗ Tau", 4)])
        self.assertTrue(t.table.jump("t"))
        self.assertEqual(t.selection(), ("1",))
        t.table.jump("tt")
        self.assertEqual(t.selection(), ("2",))                                              # derselbe Buchstabe: weiter
        t.table.jump("tt"), t.table.jump("tt")
        self.assertEqual(t.selection(), ("1",))
        t.table.jump("TA")
        self.assertEqual(t.selection(), ("3",))
        self.assertFalse(t.table.jump("x"))
        self.assertEqual(t.selection(), ("3",))
        t.table.click("n")
        t.table.jump("3")
        self.assertEqual(t.selection(), ("2",))                                              # springt in der sortierten Spalte
        t.table.jump("z")
        self.assertEqual(t.selection(), ("0",))                                              # dort nichts: in der Hauptspalte

    def test_quick_letters_count_together(self):
        t = self.tree([("ta", 1), ("th_x", 2)])
        for c in "th_":
            t.table.key(SimpleNamespace(char=c, state=0))
        self.assertEqual((t.selection(), t.table._buffer), (("1",), "th_"))
        self.assertIsNone(t.table.key(SimpleNamespace(char="\r", state=0)))
        self.assertIsNone(t.table.key(SimpleNamespace(char="a", state=4)))                   # Strg + A bleibt frei

    def test_search_in_similar(self):
        win = similar.Window(self.app)
        g = lambda name: similar.Group([name], [similar.Place(f"{name}.1", "Text", "a.yml:1", [name], "", 0)])
        win.groups = [g("alpha"), g("beta_x")]
        win.fill()
        win.var_search.set("BETA")
        self.assertEqual(win.tree.get_children(), ("1",))
        win.pick_all()
        self.assertEqual([x.names[0] for x in win.chosen()], ["beta_x"])
        win.var_search.set("")
        self.assertEqual((len(win.tree.get_children()), win.tree.selection()), (2, ("1",)))

    # ---------- Strg + F ----------
    def test_find_in_text(self):
        t = self.app.txt_bug_ctx
        self.app._set_text(t, "eins Weitere Stellen\nzwei\n🔍 weitere stellen und noch einmal WEITERE\n")
        t.mark_set("insert", "2.0")
        bar = textfind.open_bar(self.app, t)
        bar.var.set("weitere")
        self.assertEqual((bar.lbl.cget("text"), len(t.tag_ranges("find")) // 2), ("2 von 3", 3))     # ab der Schreibmarke
        self.assertEqual(t.get(*t.tag_ranges("find_now")).lower(), "weitere")
        bar.go(1)
        bar.go(1)
        self.assertEqual(bar.lbl.cget("text"), "1 von 3")
        bar.go(-1)
        self.assertEqual((bar.lbl.cget("text"), t.get(*t.tag_ranges("find_now"))), ("3 von 3", "WEITERE"))
        bar.var.set("gibtesnicht")
        self.assertEqual(bar.lbl.cget("text"), "kein Treffer")
        before = t.get("1.0", "end")
        bar.close()
        self.assertEqual((t.tag_ranges("find"), t.get("1.0", "end")), ((), before))

    def test_places_behind_emojis_and_pictures(self):
        t = self.app.txt_bug_ctx
        self.app._set_text(t, "🔍 a🚀b Wort 🔍 WORT\nWort")
        t.picture = tk.PhotoImage(master=t, width=2, height=2)
        t.image_create("1.0", image=t.picture)
        self.assertEqual([t.get(*h) for h in textfind.matches(t, "wort")], ["Wort", "WORT", "Wort"])
        self.assertEqual([t.get(*h) for h in textfind.matches(t, "B w")], ["b W"])
        self.assertEqual([t.get(*h) for h in textfind.matches(t, "🔍")], ["🔍", "🔍"])
        self.assertEqual(textfind.matches(t, "a.b"), [])

    def test_text_may_change_while_the_bar_is_open(self):
        t = self.app.txt_bug_ai
        self.app._set_text(t, "a x a")
        bar = textfind.open_bar(self.app, t)
        bar.var.set("a")
        self.assertIs(textfind.open_bar(self.app, t), bar)
        self.app._set_text(t, "a a a a")
        bar.go(1)
        self.assertRegex(bar.lbl.cget("text"), "von 4$")

    def test_marked_word_is_taken_over(self):
        t = self.app.txt_bug_ctx
        self.app._set_text(t, "foo bar foo")
        t.tag_add("sel", "1.8", "1.11")
        bar = textfind.open_bar(self.app, t)
        self.assertEqual((bar.var.get(), bar.lbl.cget("text")), ("foo", "2 von 2"))


class Filters(AppCase):
    ROWS = (("alt", "Bug"), ("neu", "Event"), ("mitte", "Event"), ("ohne", ""))

    def tree(self):
        top = tk.Toplevel(self.app)
        t = self.app._tree(top, (("name", "Titel", 200, True), ("kind", "Art", 100, False)), picks=("kind",))
        self.refill(t)
        return t

    def refill(self, t):
        t.delete(*t.get_children())
        for i, r in enumerate(self.ROWS):
            t.insert("", "end", iid=str(i), values=r)
        self.app.update()

    def names(self, t):
        return [t.set(i, "name") for i in t.get_children()]

    def test_one_of_a_column_and_all_columns_together(self):
        row = {"a": ["x", "y"], "b": []}.get
        for want, fits in (({}, True), ({"a": {"y"}}, True), ({"a": {"z"}}, False), ({"a": {"x"}, "b": {""}}, True), ({"a": {"x"}, "b": {"q"}}, False), ({"a": set()}, False)):
            self.assertEqual(tablefilter.fits(row, want), fits, want)

    def test_filter_stays_when_the_list_is_filled_again(self):
        t = self.tree()
        t.table.click("name")
        self.assertEqual(t.table.counts("kind"), {"Bug": 1, "Event": 2, "": 1})
        t.selection_set("0", "1")
        t.table.pick("kind", {"Event"})
        self.assertEqual((self.names(t), t.selection()), (["mitte", "neu"], ("1",)))            # Ausgeblendetes ist nicht mehr markiert
        self.refill(t)
        self.assertEqual(self.names(t), ["mitte", "neu"])
        t.table.mark_all()
        self.assertEqual(set(t.selection()), {"1", "2"})
        self.assertEqual(t.table.rows(), ["0", "1", "2", "3"])
        self.assertTrue(t.table.bar.winfo_manager())
        t.table.pick("kind", set())
        self.assertEqual(self.names(t), [])
        self.assertIn("Kein Eintrag", " ".join(str(w.cget("text")) for w in t.table.bar.line.winfo_children()))
        self.refill(t)                                       # auch eine ganz ausgeblendete Liste lässt sich neu füllen
        t.table.clear()
        self.assertEqual((self.names(t), t.table.bar.winfo_manager()), (["alt", "mitte", "neu", "ohne"], ""))

    def test_window_with_ticks(self):
        t = self.tree()
        w = t.table.open_filter("kind")
        self.assertEqual(list(w.boxes), ["Bug", "Event", ""])
        w.every(False)
        w.boxes["Event"].set(True)
        w.changed()
        self.assertEqual((self.names(t), t.table.filters), (["neu", "mitte"], {"kind": {"Event"}}))
        w.every(True)
        self.assertEqual(t.table.filters, {})                # alles angekreuzt ist kein Filter
        w.destroy()

    def test_arrow_is_not_the_name(self):
        t = self.tree()
        t.master.master.geometry("500x200")
        self.app.update()
        t.wide.layout()
        self.app.update()
        y = next(y for y in range(40) if t.identify_region(20, y) == "heading") + 3
        right = next(x for x in range(300, 0, -1) if t.table.column_at(x) == "kind" and t.identify_region(x, y) == "heading") if t.table.column_at(300) == "kind" else int(t.column("name", "width")) + int(t.column("kind", "width")) - 8
        self.assertEqual((t.table.on_arrow(right, y), t.table.on_arrow(20, y)), ("kind", ""))
        self.assertIn("▾ Filtern …", [t.table.head_menu("kind").entrycget(0, "label")])
        self.assertEqual(t.table.menu().index("end"), 1)     # beide Spalten, auch ohne Maus

    def test_every_list_that_should(self):
        a = self.app
        for t, cols in ((a.cases_page.tree, 11), (a.tree, 3), (a.bug_tree, 1), (a.text_page.tree, 1), (a.news_page.tree, 4)):
            self.assertEqual(len(t.table.picks), cols)
            for c in t.table.picks:
                self.assertTrue(str(t.heading(c, "image")))
        self.assertEqual(a.deps_page.tree.table.picks, ())


class LikeExcel(AppCase):
    def tree(self, **kw):
        t = self.app._tree(tk.Toplevel(self.app), (("name", "Titel", 200, True), ("kind", "Art", 100, False), ("n", "Texte", 60, False)), name="probe", **kw)
        for i, r in enumerate((("=1+1", "Bug", -5), ("b\nc", "Event", 2), ("c", "Event", 3), ("d", "Bug", 4))):
            t.insert("", "end", iid=str(i), values=r)
        self.app.update()
        return t

    def test_no_cell_becomes_a_formula(self):
        self.assertEqual([tables.cell(x) for x in ("=1+1", "+x", "-x", "@x", "  =x", "-5,3", "+3", "a\tb\nc", "–", "")], ["'=1+1", "'+x", "'-x", "'@x", "'=x", "-5,3", "+3", "a b c", "–", ""])

    def test_copied_rows_with_headings(self):
        t = self.tree()
        t.table.click("name"), t.table.click("name")
        t.selection_set("0", "1")
        self.assertIsNone(t.table.copy_rows())
        self.assertEqual(self.app.clipboard_get(), "Titel\tArt\tTexte\nb c\tEvent\t2\n'=1+1\tBug\t-5")      # in der Reihenfolge der Anzeige
        t.table.hide("kind")
        t.table.copy_rows()
        self.assertEqual(self.app.clipboard_get().split("\n")[0], "Titel\tTexte")
        m = tables.new_menu(t)
        t.table.add_copy(m, "1", "kind")
        m.invoke(1)
        self.assertEqual(self.app.clipboard_get(), "Event")

    def test_hidden_columns_are_remembered(self):
        t = self.tree()
        t.table.hide("kind", "name")
        self.assertEqual((t.table.shown_cols(), t.table.hidden), (["name", "n"], ["kind"]))      # die Hauptspalte bleibt
        again = self.tree()
        self.assertEqual(again.table.shown_cols(), ["name", "n"])
        again.master.master.geometry("600x200")
        self.app.update()
        again.wide.layout()
        ticks = again.table.head_menu("n").ticks
        self.assertEqual([v.get() for v in ticks.vars], [True, False, True])
        ticks.invoke("end")
        self.assertEqual((again.table.shown_cols(), self.app.cfg["tables"]), (["name", "kind", "n"], {}))

    def test_columns_change_places(self):
        t = self.tree()
        t.master.master.geometry("600x200")
        self.app.update()
        t.wide.layout()
        self.app.update()
        y = next(y for y in range(40) if t.identify_region(20, y) == "heading") + 3
        kind = t.table.edges()[1] + 30
        ev = lambda x: SimpleNamespace(x=x, y=y, state=0)
        t.table._arrow(ev(kind))
        self.assertIsNone(t.table._drag(ev(kind + 2)))       # noch ein Klick, er sortiert
        self.assertIsNone(t.table._drop(ev(kind + 2)))
        t.table._arrow(ev(kind))
        self.assertEqual(t.table._drag(ev(10)), "break")
        self.assertTrue(t.table._mark.winfo_manager())
        self.assertEqual(t.table._drop(ev(10)), "break")
        self.assertEqual((t.table.shown_cols(), t.table.keys), (["kind", "name", "n"], []))
        self.assertEqual(self.tree().table.shown_cols(), ["kind", "name", "n"])               # gemerkt
        m = t.table.head_menu("kind")
        by = {m.entrycget(i, "label"): i for i in range(m.index("end") + 1) if m.type(i) != "separator"}
        self.assertEqual(str(m.entrycget(by["Nach links"], "state")), "disabled")
        m.invoke(by["Nach rechts"])
        self.assertEqual((t.table.shown_cols(), self.app.cfg["tables"]), (["name", "kind", "n"], {}))
        t.table.hide("kind")
        t.table.move("n", 0)
        t.table.hide()
        self.assertEqual(t.table.shown_cols(), ["n", "name", "kind"])                         # die ausgeblendete blieb bei ihrer Nachbarin
        t.table.standard()
        self.assertEqual(t.table.shown_cols(), ["name", "kind", "n"])

    def test_new_columns_find_their_place(self):
        self.assertEqual(tables.beside(["c", "a"], ["new", "a", "b", "c", "d"]), ["new", "c", "d", "a", "b"])

    def test_saved_as_a_file_for_excel(self):
        t = self.tree(picks=("kind",))
        t.table.pick("kind", {"Bug"})
        t.table.move("n", 0)
        file = self.app.CASES.parent / "x.csv"
        with unittest.mock.patch.object(tables.filedialog, "asksaveasfilename", return_value=str(file)):
            t.table.save_csv()
        self.assertEqual(file.read_bytes().decode("utf-8-sig"), "Texte;Titel;Art\r\n-5;'=1+1;Bug\r\n4;d;Bug\r\n")
        self.assertTrue(file.read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_filters_under_a_name(self):
        t = self.tree(picks=("kind",))
        t.table.pick("kind", {"Bug"})
        w = tablefilter.Name(t.table)
        w.var.set("Nur Bugs")
        w.save()
        again = self.tree(picks=("kind",))
        self.assertEqual((again.table.filters, again.table.saved()), ({}, {"Nur Bugs": {"kind": ["Bug"]}}))      # da, aber nicht von selbst an
        again.table.use_filter("Nur Bugs")
        self.assertEqual(len(again.get_children()), 2)
        again.table.clear()
        for i in ("0", "3"):
            again.set(i, "kind", "Event")
        again.table.use_filter("Nur Bugs")                   # den Wert gibt es nicht mehr
        self.assertEqual((len(again.get_children()), again.table.filters), (4, {}))
        self.assertIn("Bug", again.table.note)
        self.assertTrue(again.table.bar.winfo_manager())
        again.table.save_filter("Anders", "Nur Bugs")
        self.assertEqual(list(again.table.saved()), ["Anders"])
        again.table.drop_filter("Anders")
        self.assertEqual(self.app.cfg["tables"], {})

    def test_every_second_row_has_a_tone(self):
        t = self.tree(picks=("kind",))
        even = lambda: [i for i in t.get_children() if t.tag_has("even", i)]
        self.assertEqual(even(), ["1", "3"])
        t.table.click("n"), t.table.click("n")
        self.app.update()
        self.assertEqual(even(), ["2", "0"])
        t.table.pick("kind", {"Event"})
        self.app.update()
        self.assertEqual(even(), ["1"])                      # auch nach dem Filtern jede zweite
        t.tag_configure("red", background="#aa0000")
        t.item("1", tags=("red",))
        self.app.update()
        self.assertEqual(even(), [])                         # wer eine eigene Farbe hat, behält sie

    def test_tone_leaves_everything_readable(self):
        light = lambda c: sum(k * ((x / 12.92) if (x := int(c[i:i + 2], 16) / 255) <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, i in ((.2126, 1), (.7152, 3), (.0722, 5)))
        def ratio(c, d):
            a, b = sorted((light(c), light(d)), reverse=True)
            return (a + .05) / (b + .05)
        for name, p in look.THEMES.items():
            for c in ("fg", "muted", "ok", "bad", "warn", "accent"):
                self.assertGreater(ratio(p[c], tables.tone(p)), .84 * ratio(p[c], p["field"]), (name, c))      # kaum schlechter als auf den anderen Zeilen

    def test_number_of_rows_below(self):
        t = self.tree(picks=("kind",), count=True)
        self.assertEqual(t.table.lbl.cget("text"), "4 von 4 sichtbar")
        t.table.pick("kind", {"Event"})
        t.selection_set("1")
        self.app.update()
        self.assertEqual(t.table.lbl.cget("text"), "1 markiert, 2 von 4 sichtbar")


class InMessages(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        (app.CASES / "_archiv").mkdir()
        for n, (status, tags_, where) in enumerate((("gemeldet", ["Event"], ""), ("angenommen", ["Bug", "Event"], ""), ("behoben", [], ""), ("gemeldet", ["Bug"], "_archiv"))):
            (app.CASES / where / f"2026-12-01_10000{n}.json").write_text(json.dumps({"title": f"F{n}", "desc": "x", "status": status, "bugreport": {"tags": tags_}, "dialog": [{"q": "Why?"}] if n == 1 else []}), encoding="utf-8")
        app.refresh_cases()
        self.page = app.cases_page
        self.page.fill()

    def shown(self):
        return sorted(self.page.tree.set(i, "title")[-2:] for i in self.page.tree.get_children())

    def test_several_values_and_columns(self):
        page, t = self.page, self.page.tree.table
        self.assertEqual(t.counts("status"), {"gemeldet": 1, "angenommen": 1, "behoben": 1})   # der im Archiv ist gerade nicht zu sehen
        t.pick("status", {"angenommen", "behoben"})
        self.assertEqual((self.shown(), page.cmb.get()), (["F1", "F2"], "mehrere"))
        self.assertEqual(t.counts("tags"), {"Bug": 1, "Event": 1, "": 1})
        t.pick("tags", {"Event"})
        self.assertEqual((self.shown(), page.cmb_tag.get()), (["F1"], "Event"))
        page.fill()
        self.assertEqual(self.shown(), ["F1"])
        page.relabel()
        page.fill()
        self.assertEqual(self.shown(), ["F1"])                                                # ein Sprachwechsel wirft nichts weg
        t.clear()
        self.assertEqual((self.shown(), page.cmb.current(), page.cmb_tag.current()), (["F0", "F1", "F2"], 0, 0))

    def test_boxes_above_and_columns_agree(self):
        page, t = self.page, self.page.tree.table
        page.cmb.current(page.filters.index("offene Rückfrage"))
        page.fill()
        self.assertEqual((self.shown(), t.filters), (["F1"], {"title": {"offene Rückfrage"}}))
        page.cmb.current(page.filters.index("gemeldet"))
        page.fill()
        self.assertEqual((self.shown(), t.filters), (["F0"], {"status": {"gemeldet"}}))
        t.pick("status", {"behoben"})
        self.assertEqual(page.cmb.get(), "behoben")
        page.cmb.current(0)
        page.fill()
        self.assertEqual(t.filters, {})

    def test_archive_shows_when_asked_for(self):
        self.page.tree.table.pick("where", {"Archiv"})
        self.assertEqual(self.shown(), ["F3"])


if __name__ == "__main__":
    unittest.main()
