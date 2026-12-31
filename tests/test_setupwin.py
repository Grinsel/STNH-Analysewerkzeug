"""Einrichtung Schritt für Schritt (setupwin.py). Nichts wird installiert, geladen oder gefragt, Ollama ist nachgestellt. Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import checkup  # noqa: E402
import gui  # noqa: E402
import setupwin as su  # noqa: E402
from appcase import AppCase  # noqa: E402


class Rules(unittest.TestCase):
    def test_which_model_fits(self):
        self.assertEqual([su.card_size(x) for x in (["NVIDIA GeForce RTX 4090, 24 GB, driver 610.88 (32.0.16.1088)"], ["A, 512 MB", "B, 8 GB, driver 1"], ["Karte"], [])], [24, 8, 0, 0])
        for memory, want, said in ((24, "qwen3.8:27b", "dazu passt"), (16, "qwen3:14b", "dazu passt"), (12, "qwen3:8b", "dazu passt"), (6, "qwen3:8b", "langsam"), (0, "qwen3:8b", "nicht lesen")):
            got, why = su.choices(memory)
            self.assertEqual(got.name, want)
            self.assertIn(said, why)
        self.assertEqual([m.card for m in su.MODELS], sorted((m.card for m in su.MODELS), reverse=True))

    def test_space_is_read_where_ollama_keeps_its_models(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(su.os.environ, {"OLLAMA_MODELS": str(Path(d) / "noch" / "nicht" / "da")}):
            self.assertGreater(su.free(su.folder()), 0)

    def test_nothing_that_runs_a_script_from_the_net(self):
        text = Path(su.__file__).read_text(encoding="utf-8") + (Path(su.__file__).with_name("Starten.bat")).read_text(encoding="utf-8")
        for bad in ("iex", "Invoke-", "install.ps1", "install.sh", "curl ", "winget"):
            self.assertNotIn(bad, text)
        self.assertNotIn("PyCharm", text)
        self.assertTrue(all(x.startswith("https://") for x in (su.OLLAMA, su.CLAUDE)))


class Loading(unittest.TestCase):
    def serve(self, lines, wait=None):
        asked = []

        class Answer(BaseHTTPRequestHandler):
            def do_POST(self):
                asked.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(200)
                self.end_headers()
                for x in lines:
                    try:
                        self.wfile.write((json.dumps(x) + "\n").encode())
                        self.wfile.flush()
                    except OSError:
                        return
                    if wait:
                        wait.wait(5)

            def log_message(self, *a):
                pass
        server = HTTPServer(("127.0.0.1", 0), Answer)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}", asked

    def test_progress_and_end(self):
        url, asked = self.serve([{"status": "pulling manifest"}, {"status": "pulling a", "total": 10, "completed": 4}, {"status": "success"}])
        told = []
        su.pull(url, "m", lambda *a: told.append(a), lambda: False)
        self.assertEqual((asked, told), ([("/api/pull", {"model": "m", "stream": True})], [("pulling manifest", 0, 0), ("pulling a", 4, 10), ("success", 0, 0)]))

    def test_what_goes_wrong_is_said(self):
        for lines, want in (([{"error": "kein Platz"}], "kein Platz"), ([{"status": "pulling a"}], "nicht abgeschlossen"), ([], "nicht abgeschlossen")):
            url, _ = self.serve(lines)
            with self.assertRaisesRegex(RuntimeError, want):
                su.pull(url, "m", lambda *a: None, lambda: False)
        with self.assertRaisesRegex(RuntimeError, "nicht erreichbar"):
            su.pull("http://127.0.0.1:9", "m", lambda *a: None, lambda: False)

    def test_stopping(self):
        go = threading.Event()
        url, _ = self.serve([{"status": "a"}, {"status": "b"}, {"status": "success"}], go)
        seen = []
        go.set()
        with self.assertRaises(su.Stopped):
            su.pull(url, "m", lambda *a: seen.append(a), lambda: bool(seen))


class InTheTool(AppCase):
    def wait(self, ready):
        end = time.time() + 10
        while not ready() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.app.update()
        self.assertTrue(ready())

    def window(self, found=(), claude=None, step="", **more):
        """found: Modelle des nachgestellten Ollama, None = es läuft nicht"""
        for target, name, value in ((checkup, "tags", lambda url: (None if found is None else list(found), 5)), (checkup, "installed", lambda: False), (gui, "find_claude", lambda: claude), (su, "free", lambda at: more.get("free", 10 ** 12))):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        w = su.show(self.app, step)
        self.wait(lambda: not w.looking)
        return w

    def test_every_state(self):
        app = self.app
        app.cmb_model.set("m")
        w = self.window(None)
        self.assertEqual([w.told(k) for k in su.KEYS], [su.MISSING] * 6)
        for k in su.KEYS:                                                       # jeder Schritt lässt sich überspringen
            self.assertEqual(w.key, k)
            w.btn_skip.invoke()
        self.assertFalse(w.winfo_exists())
        self.assertEqual(app.cfg["setup_skipped"], list(su.KEYS))
        w = self.window(None)
        self.assertEqual((w.told("ollama"), w.key), (su.SKIPPED, "ollama"))     # danach beginnt es wieder vorn
        w.close()
        with mock.patch.object(su.cloud, "ready", lambda e: True), mock.patch.object(su.codexcli, "state", lambda exe=None: ""):
            w = self.window(["m", "qwen3-vl:8b-instruct"], ["claude"])
            self.assertEqual([w.told(k) for k in su.KEYS], [su.FINE] * 6)
            self.assertEqual(str(w.btn_skip.cget("state")), "disabled")
            w.close()

    def test_goes_on_where_it_was_closed(self):
        w = self.window(None)
        w.next()
        w.next()
        w.close()
        w = self.window(None)
        self.assertEqual(w.key, "picture")
        self.assertIs(su.show(self.app, "claude", "Dafür fehlt Claude Code."), w)
        self.assertEqual((w.key, "Dafür fehlt" in w.lbl.cget("text")), ("claude", True))
        w.close()

    def test_loads_only_on_a_click(self):
        app, asked = self.app, []

        def pull(url, name, tell, stopped):
            asked.append(name)
            tell("x", 5 * su.GB, 10 * su.GB)
        with mock.patch.object(su, "pull", pull):
            w = self.window(["anderes"], step="model")
            self.assertEqual((asked, w.pick.get(), str(w.btn_load.cget("state"))), ([], "qwen3:8b", "normal"))      # die Karte der Tests hat 12 GB
            w.btn_load.invoke()
            self.wait(lambda: not w.loading and not w.looking)
        self.assertEqual((asked, app.cfg["ollama_model"], app.cmb_model.get()), (["qwen3:8b"], "qwen3:8b", "qwen3:8b"))
        w.close()

    def test_too_little_space_and_no_ollama(self):
        w = self.window(["anderes"], step="model", free=su.GB)
        self.assertEqual(str(w.btn_load.cget("state")), "disabled")
        self.assertIn("Zu wenig Platz", w.lbl_load.cget("text"))
        w.close()
        w = self.window(None, step="picture")
        self.assertIn("Ollama laufen", w.lbl_load.cget("text"))
        w.load(su.PICTURE, "vision_model")
        self.assertEqual(w.loading, "")
        w.close()

    def test_a_button_opens_its_step(self):
        app = self.app
        app.txt_desc.insert("1.0", "x")
        app._bug_ctx_text = "x"
        app._engines = ([], False)
        with mock.patch.object(gui, "find_claude", lambda: None), mock.patch.object(checkup, "tags", lambda url: (None, 1)), mock.patch.object(checkup, "installed", lambda: False):
            for engine in ("ollama", "claude"):
                app.analyse_bug(engine)
                w = next(x for x in app.winfo_children() if isinstance(x, su.Window))
                self.assertEqual((w.key, "Dafür fehlt" in w.why, app._busy), (engine, True, False))
                self.wait(lambda: not w.looking)
                w.close()

    def test_expert_opens_it_once(self):
        app = self.app
        app.set_mode("fortgeschritten")
        app.cfg["setup_seen"] = False
        with mock.patch.object(su, "show") as shown, mock.patch.object(app, "after", lambda ms, fn=None, *a: fn() if ms == 200 else "x"):
            app.set_mode("experte")
            self.assertEqual(shown.call_count, 1)
            app.cfg["setup_seen"] = True
            app.set_mode("fortgeschritten")
            app.set_mode("experte")
            self.assertEqual(shown.call_count, 1)


class FirstStart(AppCase):
    def test_three_cards_and_no_word_about_ai(self):
        """Auf einem PC ohne Ollama und Claude vom ersten Start bis zum fertigen Bericht."""
        app = self.app
        with mock.patch.object(gui, "CONFIG_FILE", Path(self.mods["beta"]) / "gibt es nicht.json"):
            fresh = gui.load_config()
        self.assertEqual((fresh["mode"], fresh["choose_level"], fresh["setup_seen"], fresh["levels_told"]), ("anfaenger", True, False, True))
        app.cfg |= {"choose_level": True, "setup_seen": False}
        never = mock.Mock(side_effect=AssertionError("KI gesucht"))
        with mock.patch.object(gui, "find_claude", never), mock.patch.object(gui, "ollama_models", never), mock.patch.object(gui.App, "_start_ollama", never):
            app.set_mode("anfaenger")
            self.assertTrue(app.cards.winfo_manager() and not app.beginner.winfo_manager())
            self.assertEqual([str(b.cget("style")) for b in app.cards.btns.values()], ["Accent.TButton", "TButton", "TButton"])      # vorgewählt
            app.cards.btns["anfaenger"].invoke()
            b = app.beginner
            self.assertEqual((app.easy_at(), app.cfg["choose_level"]), ("start", False))      # zuerst die Startseite
            app.start_page.cards["report"].press()
            self.assertTrue(b.winfo_manager())
            app.report_page.vars["title"].set("Borg text missing")
            b.txt.insert("1.0", "The window is empty")
            with mock.patch.object(b, "_search"):
                for _ in range(3):
                    b.next()
            self.assertEqual(b.step, 3)
            self.assertIn("Borg text missing", app.report_page.var_full_title.get())
            app.set_mode("fortgeschritten")
            app.set_mode("anfaenger")
            self.assertTrue(b.winfo_manager())                                  # die Karten kommen nicht wieder
        said = " ".join(str(d.get("message")) for d in self.dialogs)
        self.assertFalse([x for x in ("KI", "Ollama", "Claude") if x in said])

    def test_who_already_uses_it_sees_nothing_new(self):
        f = Path(self.mods["beta"]) / "e.json"
        for mode, seen in (("experte", True), ("fortgeschritten", False), ("anfaenger", False)):
            f.write_text(json.dumps({"mode": mode}), encoding="utf-8")
            with mock.patch.object(gui, "CONFIG_FILE", f):
                got = gui.load_config()
            self.assertEqual((got["choose_level"], got["setup_seen"], got["mode"]), (False, seen, mode))


if __name__ == "__main__":
    unittest.main()
