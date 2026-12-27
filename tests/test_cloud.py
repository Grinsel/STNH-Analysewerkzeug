"""KI im Internet (cloud.py) mit einem nachgestellten Anbieter auf diesem PC. Kein Test geht ins Internet. Start: python -m unittest discover tests"""
import http.client
import json
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cloud  # noqa: E402
import costs  # noqa: E402
import crash  # noqa: E402
import gui  # noqa: E402
import localtools  # noqa: E402
import signin  # noqa: E402
from appcase import AppCase  # noqa: E402

P = cloud.PROVIDERS["gemini"]
SECRET = "AQ.geheimer-schluessel_1234567890"


class Memory(signin.Vault):
    """Nur für den Test, nie der echte Anmeldespeicher."""

    def __init__(self, d=None):
        super().__init__("Test")
        self.kept = d

    def read(self):
        return self.kept

    def write(self, d):
        self.kept = d

    def drop(self):
        self.kept = None


def text(*parts, usage=None):
    return [{"choices": [{"delta": {"role": "assistant", "content": t}}]} for t in parts] + [{"choices": [{"delta": {}, "finish_reason": "stop"}], "usage": usage or {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 150}}]


def call(ident, name, args, no=0, sign=""):
    return {"index": no, "id": ident, "type": "function", "function": {"name": name, "arguments": args}} | ({"extra_content": {"google": {"thought_signature": sign}}} if sign else {})


def calls(*cs):
    return [{"choices": [{"delta": {"role": "assistant", "tool_calls": [c]}}]} for c in cs] + [{"choices": [{"delta": {}, "finish_reason": "tool_calls"}], "usage": {"prompt_tokens": 100, "completion_tokens": 5}}]


class Fake:
    """Antwortet der Reihe nach: eine Liste von Stücken, (Code, Text) oder eine Funktion(handler)."""

    def __init__(self, test):
        self.answers, self.asked, self.heads = [], [], []
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                fake.asked.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                fake.heads.append((self.path, dict(self.headers)))
                a = fake.answers.pop(0)
                if callable(a):
                    return a(self)
                if isinstance(a, tuple):
                    self.send_response(a[0])
                    self.send_header("Location", "http://127.0.0.1:1/anderswo")
                    self.end_headers()
                    self.wfile.write(a[1].encode())
                    return None
                self.send_response(200)
                self.end_headers()
                for d in a:
                    self.wfile.write(f"data: {json.dumps(d)}\n\n".encode())
                self.wfile.write(b"data: [DONE]\n\n")
                return None

            def log_message(self, *a):
                pass
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        test.addCleanup(self.server.server_close)
        test.addCleanup(self.server.shutdown)
        port = self.server.server_port
        for target, name, value in ((cloud, "connect", lambda p: http.client.HTTPConnection("127.0.0.1", port, timeout=10)), (cloud, "_vaults", {"gemini": Memory({"token": SECRET})})):
            p = mock.patch.object(target, name, value)
            p.start()
            test.addCleanup(p.stop)


class Talk(unittest.TestCase):
    def setUp(self):
        self.fake = Fake(self)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        (Path(tmp.name) / "common").mkdir()
        (Path(tmp.name) / "common" / "a.txt").write_text("pc_arid = 1", encoding="utf-8")
        self.reader = localtools.Reader({"mod": Path(tmp.name)})

    def ask(self, messages=None, **kw):
        return cloud.turn(P, SECRET, "m", messages or [{"role": "user", "content": "hallo"}], **kw)

    def talk(self, reader=True):
        return localtools.converse(lambda m, tools, th: self.ask(m, tools=tools), "Frage", 200000, self.reader if reader else None, who="Gemini")

    def test_answer_in_pieces(self):
        self.fake.answers = [text("Hal", "lo ", "Welt")]
        shown = []
        got = self.ask(tell=shown.append)
        self.assertEqual((got["content"], shown, got["read"], got["wrote"]), ("Hallo Welt", ["Hal", "lo ", "Welt"], 100, 50))      # nachgedacht zählt mit
        path, head = self.fake.heads[0]
        self.assertEqual((path, head["Authorization"]), ("/v1beta/openai/chat/completions", f"Bearer {SECRET}"))
        self.assertNotIn(SECRET, path + json.dumps(self.fake.asked))

    def test_several_calls_at_once_and_the_signature_goes_back_unchanged(self):
        first = calls(call("a", "suche", '{"text": "pc_arid"}', sign="SIGNATUR=="), call("b", "ordner", '{"pfad": "mod/common"}'), call("c", "lies", "{kaputt"))      # alle mit der Nummer 0
        self.fake.answers = [first, text("fertig")]
        self.assertEqual(self.talk(), "fertig")
        said, *results = self.fake.asked[1]["messages"][1:]
        self.assertEqual([c["id"] for c in said["tool_calls"]], ["a", "b", "c"])
        self.assertEqual(said["tool_calls"][0]["extra_content"], {"google": {"thought_signature": "SIGNATUR=="}})
        self.assertNotIn("extra_content", said["tool_calls"][1])
        self.assertEqual([(m["role"], m["tool_call_id"]) for m in results], [("tool", "a"), ("tool", "b"), ("tool", "c")])
        self.assertIn("1 Treffer", results[0]["content"])
        self.assertIn("kein gültiges JSON", results[2]["content"])
        self.assertNotIn("tool_name", results[0])

    def test_call_that_comes_in_pieces(self):
        self.fake.answers = [[{"choices": [{"delta": {"tool_calls": [call("a", "suche", '{"te')]}}]}, {"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"arguments": 'xt": "pc_arid"}'}}]}}]},
                              {"choices": [{"delta": {"tool_calls": [call("b", "ordner", '{"pfad": "mod"}', 1)]}}]}], text("fertig")]
        self.assertEqual(self.talk(), "fertig")
        self.assertEqual([s.split()[0] for s, _ in self.reader.log], ["suche", "ordner"])
        self.assertIn("1 Treffer", self.reader.log[0][1])

    def test_only_reads_and_never_more_than_allowed(self):
        self.fake.answers = [calls(call(f"x{n}", "suche", json.dumps({"text": f"nichts{n}"}))) for n in range(localtools.STEPS)] + [text("### Belege fehlen\nx")]
        self.assertIn("Belege fehlen", self.talk())
        self.assertNotIn("tools", self.fake.asked[-1])
        r = localtools.Reader({"mod": self.reader.roots["mod"]})
        self.assertIn("Abgelehnt", r.call("lies", '{"datei": "mod/../../x.txt"}')[1])
        self.assertIn("gibt es nicht", r.call("loesche", '{"datei": "mod/common/a.txt"}')[1])

    def test_errors_in_plain_words_and_never_with_the_key(self):
        err = lambda m: json.dumps([{"error": {"code": 400, "message": f"{m} {SECRET}"}}])
        for code, body, kind, want in ((401, err("x"), cloud.Failed, "nimmt den Schlüssel nicht an"), (400, err("API key not valid"), cloud.Failed, "nimmt den Schlüssel nicht an"), (403, err("Your API key was reported as leaked"), cloud.Failed, "nimmt den Schlüssel"),
                                       (403, err("PERMISSION_DENIED"), cloud.Failed, "Abrechnung"), (429, err("RESOURCE_EXHAUSTED"), costs.UsedUp, "Grenze bei Gemini"), (402, err("x"), costs.UsedUp, "Grenze"), (503, "<html>x</html>", cloud.Failed, "überlastet"),
                                       (302, "", cloud.Failed, "andere Adresse"), (404, err("x"), cloud.Failed, "Das Modell m"), (400, err("anders"), cloud.Failed, "nicht angenommen")):
            self.fake.answers = [(code, body)]
            with self.assertRaises(kind) as got:
                self.ask()
            self.assertIn(want, str(got.exception), code)
            self.assertNotIn(SECRET, str(got.exception))
        self.assertEqual(len(self.fake.asked), 10)                              # nichts wird von selbst wiederholt
        self.fake.answers = [[{"error": {"code": 429, "message": "zu viel"}}]]
        with self.assertRaises(costs.UsedUp):                                   # mitten in der Antwort
            self.ask()

    def test_no_connection(self):
        with mock.patch.object(cloud, "connect", lambda p: http.client.HTTPConnection("127.0.0.1", 1, timeout=2)), self.assertRaises(cloud.Failed) as got:
            self.ask()
        self.assertIn("nicht zu erreichen", str(got.exception))
        self.assertTrue(got.exception.__suppress_context__)

    def test_cancel_works_while_nothing_comes(self):
        self.fake.answers = [lambda h: time.sleep(5)]
        socks, stop, began = [], [], time.monotonic()
        threading.Timer(.3, lambda: (stop.append(1), cloud.cut(socks[0]))).start()
        self.ask(stopped=lambda: bool(stop), opened=lambda s: s and socks.append(s))
        self.assertLess(time.monotonic() - began, 3)

    def test_no_user_name_goes_out(self):
        self.fake.answers = [text("x")]
        self.ask([{"role": "user", "content": r"C:\Users\Erika\mod"}, {"role": "tool", "tool_call_id": "a", "content": "/home/erika/x"}])
        self.assertNotIn("rika", json.dumps(self.fake.asked))


class Key(unittest.TestCase):
    def test_only_what_can_be_a_key(self):
        with mock.patch.object(cloud, "_vaults", {"gemini": Memory()}):
            for bad in ("", "kurz", "a" * 30 + "\r\nX-Kopf: 1", "a b" * 20):
                with self.assertRaises(cloud.Failed):
                    cloud.keep(P, bad)
            self.assertFalse(cloud.ready("gemini"))
            cloud.keep(P, f"  {SECRET}\n")
            self.assertEqual((cloud.key(P), cloud.ready("gemini"), cloud.ready("claude")), (SECRET, True, False))
            cloud.forget(P)
            self.assertFalse(cloud.ready("gemini"))

    def test_own_entry_beside_github(self):
        self.assertNotEqual(cloud.vault(P).target, signin.Vault().target)
        self.assertEqual(signin.Vault().target, signin.TARGET)

    def test_fixed_addresses(self):
        for p in cloud.PROVIDERS.values():
            self.assertTrue(all(x.startswith("https://") for x in (p.url, p.key_page, p.prices, p.limits, p.terms)))
            self.assertEqual(cloud.model(p, {"cloud_models": {p.id: "gibt es nicht"}}), p.models[0])
        self.assertEqual(set(costs.OPTIONS), set(costs.PAID))
        self.assertTrue(set(cloud.PROVIDERS) <= set(costs.PAID))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.fake = Fake(self)
        app = self.app
        app.cfg |= {"ask_costs": False, "ask_costs_gemini": True}
        p = mock.patch.object(app, "_run_claude", side_effect=AssertionError("Claude wurde gefragt"))
        p.start()
        self.addCleanup(p.stop)
        self.asked, self.got = [], []

    def run_it(self, yes=True, never=False):
        app, end = self.app, time.time() + 20
        self.got = []

        def poll():
            for w in app.winfo_children():
                if isinstance(w, costs.Question) and w.winfo_exists():
                    self.asked.append((w.title(), str(w.btn_yes.cget("text"))))
                    w.var_never.set(never)
                    w.answer(yes)
            app.quit() if not app._busy or time.time() > end else app.after(10, poll)
        app._paid = {"claude"}                                                  # ein Ja zu Claude ist keines zu Gemini
        app.run_ai("gemini", "Frage", app.txt_bug_ai, app.badge_bug, self.got.append)
        app.after(10, poll)
        app.mainloop()
        self.assertFalse(app._busy)

    def test_asks_for_gemini_by_name_and_only_for_gemini(self):
        self.run_it(yes=False)
        self.assertEqual((self.asked, self.fake.asked), ([("Gemini fragen?", "Ja, Gemini fragen")], []))
        self.fake.answers = [text("Antwort")]
        self.run_it(never=True)
        self.assertEqual((self.got, len(self.asked)), (["Antwort"], 2))
        self.assertEqual((self.app.cfg["ask_costs_gemini"], self.app.cfg["ask_costs"]), (False, False))
        self.fake.answers = [text("Noch eine")]
        self.run_it()
        self.assertEqual((self.got, len(self.asked)), (["Noch eine"], 2))
        self.assertEqual(self.app._answers[-1] | {"date": ""}, {"by": "Gemini", "model": P.models[0].id, "date": "", "text": "Noch eine"})

    def test_key_is_nowhere_to_be_found(self):
        app = self.app
        app.txt_desc.insert("1.0", "Ein Fehler")
        app.cfg["ask_costs_gemini"] = False
        self.fake.answers = [text("gut")]
        self.run_it()
        for a in ((401, f"schlecht {SECRET}"), (500, SECRET), (429, SECRET)):
            self.fake.answers = [a]
            self.run_it()
        app.save_case()
        app.save_cfg()
        base = app.CASES.parent
        everything = "".join(f.read_text(encoding="utf-8", errors="replace") for f in base.rglob("*") if f.is_file())
        self.assertIn("Ein Fehler", everything)
        for where in (everything, json.dumps(app.cfg), str(self.dialogs), app.txt_log.get("1.0", "end"), crash.build(base, "1", "", "9", app.txt_log.get("1.0", "end"))):
            self.assertNotIn(SECRET, where)

    def test_without_a_key(self):
        cloud._vaults["gemini"].drop()
        self.app.cfg["ask_costs_gemini"] = False
        self.run_it()
        self.assertEqual((self.got, self.fake.asked), ([], []))
        self.assertIn("kein Schlüssel", str(self.dialogs))


if __name__ == "__main__":
    unittest.main()
