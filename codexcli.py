"""
ChatGPT über Codex, das Programm von OpenAI. Es bekommt dieselben Grenzen wie Claude Code: nur lesen, nur in Mod, Spiel und Fallordner, nichts aus Einstellungen oder Anweisungen im Mod-Ordner.

  find     wo liegt codex.exe? Nie über eine .cmd-Datei: cmd.exe läse dort die Schalter mit
  state    ist es da, angemeldet und sicher? Leer = ja. Gefragt wird dafür keine KI
  proof    die Probe aufs Exempel, bevor zum ersten Mal gefragt wird: Lässt die Sandbox wirklich nur den erlaubten Ordner lesen und nichts schreiben? Mit zwei leeren Ordnern, ohne Anfrage
  args     die Schalter für eine Anfrage
  Reader   liest die Ereignisse mit. Benutzt Codex trotz allem etwas anderes als die Kommandozeile in der Sandbox, endet die Anfrage sofort

Befehle führt Codex nur in der Sandbox von Windows aus („mxc“, ab Windows 11 24H2). Die älteren Arten richten Konten auf dem PC ein oder sperren fremde Ordner nicht, darum benutzt das Werkzeug sie nicht.
Anmelden macht der Nutzer selbst mit „codex login“. Die Anmeldung fasst das Werkzeug nicht an.
Beschreibung: https://learn.chatgpt.com/docs/non-interactive-mode.md und https://learn.chatgpt.com/docs/permissions.md (nachgesehen am 30.12.2026)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ID = "chatgpt"
MISSING, SIGNED_OUT, UNSAFE = "missing", "signed_out", "unsafe"
BOX, NAME = "mxc", "argus"                       # Art der Sandbox, Name des Rechteprofils
WAIT = 60                                        # Sekunden für eine Probe
# Alles, was an der Sandbox vorbei etwas tun, laden oder steuern könnte. Gilt auch für Funktionen, die erst später dazukommen
OFF = re.compile(r"browser|computer|\bapps?(?:_|$)|plugin|mcp|image_gen|view_image|agent|hook|skill|remote|voice|realtime|automation|goal|memor|worktree|daemon|workspace_dep|tool_suggest|cloud|chronicle", re.I)
FINE = {"agent_message", "reasoning", "command_execution", "todo_list", "plan_update", "error"}      # was in einer Antwort vorkommen darf
_seen: dict[tuple, str] = {}


class Blocked(RuntimeError):
    """Codex wollte etwas tun, das es hier nicht darf. Der Text ist fertig für die Anzeige."""


def _flags() -> int:
    return subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


def find() -> str:
    """Voller Pfad, leer = nicht da."""
    got = shutil.which("codex") or ""
    if got.lower().endswith(".exe"):
        return got
    bases = [Path(got).parent / "node_modules" / "@openai"] if got else []      # über npm: neben der .cmd-Datei
    bases.append(Path(os.environ.get("LOCALAPPDATA") or "?") / "OpenAI" / "Codex" / "bin")      # die App und der Installer von OpenAI
    for base in bases:
        try:
            found = sorted((p for p in base.rglob("codex.exe") if p.is_file()), key=lambda p: p.stat().st_mtime, reverse=True)
        except OSError:
            continue
        if found:
            return str(found[0])
    return ""


def _run(exe: str, args: list[str], cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([exe, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=WAIT, stdin=subprocess.DEVNULL, creationflags=_flags())


def toml(text: str) -> str:
    """Eine Zeichenkette für einen Schalter. Einfache Anführungszeichen lassen alles stehen, darin geht nur eines nicht: ein Anführungszeichen."""
    return json.dumps(text, ensure_ascii=False)


def rights(folders: list[str]) -> list[str]:
    """Nur diese Ordner, nur lesen. „:minimal“ sind die Programme von Windows selbst. Ein Netz gibt es darin nicht."""
    rows = ", ".join([f'":minimal" = "read"', *(f'{toml(Path(d).as_posix())} = "read"' for d in dict.fromkeys(folders) if d)])
    return ["-c", f"windows.sandbox={toml(BOX)}", "-c", f"permissions.{NAME}.filesystem={{{rows}}}", "-c", f"permissions.{NAME}.network.enabled=false"]


def proof(exe: str) -> bool:
    """Hält die Sandbox auf diesem PC? Lesen im erlaubten Ordner muss gehen, daneben lesen und überhaupt schreiben nicht."""
    with tempfile.TemporaryDirectory(prefix="argus_probe_", ignore_cleanup_errors=True) as d:
        mine, other = Path(d) / "erlaubt", Path(d) / "fremd"
        for folder in (mine, other):
            folder.mkdir()
            (folder / "probe.txt").write_text(folder.name, encoding="ascii")

        def ask(command: str) -> str:
            got = _run(exe, [*rights([str(mine)]), "sandbox", "--permission-profile", NAME, "--", "cmd.exe", "/d", "/c", command], str(mine))
            return got.stdout
        try:
            if "erlaubt" not in ask("type probe.txt"):
                return False
            if "fremd" in ask(f'type "{other / "probe.txt"}"'):
                return False
            ask("echo x> neu.txt")
            ask(f'echo x> "{other / "neu.txt"}"')
        except (OSError, subprocess.SubprocessError):
            return False
        return not (mine / "neu.txt").exists() and not (other / "neu.txt").exists()


def state(exe: str | None = None) -> str:
    """Leer = bereit. Die Probe läuft je Fassung des Programms einmal in dieser Sitzung, die Anmeldung wird jedes Mal nachgesehen."""
    exe = find() if exe is None else exe
    if not exe:
        return MISSING
    try:
        key = exe, Path(exe).stat().st_mtime
        if key not in _seen:
            _seen[key] = "" if sys.platform == "win32" and proof(exe) else UNSAFE
        return _seen[key] or ("" if _run(exe, ["login", "status"]).returncode == 0 else SIGNED_OUT)
    except (OSError, subprocess.SubprocessError):
        return MISSING


def switched_off(listed: str) -> list[str]:
    """Aus „codex features list“ alles, was nicht gebraucht wird."""
    rows = [line.split() for line in listed.splitlines()]
    return [r[0] for r in rows if len(r) >= 2 and r[-1] == "true" and OFF.search(r[0])]


def args(exe: str, cwd: str, folders: list[str], images: list[str], features: str | None = None) -> list[str]:
    """Ohne die eigene Einstellungsdatei des Nutzers und ohne Regeln, darum gelten nur diese Rechte. Der Auftrag kommt über die Standardeingabe."""
    if features is None:
        features = _run(exe, ["features", "list"]).stdout
    out = [exe, *rights([cwd, *folders])]
    for key, value in (("default_permissions", toml(NAME)), ("approval_policy", '"never"'), ("web_search", '"disabled"'), ("project_doc_max_bytes", "0"), ("skills.include_instructions", "false"),
                       ("skills.bundled.enabled", "false"), ("shell_environment_policy.inherit", '"core"')):
        out += ["-c", f"{key}={value}"]
    for name in switched_off(features):
        out += ["--disable", name]
    out += ["exec", "--ignore-user-config", "--ignore-rules", "--ephemeral", "--skip-git-repo-check", "--json", "--color", "never", "-C", cwd]
    for p in images:
        out += ["-i", p]
    return out + ["--", "-"]


def words(prompt: str) -> str:
    """Die Aufträge nennen die Werkzeuge von Claude. Hier gibt es nur die Kommandozeile."""
    return (prompt.replace("mit Read/Grep/Glob", "in PowerShell (nur lesen, zum Beispiel Select-String und Get-Content)").replace("mit dem Read-Werkzeug ", "").replace("mit Grep und Read ", "in PowerShell mit Select-String und Get-Content ")
            .replace("mit Grep ", "mit Select-String ").replace("mit Read nur Ausschnitte (offset und limit)", "mit Get-Content nur Ausschnitte").replace("(mit Read ansehen)", "(liegt dieser Anfrage bei)"))


class Reader:
    """Zeile für Zeile, was „codex exec --json“ meldet."""

    def __init__(self, show=lambda text: None):
        self.show, self.answer, self.error, self.turns = show, "", "", 0
        self.usage = {"in": 0, "out": 0, "cached": 0}

    def line(self, raw: str) -> None:
        try:
            d = json.loads(raw)
        except ValueError:
            return
        if not isinstance(d, dict):
            return
        what, item = str(d.get("type") or ""), d.get("item") if isinstance(d.get("item"), dict) else {}
        kind = str(item.get("type") or item.get("item_type") or "")
        if what.startswith("item.") and kind and kind not in FINE:
            raise Blocked(f"Codex wollte etwas benutzen, das es hier nicht darf ({kind}). Die Anfrage wurde beendet.")
        if what == "item.completed" and kind == "agent_message" and str(item.get("text") or "").strip():
            self.answer = str(item["text"])                  # die letzte zählt, davor meldet es nur, was es gerade tut
            self.show(self.answer + "\n")
        elif kind == "command_execution" and what == "item.completed":
            self.turns += 1
        elif what == "turn.completed":
            self.error = ""                                  # zwischendurch gemeldete Aussetzer („Reconnecting …“) zählen nicht, wenn es am Ende geklappt hat
            u = d.get("usage") if isinstance(d.get("usage"), dict) else {}
            for k, name in (("in", "input_tokens"), ("out", "output_tokens"), ("cached", "cached_input_tokens")):
                self.usage[k] += u.get(name) if isinstance(u.get(name), int) else 0
        elif what in ("turn.failed", "error"):
            e = d.get("error")
            self.error = str((e.get("message") if isinstance(e, dict) else e) or d.get("message") or "Codex meldet einen Fehler ohne Text.")[:800]
