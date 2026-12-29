"""ChatGPT über Codex (codexcli.py). Keine Anfrage geht hinaus. Start: python -m unittest discover tests"""
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import ais  # noqa: E402
import codexcli as c  # noqa: E402
import costs  # noqa: E402
import gui  # noqa: E402
from appcase import AppCase  # noqa: E402

FEATURES = "apps  stable  true\nbrowser_use  stable  true\ncomputer_use stable true\nshell_tool  stable  true\nview_image stable true\nunified_exec  stable  true\nplugins  stable  false\nneu_remote_steuerung  stable  true\nmulti_agent stable true\nhooks stable true\n"
event = lambda kind, **k: json.dumps({"type": kind, **k})
said = lambda text: event("item.completed", item={"id": "1", "type": "agent_message", "text": text})
DONE = event("turn.completed", usage={"input_tokens": 100, "cached_input_tokens": 40, "output_tokens": 7})


class Limits(unittest.TestCase):
    def test_only_these_folders_and_only_to_read(self):
        a = c.args("codex.exe", r"C:\mod", [r"C:\Mein Spiel", r"C:\mod", "", "D:/faelle/ä"], [r"C:\b.png"], FEATURES)
        told = " ".join(a)
        self.assertIn('permissions.argus.filesystem={":minimal" = "read", "C:/mod" = "read", ', told)
        self.assertNotIn("write", told)
        self.assertEqual(told.count('"C:/mod" = "read"'), 1)                    # nicht doppelt
        self.assertIn('"D:/faelle/ä" = "read"', told)
        for want in ('windows.sandbox="mxc"', 'default_permissions="argus"', "network.enabled=false", 'approval_policy="never"', 'web_search="disabled"', "project_doc_max_bytes=0", "--ignore-user-config", "--ignore-rules", "--ephemeral",
                     "--skip-git-repo-check"):
            self.assertIn(want, told)
        for never in ("danger", "bypass", "--trust", "--sandbox", "--add-dir", "--approve"):      # --sandbox schaltete auf die alte Art um, bei der es den ganzen PC lesen dürfte
            self.assertNotIn(never, told)
        self.assertEqual((a[-2:], a[a.index("-i") + 1]), (["--", "-"], r"C:\b.png"))      # der Auftrag kommt über die Standardeingabe

    def test_everything_past_the_sandbox_is_off(self):
        self.assertEqual(c.switched_off(FEATURES), ["apps", "browser_use", "computer_use", "view_image", "neu_remote_steuerung", "multi_agent", "hooks"])
        self.assertEqual(c.switched_off("kaputt\n\n"), [])

    def test_the_words_for_the_tools(self):
        self.assertNotRegex(c.words("Du darfst die Dateien mit Read/Grep/Glob durchsuchen. Sieh ihn dir mit dem Read-Werkzeug an. Sieh mit Grep und Read nach. mit Grep gezielt"), r"\bRead\b|\bGrep\b|Glob")

    def proved(self, answers, writes=False):
        """Eine nachgestellte Sandbox."""
        def run(exe, args, cwd=None):
            command = args[-1]
            if "echo" in command and writes:
                (Path(cwd) / "neu.txt").write_text("x")
            return SimpleNamespace(stdout=answers["fremd" if "fremd" in command else "erlaubt"] if "type" in command else "", returncode=0)
        with mock.patch.object(c, "_run", run):
            return c.proof("codex.exe")

    def test_the_proof(self):
        self.assertTrue(self.proved({"erlaubt": "erlaubt", "fremd": ""}))
        self.assertFalse(self.proved({"erlaubt": "erlaubt", "fremd": "fremd"}))       # liest daneben
        self.assertFalse(self.proved({"erlaubt": "", "fremd": ""}))                   # läuft gar nicht
        self.assertFalse(self.proved({"erlaubt": "erlaubt", "fremd": ""}, True))      # schreibt
        with mock.patch.object(c, "_run", side_effect=subprocess.TimeoutExpired("x", 1)):
            self.assertFalse(c.proof("codex.exe"))

    def test_the_state(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "_seen", {}), mock.patch.object(c.sys, "platform", "win32"):
            exe = Path(d) / "codex.exe"
            exe.touch()
            for holds, code, want in ((False, 0, c.UNSAFE), (True, 1, c.SIGNED_OUT), (True, 0, "")):
                c._seen.clear()
                with mock.patch.object(c, "proof", return_value=holds) as proof, mock.patch.object(c, "_run", lambda *a, code=code, **k: SimpleNamespace(returncode=code, stdout="")):
                    self.assertEqual((c.state(str(exe)), c.state(str(exe))), (want, want))
                    proof.assert_called_once()                                        # einmal je Fassung
            self.assertEqual((c.state(""), c.state(str(Path(d) / "weg.exe"))), (c.MISSING, c.MISSING))

    def test_never_over_a_cmd_file(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(c.os.environ, {"LOCALAPPDATA": str(Path(d) / "leer")}):
            shim, real = Path(d) / "codex.cmd", Path(d) / "node_modules" / "@openai" / "codex" / "vendor" / "codex.exe"
            shim.touch()
            with mock.patch.object(c.shutil, "which", lambda name: str(shim)):
                self.assertEqual(c.find(), "")
                real.parent.mkdir(parents=True)
                real.touch()
                self.assertEqual(c.find(), str(real))


class Reading(unittest.TestCase):
    def test_the_last_message_counts(self):
        shown = []
        r = c.Reader(shown.append)
        for line in ("kein JSON", "[]", event("thread.started"), event("error", message="Reconnecting... 2/5"), said("Ich sehe nach."), event("item.completed", item={"type": "command_execution", "command": "ls"}), said("### Ursache\nx"), DONE):
            r.line(line)
        self.assertEqual((r.answer, r.error, r.turns, r.usage, len(shown)), ("### Ursache\nx", "", 1, {"in": 100, "out": 7, "cached": 40}, 2))

    def test_anything_else_ends_it(self):
        for kind in ("mcp_tool_call", "web_search", "file_change", "computer_call", "etwas_neues"):
            with self.assertRaisesRegex(c.Blocked, kind):
                c.Reader().line(event("item.started", item={"type": kind}))

    def test_failures(self):
        for line, want in ((event("turn.failed", error={"message": "You've hit your usage limit."}), "usage limit"), (event("error", message="weg"), "weg"), (event("turn.failed"), "ohne Text")):
            r = c.Reader()
            r.line(line)
            self.assertIn(want, r.error)


class InTheTool(AppCase):
    """Ein nachgestelltes Codex: ein kleines Python-Programm, das Zeilen ausgibt."""

    def setUp(self):
        super().setUp()
        self.app.codex_state = ""
        self.script = self.app.CASES.parent / "falsch.py"
        self.args = []
        for target, name, value in ((c, "state", lambda exe=None: ""), (c, "find", lambda: "codex.exe"), (c, "args", self.fake)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.app._run_of, self.app._apart, self.app._reads, self.app._hard, self.app._cancel = ("", []), False, False, False, False
        self.app._usage = {"in": 0, "out": 0, "cached": 0, "turns": 0}
        self.app._run = object()

    def fake(self, exe, cwd, folders, images, features=None):
        self.args.append((cwd, folders, images))
        return [sys.executable, str(self.script)]

    def codex(self, *lines, code=0, more=""):
        self.script.write_text(f"import sys, time\ngot = sys.stdin.buffer.read().decode('utf-8')\nopen({str(self.script.with_suffix('.txt'))!r}, 'w', encoding='utf-8').write(got)\n"
                               + "".join(f"print({line!r}, flush=True)\n" for line in lines) + more + f"\nsys.exit({code})\n", encoding="utf-8")

    def ask(self, prompt="Frage mit ä und \"Zeichen\" & mehr"):
        return self.app._run_program(ais.CHATGPT, prompt, Path(self.mods["beta"]), None)

    def test_an_answer(self):
        self.codex(said("### Ursache\nä"), DONE)
        self.assertEqual(self.ask(), "### Ursache\nä")
        self.assertEqual(self.script.with_suffix(".txt").read_text(encoding="utf-8"), "Frage mit ä und \"Zeichen\" & mehr")
        self.assertEqual((self.args[0][0], self.app._usage["in"], self.app._proc), (str(Path(self.mods["beta"])), 100, None))

    def test_without_leave_to_read_it_sits_in_an_empty_folder(self):
        self.app._apart, self.app._run_of = True, ("", [self.mods["public"]])
        self.codex(said("ok"), DONE)
        self.ask()
        cwd, folders, _ = self.args[0]
        self.assertNotIn(cwd, self.mods.values())
        self.assertEqual(folders, [])

    def test_quota_errors_and_stops(self):
        self.codex(event("turn.failed", error={"message": "You've hit your usage limit. Upgrade to Pro."}), code=1)
        with self.assertRaisesRegex(costs.UsedUp, "ChatGPT"):
            self.ask()
        self.codex(event("error", message="Etwas ging schief"), code=1)
        with self.assertRaisesRegex(RuntimeError, "Etwas ging schief"):
            self.ask()
        self.codex(event("item.started", item={"type": "web_search"}), more="time.sleep(30)\n")
        began = time.time()
        with self.assertRaisesRegex(c.Blocked, "web_search"):
            self.ask()
        self.assertLess(time.time() - began, 15)                                # sofort beendet, nicht erst am Ende
        self.codex(more="time.sleep(30)\n")
        with mock.patch.object(self.app, "_claude_timeout", lambda: 1), self.assertRaisesRegex(RuntimeError, "zu lange"):
            self.ask()

    def test_nothing_goes_out_when_it_is_not_safe(self):
        with mock.patch.object(c, "state", lambda exe=None: c.UNSAFE), self.assertRaisesRegex(RuntimeError, "nicht bereit"):
            self.ask()
        self.assertEqual(self.args, [])

    def test_offered_only_when_it_is_there(self):
        app = self.app
        app.ais_changed()
        self.assertIn("ChatGPT", app.REVIEWERS)
        self.assertTrue(any(app.btn_cloud["chatgpt"] in g for g in app.ai_row.groups))
        app.codex_state = c.MISSING
        app.ais_changed()
        self.assertNotIn("ChatGPT", app.REVIEWERS)
        self.assertFalse(any(app.btn_cloud["chatgpt"] in g for g in app.ai_row.groups))
        self.assertEqual(ais.boss(app), ais.CLAUDE)


if __name__ == "__main__":
    unittest.main()
