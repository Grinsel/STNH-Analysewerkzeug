"""Was nicht eingerichtet ist, ist grau, und kein Klick bleibt ohne Antwort. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import checkup  # noqa: E402
import cloud  # noqa: E402
import gui  # noqa: E402
import aibutton  # noqa: E402
import setupwin  # noqa: E402
from appcase import AppCase  # noqa: E402

#                               Modelle        Claude  Ollama läuft  Gemini   lokal     Claude    Bild       Gemini
STATES = {"nichts da":          ([],           False,  False,        False,   "ollama", "claude", "ollama",  "gemini"),
          "Ollama ohne Modell": ([],           False,  True,         False,   "model",  "claude", "picture", "gemini"),
          "nur Modell":         (["m"],        False,  True,         False,   "",       "claude", "picture", "gemini"),
          "mit Bildmodell":     (["m", "see"], False,  True,         False,   "",       "claude", "",        "gemini"),
          "nur Claude":         ([],           True,   False,        False,   "ollama", "",       "",        "gemini"),
          "nur Gemini":         ([],           False,  False,        True,    "ollama", "claude", "ollama",  ""),
          "alles":              (["m", "see"], True,   True,         True,    "",       "",       "",        "")}


class Missing(AppCase):
    def setUp(self):
        super().setUp()
        self.app.cfg["vision_model"], self.app.cfg["vision_url"] = "see", ""
        self.gemini = False
        for target, name, value in ((cloud, "ready", lambda e: self.gemini), (checkup, "tags", lambda url: (None, 1)), (checkup, "installed", lambda: False), (gui, "find_claude", lambda: None)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)

    def put(self, name: str) -> dict[str, str]:
        models, claude, runs, self.gemini, local, by_claude, picture, gemini = STATES[name]
        self.app.ollama_runs = runs
        self.app._on_engines((models, claude))
        self.app.cloud_changed()
        return {"ollama": local, "claude": by_claude, aibutton.PICTURE: picture, "gemini": gemini, "chatgpt": "chatgpt_missing"}

    def parts(self) -> list:
        return [b for b in self.app.ai_parts if b.want == "normal"]

    def click(self, b):
        b.event_generate("<Button-1>", x=3, y=3)
        b.event_generate("<ButtonRelease-1>", x=3, y=3)
        self.app.update()

    def test_exactly_the_right_ones_are_grey_and_every_click_answers(self):
        app = self.app
        self.assertEqual({b.needs for b in app.ai_parts}, {"ollama", "claude", aibutton.PICTURE, "chatgpt", "gemini"})
        for name in STATES:
            lacking = self.put(name)
            for b in self.parts():
                with self.subTest(state=name, button=b.cget("text"), needs=b.needs):
                    key = lacking[b.needs]
                    self.assertEqual(b.instate(["disabled"]), bool(key))
                    if not key:
                        continue
                    self.assertEqual(b.told(), aibutton.SAYS[key][0])                      # beim Darüberfahren
                    with mock.patch.object(aibutton, "answer") as said:
                        self.click(b)
                    self.assertEqual(said.call_args.args[1], key)
            for b in (app.btn_paste, app.btn_bugsearch):                                     # brauchen keine Einrichtung
                self.assertFalse(b.instate(["disabled"]), name)

    def test_the_answer_leads_to_its_step(self):
        app = self.app
        for name in STATES:
            for engine, key in self.put(name).items():
                if not key:
                    continue
                with self.subTest(state=name, engine=engine):
                    win = aibutton.answer(app, aibutton.lacks(app, engine))
                    win.btn.invoke()
                    step = next(w for w in app.winfo_children() if isinstance(w, setupwin.Window))
                    self.assertEqual((win.winfo_exists(), step.key), (0, "chatgpt" if engine == "chatgpt" else key))      # dort steht hinter dem Namen, was genau fehlt
                    step.close()

    def test_nothing_is_grey_before_anyone_has_looked(self):
        app = self.app
        self.assertFalse(app.engines_known)
        self.assertFalse([b for b in self.parts() if b.needs != "gemini" and b.instate(["disabled"])])      # der Knopf für Gemini ist ohne Schlüssel gar nicht zu sehen
        self.assertIn("wird geprüft", app.lbl_ollama.cget("text"))

    def test_a_state_set_elsewhere_does_not_wake_it(self):
        b = self.app.btn_bug_local
        self.put("nichts da")
        self.app._set_busy(True, "x")
        self.app._set_busy(False, "")
        self.assertTrue(b.instate(["disabled"]))
        self.put("alles")                                                                     # kommt die KI dazu, geht es ohne Neustart
        self.assertFalse(b.instate(["disabled"]))
        self.app._set_busy(True, "x")
        self.assertTrue(b.instate(["disabled"]))

    def test_the_choice_says_there_is_no_model_and_the_setting_stays(self):
        app = self.app
        app.cfg["ollama_model"] = "m"
        app.cmb_model.set("m")
        self.put("nichts da")
        self.assertEqual((app.cmb_model.get(), app.model(), app.cfg["ollama_model"]), ("kein Modell da", "m", "m"))
        self.assertEqual(app.cases_page.cmb_model.get(), "kein Modell da")
        app.apply_theme()
        self.assertEqual(app.model(), "m")
        with mock.patch.object(aibutton, "answer") as said:
            self.click(app.cmb_model)
        self.assertEqual(said.call_args.args[1], "ollama")
        app._on_engines((["a", "m"], False))
        self.assertEqual((app.cmb_model.get(), app.model()), ("m", "m"))

    def test_a_hard_case_says_why_only_claude_works(self):
        """So blieb der Klick bei Spock stumm: Der Haken „Komplexes Thema“ sperrt die lokale KI."""
        app = self.app
        self.put("alles")
        app.var_complex.set(True)
        app._complex_changed()
        self.assertTrue(app.btn_bug_local.instate(["disabled"]))
        self.click(app.btn_bug_local)
        self.assertIn("Komplexes Thema", self.dialogs[-1]["message"])
        self.dialogs.clear()
        app.txt_desc.insert("1.0", "x")
        app.analyse_bug("ollama")
        self.assertIn("Komplexes Thema", self.dialogs[-1]["message"])

    def test_the_state_below_opens_the_step(self):
        for badge, name, key in ((self.app.lbl_ollama, "nichts da", "ollama"), (self.app.lbl_ollama, "Ollama ohne Modell", "model"), (self.app.lbl_claude, "nichts da", "claude")):
            self.put(name)
            with self.subTest(state=name, key=key), mock.patch.object(setupwin, "show") as go:
                self.click(badge)
                self.assertEqual(go.call_args.args[1], key)

    def test_skipping_says_once_how_to_come_back(self):
        app = self.app
        app.cfg["setup_skipped"], app.cfg["setup_step"] = [], ""
        win = setupwin.show(app)
        win.skip()
        self.assertIn("Später geht es hier weiter", win.lbl.cget("text"))
        win.skip()
        self.assertNotIn("Später geht es hier weiter", win.lbl.cget("text"))
        win.close()


if __name__ == "__main__":
    unittest.main()
