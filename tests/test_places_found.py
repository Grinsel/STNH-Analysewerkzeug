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


if __name__ == "__main__":
    unittest.main()
