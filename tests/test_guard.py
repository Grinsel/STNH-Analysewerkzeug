"""
Wächter: Jede Stelle, die ein Programm startet, ins Netz geht, etwas löscht oder verschiebt, steht hier mit Begründung.
Kommt eine neue dazu, wird der Test rot. Dann bitte prüfen (Fragen in SICHERHEIT.md) und mit einem Satz eintragen. Fällt eine weg, die Zeile löschen.

Start: python -m unittest discover tests
"""
import ast
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

import casefiles  # noqa: E402
import guard  # noqa: E402
import pullcase  # noqa: E402
import testmod  # noqa: E402
import winhelp  # noqa: E402

START, NET, GONE, CODE = "startet", "Netz", "löscht oder verschiebt", "führt Text aus"

PLACES = {
    # Programme
    "bluescreen.events": (START, "wevtutil von Windows, fester Aufruf, fragt nur ab"),
    "brand.shortcut": (START, "powershell mit festem Text, Pfade gehen als Umgebungsvariablen mit"),
    "guard._told": (START, "claude --help, ohne Anfrage"),
    "gui.stellaris_running": (START, "tasklist von Windows, fester Aufruf"),
    "gui.App._start_ollama": (START, "nur die Ollama-App aus ihrem festen Ordner oder „ollama serve“"),
    "gui.App._run_claude": (START, "Claude Code mit den Grenzen aus guard.claude, der Text geht über stdin, nie als Teil des Befehls"),
    "vanilla.Stands.save": (GONE, "eigene Zwischendatei im Ordner grundspiel, erst vollständig geschrieben"),
    "vanilla.Window.drop": (GONE, "Papierkorb, nach Rückfrage, ein eigener gesicherter Stand"),
    "versions._git": (START, "git, nur log, mit den Schaltern aus guard.GIT"),
    "winhelp.clipboard_image": (START, "powershell mit festem Text, der Pfad geht als Umgebungsvariable mit"),
    "winhelp.open_in_discord": (START, "discord://, der Link ist vorher geprüft (cases.DISCORD_LINK, nur Ziffern)"),
    "depspage.DepsPage.export": (START, "öffnet den eigenen Debug-Ordner"),
    "depspage.DepsPage.wiki": (START, "feste Adresse des STNH-Wikis, dahinter die Event-ID"),
    "gui.App.open_debug": (START, "öffnet den eigenen Debug-Ordner"),
    "gui.App.copy_prompt": (START, "öffnet den eigenen Ordner mit den Prompts"),
    "logwin.Trace.open_folder": (START, "öffnet den eigenen Debug-Ordner"),
    "pages.ReportPage.show_post": (START, "nur Adressen, die DISCORD_LINK oder REPORT_LINK ganz erfüllen"),
    "pages.ReportPage._open": (START, "öffnet den eigenen Paket-Ordner"),
    "pages.TestmodPage._open": (START, "Datei der Testmod, aber nur Text und Bilder (guard.is_text), sonst ihr Ordner"),
    "tellrepo.Window.__init__": (START, "feste Seite von GitHub zum Eingeben des Codes"),
    "tellrepo.Window._sent": (START, "der eben angelegte Bericht, feste Adresse mit einer Zahl"),
    # Netz
    "bench.ask_json": (NET, "Ollama, Adresse aus den eigenen Einstellungen"),
    "gui.ollama_models": (NET, "Ollama"),
    "gui.ollama_abilities": (NET, "Ollama"),
    "gui.App._ollama_unload": (NET, "Ollama"),
    "gui.App._run_ollama_vision": (NET, "Ollama"),
    "gui.App._ollama_gpu_share": (NET, "Ollama"),
    "gui.App._ollama_turn": (NET, "Ollama"),
    "pages.ReportPage.translate.work": (NET, "Ollama"),
    "online._Stay": (NET, "lässt keine Weiterleitung auf eine fremde Seite zu"),
    "online.read": (NET, "liest von der Seite des Berichte-Repos, nur auf Klick, begrenzt"),
    "pullcase._OnlyGithub": (NET, "lässt keine Weiterleitung auf eine fremde Seite zu"),
    "pullcase.measure": (NET, "fragt die Größe eines Anhangs bei GitHub, Adressen vorher geprüft (pullcase.SAFE)"),
    "signin._Never": (NET, "folgt keiner Weiterleitung, sonst ginge der Zugang mit"),
    "signin.send": (NET, "Anmeldung bei GitHub und Anfragen an dieses eine Repo, nur auf Klick (signin.Account.ask prüft die Adresse)"),
    # Löschen und Verschieben
    "activity.Log._write": (GONE, "alte eigene Protokolle in debug/_laeufe"),
    "bench.Run.save": (GONE, "ersetzt das eigene Ergebnis, erst vollständig geschrieben"),
    "casefiles._share": (GONE, "eigener Eintrag im Fallordner, gleicher Inhalt geprüft"),
    "casefiles.CaseFiles.sync": (GONE, "Kopien entfernter Anhänge im Fallordner, nie die Vorlage"),
    "casefiles.CaseFiles._copy": (GONE, "eigene Zwischendatei im Fallordner"),
    "casefiles.CaseFiles.unpack": (GONE, "eigene, unvollständig entpackte Datei"),
    "casefiles.CaseFiles.tidy": (GONE, "nur *_gamestate.txt im Fallordner"),
    "caseflow.at": (GONE, "ersetzt den eigenen Fall durch seinen gesicherten Stand"),
    "caseflow.write": (GONE, "ersetzt den Fall, erst vollständig geschrieben"),
    "cases.write_fields": (GONE, "ersetzt den Fall, erst vollständig geschrieben"),
    "crash._running": (GONE, "benennt die eigene Laufdatei kurz um und wieder zurück"),
    "crash.Run.leftovers": (GONE, "eigene Laufdateien in debug"),
    "crash.Run.stop": (GONE, "die eigene Laufdatei"),
    "debugclean.remove": (GONE, "Papierkorb, nach Rückfrage, nur direkt in debug und nie eine Verknüpfung"),
    "gamecrash.pack": (GONE, "eigene Zwischendatei"),
    "gui.App._clear_crash_logs": (GONE, "Papierkorb, nach Rückfrage, eigene Protokolle"),
    "gui.App.open_case_file": (GONE, "Fall aus dem Archiv zurück"),
    "gui.App.to_archive": (GONE, "Fall ins Archiv"),
    "gui.App.delete_cases": (GONE, "Papierkorb, nach Rückfrage mit allen Titeln"),
    "gui.App.discard_case": (GONE, "Papierkorb, nach Rückfrage"),
    "journal.Journal.case_dir": (GONE, "gibt dem eigenen Debug-Ordner seinen Titel"),
    "reposync.Store.save": (GONE, "ersetzt den eigenen Stand, erst vollständig geschrieben"),
    "rulelab.Store.save": (GONE, "ersetzt den eigenen Stand, erst vollständig geschrieben"),
    "suggest.write": (GONE, "ersetzt den Vorschlag, erst vollständig geschrieben"),
    "suggest.move": (GONE, "Vorschlag ins Archiv oder zurück"),
    "sweep.State.save": (GONE, "ersetzt den eigenen Stand, erst vollständig geschrieben"),
    "testmod.TestMod.remove_file": (GONE, "verschiebt eine Datei der Testmod ins Archiv, bleibt im Ordner (TestMod.place)"),
    "testplan.Plan.__init__": (GONE, "legt einen unlesbaren Testplan zur Seite"),
    "winhelp.recycle": (GONE, "der Papierkorb selbst, nie endgültig, nie eine Verknüpfung"),
}

PROGRAMS = {"subprocess": {"run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput"}, "os": {"system", "popen", "startfile", "execv", "execve", "execl", "spawnv", "spawnl", "posix_spawn"}, "webbrowser": {"open", "open_new", "open_new_tab", "get"}}
ONLINE = {"urlopen", "urlretrieve", "build_opener", "OpenerDirector", "HTTPConnection", "HTTPSConnection", "create_connection", "socket", "SMTP", "FTP", "HTTPRedirectHandler"}
WINDOWS = {"ShellExecuteW": START, "ShellExecuteExW": START, "CreateProcessW": START, "WinExec": START, "SHFileOperationW": GONE, "DeleteFileW": GONE}


def full(n) -> str:
    return n.id if isinstance(n, ast.Name) else f"{full(n.value)}.{n.attr}" if isinstance(n, ast.Attribute) else "?"


def kinds(node) -> set[str]:
    """Was dieser eine Knoten tut."""
    out = set()
    if isinstance(node, ast.Attribute):                      # schon der Name zählt, auch ohne direkten Aufruf
        base, last = full(node).split(".")[0], node.attr
        if last in PROGRAMS.get(base, ()):
            out.add(START)
        if last in ONLINE and base in ("urllib", "http", "socket", "smtplib", "ftplib"):
            out.add(NET)
        if last in WINDOWS:
            out.add(WINDOWS[last])
    if isinstance(node, ast.ImportFrom) and node.module in (*PROGRAMS, "urllib.request", "http.client", "socket", "shutil", "pickle", "marshal"):
        out.add(CODE)                                        # so eingebunden sähe der Wächter die Aufrufe nicht
    if isinstance(node, ast.Import) and any(a.name in ("pickle", "marshal", "shelve") or a.asname and a.name.split(".")[0] in PROGRAMS for a in node.names):
        out.add(CODE)
    if isinstance(node, ast.Call):
        name = full(node.func)
        base, last = name.split(".")[0], name.split(".")[-1]
        if name in ("eval", "exec", "__import__", "compile"):
            out.add(CODE)
        if any(k.arg == "shell" for k in node.keywords):
            out.add(CODE)
        if last in ("unlink", "rmdir", "rmtree", "removedirs", "rename", "renames", "recycle") or name in ("os.remove", "os.replace", "shutil.move") or last == "replace" and len(node.args) == 1 and not node.keywords and base != "dataclasses":
            out.add(GONE)
    return out


def found(source: str, module: str) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}

    def walk(node, where):
        for c in ast.iter_child_nodes(node):
            for k in kinds(c):
                out.setdefault(".".join([module, *where]), set()).add(k)
            walk(c, [*where, c.name] if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else where)
    walk(ast.parse(source), [])
    return out


class Watch(unittest.TestCase):
    maxDiff = None

    def test_every_place_is_listed_with_a_reason(self):
        real = {}
        for f in (*ROOT.glob("*.py"), *ROOT.glob("*.pyw")):
            real |= found(f.read_text(encoding="utf-8"), f.stem)
        self.assertEqual({k: sorted(v) for k, v in real.items()}, {k: [kind] for k, (kind, _) in PLACES.items()},
                         "Neue oder weggefallene Stelle: bitte prüfen und in PLACES nachtragen, siehe SICHERHEIT.md")
        self.assertTrue(all(len(why) > 5 for _, why in PLACES.values()))

    def test_it_really_sees_them(self):
        for line, want in (("subprocess.run(x)", START), ("go = os.startfile", START), ("urllib.request.urlopen(x)", NET), ("(http.client.HTTPSConnection if a else b)(c)", NET), ("p.unlink()", GONE), ("shutil.rmtree(x)", GONE),
                           ("new.replace(old)", GONE), ("eval(x)", CODE), ("import pickle", CODE), ("from subprocess import run", CODE), ("f(x, shell=True)", CODE), ("dll.ShellExecuteW(1)", START), ("import subprocess as s", CODE)):
            self.assertEqual(found(f"def a():\n    {line}", "m"), {"m.a": {want}}, line)
        for line in ("text.replace('a', 'b')", "items.remove(3)", "p.write_text('x')", "dataclasses.replace(p)", "self.eval('x')"):
            self.assertEqual(found(line, "m"), {}, line)


class Limits(unittest.TestCase):
    def test_claude_only_reads(self):
        new = "--restricted x\n--strict-mcp-config\n--tools <tools...>\n--allowedTools\n--setting-sources"
        got = guard.claude(["claude"], True, new)
        self.assertEqual(got, ["--restricted", "--strict-mcp-config", "--tools", guard.READ, "--disallowedTools", guard.NEVER])
        self.assertEqual(guard.claude(["claude"], False, new)[-4:], ["--tools", "", "--disallowedTools", f"{guard.READ},{guard.NEVER}"])
        old = guard.claude(["claude"], True, "--allowedTools\n--disallowedTools")      # ältere Fassung: ohne unbekannte Schalter, Schreiben bleibt verboten
        self.assertEqual(old, ["--allowedTools", guard.READ, "--disallowedTools", guard.NEVER])
        self.assertEqual(guard.claude(["claude"], False, ""), ["--disallowedTools", f"{guard.READ},{guard.NEVER}"])
        for word in ("Bash", "Edit", "Write", "WebFetch"):
            self.assertIn(word, guard.NEVER.split(","))

    def test_help_is_asked_once(self):
        guard._help.clear()
        with mock.patch.object(guard.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "--restricted", "")) as run:
            guard.claude(["x"], True)
            guard.claude(["x"], True)
        self.assertEqual(run.call_count, 1)
        guard._help.clear()
        with mock.patch.object(guard.subprocess, "run", side_effect=OSError):
            self.assertIn("--disallowedTools", guard.claude(["x"], True))
        guard._help.clear()

    def test_folder_names_are_no_commands(self):
        dirs = ["C:/Spiele/Stellaris", "C:/A & B", ""]
        self.assertEqual(guard.folders(["cmd", "/c", "claude.cmd"], dirs), dirs[:1])
        self.assertEqual(guard.folders(["claude.exe"], dirs), dirs[:2])

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_programs_of_windows_by_their_full_path(self):
        for name in ("tasklist.exe", "wevtutil.exe", "powershell.exe"):
            self.assertTrue(Path(guard.system(name)).is_file(), name)

    def test_no_endless_zip(self):
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("meta", b"0" * 5000)
        with zipfile.ZipFile(raw) as z:
            self.assertEqual(len(guard.member(z, "meta", 5000)), 5000)
            with self.assertRaises(KeyError):
                guard.member(z, "meta", 4999)

    def test_unpacked_save_has_a_limit(self):
        with tempfile.TemporaryDirectory() as d:
            save = Path(d) / "a.sav"
            with zipfile.ZipFile(save, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("gamestate", b"0" * 5000)
            files = casefiles.CaseFiles(Path(d) / "faelle")
            files.sync("2026-01-01_000000", [save])
            with mock.patch.object(guard, "LARGE", 100):
                self.assertEqual(files.unpack("2026-01-01_000000"), [])
            self.assertEqual(len(files.unpack("2026-01-01_000000")), 1)

    def test_testmod_stays_in_its_folder(self):
        tm = testmod.TestMod.__new__(testmod.TestMod)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(tm.place(Path(d), "common/a.txt"), (Path(d) / "common" / "a.txt").resolve())
            for bad in ("../a.txt", "common/../../a.txt", str(Path(d).parent / "x.txt")):
                with self.assertRaises(ValueError):
                    tm.place(Path(d), bad)

    def test_only_text_and_pictures_are_opened(self):
        self.assertEqual([guard.is_text(Path(x)) for x in ("a.txt", "b.GUI", "c.dds", "d.exe", "e.bat", "f.lnk", "g", "h.txt.cmd")], [True] * 3 + [False] * 5)

    def test_attachment_never_replaces_another_file(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.txt").write_bytes(b"meins")
            with mock.patch.object(pullcase.online, "read", lambda *a: b"neu"):
                part = pullcase.Part("a.txt", "https://x", False)
                self.assertEqual(pullcase.load([part], Path(d))[0], [Path(d) / "a_2.txt"])
                self.assertEqual(pullcase.load([part], Path(d))[0], [Path(d) / "a_2.txt"])      # dieselbe noch einmal: nichts Neues
            self.assertEqual((Path(d) / "a.txt").read_bytes(), b"meins")

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_links_are_never_recycled(self):
        with tempfile.TemporaryDirectory() as d:
            real, link = Path(d) / "echt", Path(d) / "verweis"
            real.mkdir()
            (real / "x.txt").write_text(json.dumps(1), encoding="utf-8")
            import _winapi
            _winapi.CreateJunction(str(real), str(link))
            self.assertFalse(winhelp.recycle([link]))
            self.assertTrue(link.is_junction() and (real / "x.txt").is_file())


if __name__ == "__main__":
    unittest.main()
