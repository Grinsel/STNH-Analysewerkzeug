"""
Debug-Protokoll: Jeder Arbeitsschritt eines Falls wird mit Zeitstempel in debug/<Fall>/ festgehalten.

  debug/letzte.txt          zuletzt bearbeiteter Fall (Zeit, Fall-ID, Titel, Ordner)
  debug/index.md            eine Zeile je Schritt, alle Fälle
  debug/fehler.log          Programmfehler mit Traceback
  debug/<Fall>/verlauf.md   Schritte mit Kennzahlen und Text
  debug/<Fall>/uebersicht.md   eine Zeile je Runde: Analyse, Rückfragen, Testergebnisse
  debug/<Fall>/NN_Rk_name.txt  große Inhalte (Prompts, KI-Antworten …), k = Runde
  debug/<Fall>/status.log   Statusmeldungen aus der Fehlersuche und dem Bugreport

Was im Werkzeug angeklickt wurde, steht getrennt davon in debug/_laeufe (activity.py).

<Fall> ist die Fall-ID mit Titel, z. B. 2026-12-23_162455_Planet_Killer_Super_Bio_Infest_0.

So kann man (oder Claude) später genau nachlesen, was das Werkzeug gesehen, gefragt und geantwortet hat.
"""
from __future__ import annotations

import json
import re
import shutil
import time
from pathlib import Path


class Journal:
    def __init__(self, app_dir: Path, version: str = ""):
        self.version = version   # Version des Werkzeugs, steht bei jedem Programmfehler
        self.base = Path(app_dir) / "debug"
        self.titles: dict[str, str] = {}                # Fall-ID -> Titel (setzt das Werkzeug, siehe name)

    def name(self, case_id: str, title: str) -> None:
        """Titel eines Falls merken, bevor sein Ordner entsteht. Je Fall einer, sonst bekäme ein neuer Fall den des vorigen."""
        if case_id:
            self.titles[case_id] = title

    def case_dir(self, case_id: str) -> Path:
        """Ordner des Falls. Der Titel hängt am Namen; gefunden wird er immer über die Fall-ID davor."""
        if not case_id:
            d = self.base / "_ohne_fall"
            d.mkdir(parents=True, exist_ok=True)
            return d
        found = sorted((p for p in self.base.glob(case_id + "*") if p.is_dir()), key=lambda p: -len(p.name))
        title = self.titles.get(case_id, "")
        slug = "" if title in ("", "Fall") or re.fullmatch(r"[\d. :]+", title) else re.sub(r"[^\w\-]+", "_", title).strip("_")[:50].rstrip("_")
        want = self.base / (case_id + ("_" + slug if slug else ""))
        if not found:
            want.mkdir(parents=True, exist_ok=True)
            return want
        if found[0].name == case_id and slug:           # bisher ohne Titel angelegt
            try:
                return found[0].rename(want)
            except OSError:                             # Ordner gerade geöffnet -> Name bleibt vorerst
                pass
        return found[0]

    # ---------- Runden ----------
    def _rounds(self, d: Path) -> list[dict]:
        try:
            return json.loads((d / "runden.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        try:                                            # Fall aus einer Version vor 1.4: Runden nachtragen
            text = (d / "verlauf.md").read_text(encoding="utf-8")
        except OSError:
            return []
        return [{"nr": i, "zeit": t, "art": "Analyse" if a == "Analyse" else "Rückfrage", "text": "", "tests": []}
                for i, (t, a) in enumerate(re.findall(r"^## (\S+ \S+) – KI (Analyse|Rückfrage) \(", text, re.M), 1)]

    def _save_rounds(self, case_id: str, d: Path, rounds: list[dict]) -> None:
        (d / "runden.json").write_text(json.dumps(rounds, ensure_ascii=False, indent=1), encoding="utf-8")
        one = lambda s: re.sub(r"\s+", " ", s).replace("|", "/")[:300]
        out = [f"# {self.titles.get(case_id) or d.name}", "", "| Runde | Zeit | Was | Frage / Auftrag | Ergebnis und Tests |",
               "|---|---|---|---|---|"]
        for r in rounds:
            res = "; ".join(x for x in [r.get("ergebnis", "")] + r.get("tests", []) if x)
            out.append(f"| {r['nr']} | {r['zeit']} | {r['art']} | {one(r.get('text', ''))} | {one(res)} |")
        out += ["", "Dateien einer Runde: NN_R<Runde>_… · Reihenfolge aller Schritte: verlauf.md"]
        (d / "uebersicht.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    def start_round(self, case_id: str, kind: str, text: str = "") -> int:
        """Neue Runde (Analyse oder Rückfrage). Ab hier tragen die Dateien des Falls ihre Nummer."""
        try:
            d = self.case_dir(case_id)
            rounds = self._rounds(d)
            rounds.append({"nr": len(rounds) + 1, "zeit": time.strftime("%Y-%m-%d %H:%M"), "art": kind,
                           "text": text, "tests": []})
            self._save_rounds(case_id, d, rounds)
            return len(rounds)
        except OSError:
            return 0

    def note_round(self, case_id: str, result: str = "", test: str = "") -> None:
        """Ergebnis oder Testergebnis zur laufenden Runde eintragen."""
        try:
            d = self.case_dir(case_id)
            rounds = self._rounds(d)
            if not rounds:
                return
            if result:
                rounds[-1]["ergebnis"] = result
            if test:
                rounds[-1].setdefault("tests", []).append(test)
            self._save_rounds(case_id, d, rounds)
        except OSError:
            pass

    def _next_no(self, d: Path) -> int:
        nums = [int(m.group(1)) for p in d.glob("*_*") if (m := re.match(r"(\d+)_", p.name))]
        return max(nums, default=0) + 1

    def log(self, case_id: str, step: str, text: str = "", files: dict[str, str] | None = None,
            meta: dict[str, str] | None = None, copy: Path | None = None) -> None:
        try:
            d = self.case_dir(case_id)
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            lines = [f"\n## {ts} – {step}"]
            for k, v in (meta or {}).items():
                if v not in ("", None):
                    lines.append(f"- {k}: {v}")
            n = self._next_no(d)
            k = len(self._rounds(d)) if files else 0
            for name, content in (files or {}).items():
                if content is None:
                    continue
                fn = f"{n:02d}_{f'R{k}_' if k else ''}{name}"
                (d / fn).write_text(content, encoding="utf-8")
                lines.append(f"- Datei: {fn} ({len(content)} Zeichen)")
                n += 1
            if copy and Path(copy).is_file():
                fn = f"{n:02d}_{Path(copy).name}"
                shutil.copy2(copy, d / fn)
                lines.append(f"- Datei: {fn}")
            if text.strip():
                lines += ["", text.strip()]
            with (d / "verlauf.md").open("a", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            with (self.base / "index.md").open("a", encoding="utf-8") as fh:
                fh.write(f"{ts}  {case_id or '_ohne_fall'}  {step}\n")
            (self.base / "letzte.txt").write_text(
                f"Zeit: {ts}\nFall: {case_id or '_ohne_fall'}\nTitel: {self.titles.get(case_id, '')}\nSchritt: {step}\nOrdner: {d}\n",
                encoding="utf-8")
        except OSError:
            pass                                    # Protokoll darf das Werkzeug nie stören

    def status(self, case_id: str, msg: str) -> None:
        try:
            d = self.case_dir(case_id)
            with (d / "status.log").open("a", encoding="utf-8") as fh:
                fh.write(time.strftime("%Y-%m-%d %H:%M:%S") + "  " + msg + "\n")
        except OSError:
            pass

    def error(self, case_id: str, text: str) -> None:
        try:
            self.base.mkdir(parents=True, exist_ok=True)
            with (self.base / "fehler.log").open("a", encoding="utf-8") as fh:
                fh.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')}  Version {self.version or '?'}, Fall {case_id or '-'}\n{text}\n")
        except OSError:
            pass
        self.log(case_id, "Programmfehler", text)
