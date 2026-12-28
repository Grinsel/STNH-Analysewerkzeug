"""
Der Bericht zu einem Fall, ohne ihn in der Oberfläche zu öffnen. Für das Melden mehrerer Fälle auf einmal (reportmany.py).

  compose    aus Feldern und Texten wird ein report.Report. Denselben Weg nimmt der Reiter „Bugreport“ (pages.ReportPage.build), darum ist der Text auf beiden Wegen gleich
  from_case  liest alles aus der Falldatei. Gilt für gemeldete Fälle: Was in ihnen leer ist, bleibt leer, auch beim Öffnen
"""
from __future__ import annotations

import re
from pathlib import Path

import cases as cs
import cleansave
import guard
import hardware
import kinds
import report as rp
import tags


def wants_hardware(kind: str, own: bool | None, said) -> bool:
    """Gehören Grafikkarte und Arbeitsspeicher in den Bericht? own: selbst angehakt oder abgewählt, None = richtet sich nach dem Fehler."""
    return own if own is not None else kind in kinds.HARDWARE if kind else any(hardware.matters(x) for x in said)


def guessed(cause: str, analysis: str, result: str) -> bool:
    """Stammt die Ursache im Bericht aus einer Analyse, die niemand bestätigt hat?"""
    flat = lambda t: " ".join(re.sub(r"[*`#]", "", t).split()).lower()
    said = flat(analysis)
    parts = [p for x in re.split(r"\n\s*\n|\n", cause) if len(p := flat(x)) > 25]
    return result == "unklar" and any(p in said for p in parts)


def compose(fields: dict[str, str], texts: dict[str, str], hw: bool, **more) -> rp.Report:
    """Ohne Benutzernamen in Pfaden, und Bilder heißen im Text so, wie sie hinausgehen. Im Forum und im Repo gilt der englische Titel."""
    v = {k: x.strip() for k, x in fields.items()}
    if not hw:
        v["gpu"] = v["ram"] = ""
    v["title"] = v.pop("title_en", "") or v.get("title", "")
    names = cleansave.neutral([*more.get("screenshots", ()), *more.get("files", ())])
    said = lambda x: cs.private(cleansave.renamed(x, names))
    return rp.Report(**{k: said(x) for k, x in v.items()}, **{k: said(x) for k, x in texts.items()}, **more)


def kept(app, case: str, path: str) -> Path | None:
    """Ein Anhang: die Kopie im Fallordner, sonst die Vorlage. None, wenn es beide nicht mehr gibt."""
    copy = app.files.copies(case).get(str(path))
    return copy or (Path(path) if guard.there(path) else None)


def from_case(app, case: str, d: dict) -> tuple[rp.Report, list[str], str]:
    """(Bericht, Tags, Beitrag im Forum)"""
    rep = d.get("bugreport") if isinstance(d.get("bugreport"), dict) else {}
    said = lambda x: "" if x is None else str(x)
    got, txt = rep.get("vars") or {}, rep.get("txt") or {}
    fields = {k: said(got.get(k)) for k in app.report_page.vars} | dict(zip(("title", "title_en"), cs.titles(rep)))
    texts = {k: said(txt.get(k)) for k in app.report_page.txt}
    kind = rep.get("kind") if rep.get("kind") in kinds.NAMES else ""
    hw = wants_hardware(kind, rep["hardware"] if isinstance(rep.get("hardware"), bool) else None, (fields["title"], fields["title_en"], fields["what_where"], texts["problem"], said(d.get("desc"))))
    files = lambda xs: [p for x in xs or [] if (p := kept(app, case, str(x)))]
    links = rep.get("save_links") if isinstance(rep.get("save_links"), dict) else {}
    r = compose(fields, texts, hw, edition=rep.get("edition") if rep.get("edition") in rp.EDITIONS else "", fix_tested=bool(rep.get("tested")), saves=files(rep.get("saves")), screenshots=files(rep.get("shots")), files=files(rep.get("files")),
                save_links={p: links[x] for x in rep.get("saves") or [] if cs.DISCORD_LINK.fullmatch(said(links.get(x))) and (p := kept(app, case, str(x)))}, guessed=guessed(cs.private(texts["cause"]), said(d.get("analysis")), said(d.get("result"))))
    chosen = cs.tags_of(rep)
    return r, tags.of_case(tags.names(app.cfg), d) if chosen is None else chosen, said(d.get("link"))
