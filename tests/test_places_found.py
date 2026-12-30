"""Ein Klick auf einen Treffer der Fehlersuche zeigt die Stelle. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bugsearch  # noqa: E402
import lookup  # noqa: E402
from appcase import AppCase  # noqa: E402

SCRIPT = "".join(f"# Zeile {n}\n" for n in range(1, 40)) + "falle = {\n\tpower = 7\n}\n"


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        for root, name in ((app.var_mod.get(), "mod.txt"), (app.var_game.get(), "spiel.txt")):
            (Path(root) / "common").mkdir(parents=True, exist_ok=True)
            (Path(root) / "common" / name).write_text(SCRIPT, encoding="utf-8")
        app.main.select(app.page_bug)
        app.deiconify()
        app.bug_hits = [bugsearch.Hit("Skript", "falle", "", "common/mod.txt", 41, 1), bugsearch.Hit("Skript", "falle", "", "common/spiel.txt", 41, 1), bugsearch.Hit("Text", "falle", "", "common/mod.txt", 41, 1)]
        for n, h in enumerate(app.bug_hits):
            app.bug_tree.insert("", "end", iid=str(n), values=(h.art, h.key, "", h.file))
        app.update()

    def shown(self):
        return self.app.txt_bug_ctx.get("1.0", "end")

    def test_a_loaded_case_without_a_new_search(self):
        app = self.app
        self.assertIsNone(app.search)
        for row in "012":
            app._set_text(app.txt_bug_ctx, "")
            app.bug_tree.selection_set(row)
            app.update()
            self.assertIn("power = 7", self.shown(), row)
            self.assertTrue(app.txt_bug_ctx.tag_ranges("hit"), row)

    def test_a_second_click_on_the_same_hit(self):
        app = self.app
        app.bug_tree.selection_set("0")
        app.update()
        app.bug_nb.select(1)
        app._set_text(app.txt_bug_ctx, "")
        x, y, w, h = app.bug_tree.bbox("0")
        app.bug_tree.event_generate("<ButtonPress-1>", x=x + 5, y=y + 5)
        app.bug_tree.event_generate("<ButtonRelease-1>", x=x + 5, y=y + 5)
        app.update()
        self.assertEqual(app.bug_nb.index("current"), 0)
        self.assertIn("power = 7", self.shown())

    def test_the_complete_table_is_easy_to_find(self):
        app = self.app
        app._show_counted()
        self.assertFalse(app.btn_counted.winfo_manager())
        app._bug_ctx_text = "viel Text\n" * 80 + f"{lookup.HEAD} my_situation, Stufen (common/a.txt)\n3 insgesamt\n" + "mehr\n" * 80
        app._set_text(app.txt_bug_ctx, "ein einzelner Treffer")
        app._show_counted()
        app.update()
        self.assertTrue(app.btn_counted.winfo_ismapped())
        self.assertIn("my_situation", app.btn_counted.cget("text"))
        app.btn_counted.invoke()
        app.update()
        self.assertTrue(app.txt_bug_ctx.get("@0,0", "@0,0 lineend").startswith(lookup.HEAD))
        app._bug_ctx_text = ""
        app._show_counted()
        self.assertFalse(app.btn_counted.winfo_manager())

    def full(self):
        app = self.app
        app._bug_ctx_text = "".join(f"Fundstelle {n}\n" for n in range(300))
        app._show_ctx()
        app.update()
        app.txt_bug_ctx.yview("150.0")
        app.update()

    def back(self):
        app = self.app
        app.update()
        self.assertEqual(self.shown().strip(), app._bug_ctx_text.strip())
        self.assertEqual(app.txt_bug_ctx.index("@0,0"), "150.0")
        self.assertFalse(app.btn_all_hits.winfo_manager())
        self.assertFalse(app.bug_tree.selection())

    def test_back_to_all_places(self):
        """Knopf, Esc in beiden Feldern und Strg + Klick führen dorthin zurück, wo man gelesen hat, auch nach mehreren Treffern."""
        app = self.app
        ways = {"Knopf": app.btn_all_hits.invoke, "aufgehoben": lambda: app.bug_tree.selection_set(()),
                "Esc im Text": lambda: (app.txt_bug_ctx.focus_force(), app.update(), app.txt_bug_ctx.event_generate("<Escape>")),
                "Esc in der Liste": lambda: (app.bug_tree.focus_force(), app.update(), app.bug_tree.event_generate("<Escape>"))}
        self.full()
        for name, way in ways.items():
            with self.subTest(name):
                app.bug_tree.selection_set("0")
                app.update()
                at = app.btn_all_hits.winfo_y()
                self.assertTrue(app.btn_all_hits.winfo_ismapped())
                self.assertLess(at, app.txt_bug_ctx.winfo_y())
                app.bug_tree.selection_set("2")
                app.update()
                self.assertEqual((app.btn_all_hits.winfo_ismapped(), app.btn_all_hits.winfo_y()), (1, at))
                self.assertIn("power = 7", self.shown())
                way()
                self.back()

    def test_back_from_a_place_of_another_tab(self):
        app = self.app
        app.show_place("common/mod.txt", 41, "falle")
        app.update()
        self.assertFalse(app.btn_all_hits.winfo_manager())      # nichts gesucht, also kein Weg zurück
        app.show_all_hits()
        self.assertIn("power = 7", self.shown())
        self.full()
        app.show_place("common/mod.txt", 41, "falle")
        app.btn_all_hits.invoke()
        self.back()

    def test_another_case_starts_clean(self):
        app = self.app
        self.full()
        app.bug_tree.selection_set("0")
        app.update()
        app._empty_case()
        app.update()
        self.assertFalse(app.btn_all_hits.winfo_manager())
        self.assertEqual((self.shown().strip(), app._read_at), ("", ""))


if __name__ == "__main__":
    unittest.main()
