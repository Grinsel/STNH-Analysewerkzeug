"""Tabellen sortieren und anspringen (tables.py), Suche in Texten (textfind.py). Start: python -m unittest discover tests"""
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
import similar  # noqa: E402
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


if __name__ == "__main__":
    unittest.main()
