"""
Baut aus den Anleitungen eine kleine Webseite: anleitung/*.md (Deutsch) und anleitung/<Sprache>/*.md.

  python guidesite.py <Zielordner>

  page      eine Seite je Sprache und Stufe, zum Beispiel fr/experte.html, mit Inhaltsverzeichnis, Umschalter für Stufe und Sprache
  search    dazu je Sprache eine Datei mit allen Abschnitten aller drei Stufen, darin sucht seite.js im Browser
  index     wählt beim ersten Besuch die Sprache des Browsers

Die .md-Dateien sind die einzige Quelle, hier steht kein Text aus ihnen. Fehlt eine Übersetzung, zeigt die Seite die englische und sagt das.
Aussehen, Skript und die wenigen eigenen Wörter liegen in anleitung/seite. Die Seite lädt nichts von anderen Servern, das verbietet sie auch dem Browser (POLICY).
Läuft auf GitHub und von Hand, das Werkzeug selbst braucht die Datei nicht.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

import ourrepo

ROOT = Path(__file__).resolve().parent
GUIDES, OWN = ROOT / "anleitung", ROOT / "anleitung" / "seite"
LEVELS = {"anfaenger": "Anfänger", "fortgeschritten": "Fortgeschritten", "experte": "Experte"}
BUILT_ON = {"experte": "fortgeschritten"}         # diese Anleitung ergänzt nur die andere, deren Kapitel stehen darum mit im Inhaltsverzeichnis
LANGUAGES = {"de": "Deutsch", "en": "English", "fr": "Français", "fi": "Suomi", "es": "Español", "it": "Italiano", "pt": "Português (Brasil)", "pl": "Polski", "ru": "Русский", "cy": "Cymraeg"}      # Reihenfolge der Auswahl. Klingonisch hat keine eigene Anleitung
HOME, REPORTS = ourrepo.HOME, ourrepo.PAGES + "/stnh-reports/"
POLICY = "default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'"
AI_MADE = "Mit KI übersetzt, nicht von Muttersprachlern geprüft."


def anchor(head: str) -> str:
    """So macht GitHub aus einer Überschrift das Ziel eines Links."""
    return re.sub(r"[^\w\- ]", "", plain(head).lower()).replace(" ", "-")


def plain(s: str) -> str:
    """Ohne Auszeichnung."""
    s = re.sub(r"!\[([^\]]*)\]\([^)]*\)", "", s)
    return re.sub(r"\*\*(.+?)\*\*", r"\1", re.sub(r"\[([^\]]+)\]\([^)\s]+\)", r"\1", s)).replace("`", "").strip()


class Guide:
    """Eine Anleitung: Überschriften, Abschnitte für die Suche und HTML."""

    def __init__(self, file: Path, lang: str, level: str):
        self.file, self.lang, self.level = file, lang, level
        self.lines = file.read_text(encoding="utf-8").splitlines()
        self.heads: list[tuple[int, str, str]] = []          # (Ebene, Text, Sprungmarke)
        seen: dict[str, int] = {}
        for line in self.lines:
            if m := re.match(r"(#{1,3}) (.+)", line):
                a = anchor(m[2])
                n = seen[a] = seen.get(a, -1) + 1
                self.heads.append((len(m[1]), plain(m[2]), f"{a}-{n}" if n else a))

    @property
    def title(self) -> str:
        return self.heads[0][1]

    def parts(self) -> list[tuple[str, str, str]]:
        """(Überschrift, Sprungmarke, Text) je Abschnitt."""
        out, i = [], -1
        for line in self.lines:
            if re.match(r"#{1,3} ", line):
                i += 1
                out.append([self.heads[i][1], self.heads[i][2] if i else "", []])
            elif out and not re.fullmatch(r"[-| :]*", line) and not contents(line):
                out[-1][2].append(plain(re.sub(r"^\s*(?:[-*>]|\d+\.)\s+", "", line)).replace("|", " ").strip())
        return [(h, a, " ".join(" ".join(t).split())) for h, a, t in out]


def contents(line: str) -> bool:
    """Zeile des Inhaltsverzeichnisses. Das steht auf der Seite daneben."""
    return bool(re.fullmatch(r"- \[[^\]]+\]\(#[^)]+\)", line))


class Writer:
    """Macht HTML aus dem Markdown, das die Anleitungen benutzen: Überschriften, Absätze, Listen, Tabellen, Bilder, fett, Code und Links."""

    def __init__(self, guide: Guide, link, image):
        """link(Ziel) und image(Pfad) geben die Adresse auf der Seite"""
        self.g, self.link, self.image = guide, link, image

    def inline(self, s: str) -> str:
        kept: list[str] = []

        def keep(x: str) -> str:
            kept.append(x)
            return f"\0{len(kept) - 1}\0"
        s = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{html.escape(m[1])}</code>"), s.replace("\0", ""))
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: keep(self._a(m[2])) + m[1] + keep("</a>"), s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False))
        while "\0" in s:
            s = re.sub(r"\0(\d+)\0", lambda m: kept[int(m[1])], s)
        return s

    def _a(self, to: str) -> str:
        away = to.startswith("https://")
        return f'<a href="{html.escape(to if away else self.link(to), quote=True)}"{" rel=" + chr(34) + "noopener" + chr(34) if away else ""}>'

    def write(self) -> str:
        out: list[str] = []
        lines, i, n = [x for x in self.g.lines if not contents(x)], 0, -1
        while i < len(lines):
            line = lines[i]
            if m := re.match(r"(#{1,3}) (.+)", line):
                n += 1
                level, text, mark = self.g.heads[n]
                out.append(f'<h{level} id="{html.escape(mark, quote=True)}">{self.inline(m[2])}' + (f'<a class="here" href="#{urllib.parse.quote(mark)}" aria-label="#">#</a>' if n else "") + f"</h{level}>")
                i += 1
            elif m := re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip()):
                src = html.escape(self.image(m[2]), quote=True)
                out.append(f'<a class="shot" href="{src}"><img src="{src}" alt="{html.escape(m[1], quote=True)}" loading="lazy"></a>')
                i += 1
            elif line.startswith("> "):
                out.append(f'<p class="note">{self.inline(line[2:])}</p>')
                i += 1
            elif line.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                    i += 1
                head, body = rows[0], rows[2:]
                out.append('<div class="wide"><table><thead><tr>' + "".join(f"<th>{self.inline(c)}</th>" for c in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
            elif re.match(r"(-|\d+\.) ", line):
                j = i
                while j < len(lines) and (re.match(r"(-|\d+\.) |\s+\S", lines[j])):
                    j += 1
                out.append(self._list(lines[i:j]))
                i = j
            elif line.strip():
                j = i
                while j < len(lines) and lines[j].strip() and not re.match(r"#{1,3} |[-|!>]|\d+\. ", lines[j]):
                    j += 1
                j = max(j, i + 1)
                out.append(f"<p>{self.inline(' '.join(lines[i:j]))}</p>")
                i = j
            else:
                i += 1
        return "\n".join(out)

    def _list(self, lines: list[str]) -> str:
        kind = "ul" if lines[0].startswith("-") else "ol"
        items: list[tuple[str, list[str]]] = []
        for k, line in enumerate(lines):
            if m := re.match(r"(?:-|\d+\.) (.*)", line):
                if (kind == "ul") != line.startswith("-"):       # daneben beginnt eine andere Liste
                    return self._items(kind, items) + self._list(lines[k:])
                items.append((m[1], []))
            else:
                items[-1][1].append(line)
        return self._items(kind, items)

    def _items(self, kind: str, items: list[tuple[str, list[str]]]) -> str:
        out = []
        for text, more in items:
            said, inner = self.inline(text), ""
            deep = min((len(x) - len(x.lstrip()) for x in more), default=0)
            block: list[str] = []
            for x in [y[deep:] for y in more] + [""]:
                if re.match(r"(-|\d+\.) |\s+\S", x) and (block or not x.startswith(" ")):
                    block.append(x)
                    continue
                if block:
                    inner += self._list(block)
                    block = []
                if x.strip():
                    inner += f"<p>{self.inline(x.strip())}</p>"
            out.append(f"<li>{said}{inner}</li>")
        return f"<{kind}>{''.join(out)}</{kind}>"


class Site:
    def __init__(self, guides: Path = GUIDES):
        self.folder = guides
        self.words = json.loads((OWN / "seite.json").read_text(encoding="utf-8"))
        table = json.loads((ROOT / "sprachen.json").read_text(encoding="utf-8"))
        self.tool = {"en": {k: v["en"] for k, v in table.items()}, "fi": {k: v["fi"] for k, v in table.items()}, "de": {}} | {c: json.loads((ROOT / "sprachen" / f"{c}.json").read_text(encoding="utf-8")) for c in LANGUAGES if c not in ("de", "en", "fi")}
        self.guides: dict[tuple[str, str], Guide] = {}
        for lang in LANGUAGES:
            for level in LEVELS:
                f = guides / (f"{level}.md" if lang == "de" else f"{lang}/{level}.md")
                if f.is_file():
                    self.guides[lang, level] = Guide(f, lang, level)
        self.version = re.search(r'^VERSION = "([\d.]+)"', (ROOT / "gui.py").read_text(encoding="utf-8"), re.M)[1]
        self.stamp = hashlib.sha256(b"".join(f.read_bytes() for f in (OWN / "style.css", OWN / "seite.js"))).hexdigest()[:10]

    def guide(self, lang: str, level: str) -> Guide:
        """Fehlt sie in dieser Sprache, die englische, sonst die deutsche."""
        return next(self.guides[c, level] for c in (lang, "en", "de") if (c, level) in self.guides)

    def say(self, key: str, lang: str) -> str:
        return html.escape(self.words[key].get(lang) or self.words[key]["en"], quote=True)

    def button(self, de: str, lang: str) -> str:
        """Ein Text, den es im Werkzeug auch gibt."""
        return html.escape(self.tool[lang].get(de) or (de if lang == "de" else self.tool["en"][de]), quote=True)

    def link(self, g: Guide, lang: str, to: str) -> str:
        """Verweis aus einer .md-Datei. Zeigt die Seite dort eine andere Sprache, gäbe es die Sprungmarke nicht, dann geht es an den Anfang."""
        name, _, mark = to.partition("#")
        if not name:
            return "#" + urllib.parse.quote(mark)
        there = (g.file.parent / name).resolve()
        level = there.stem
        if there.suffix != ".md" or level not in LEVELS:
            return f"{HOME}/blob/master/{there.relative_to(ROOT).as_posix()}" + (f"#{mark}" if mark else "")
        fits = self.guide(lang, level).file.resolve() == there
        return f"{level}.html" + (f"#{urllib.parse.quote(mark)}" if mark and fits else "")

    def image(self, g: Guide, to: str) -> str:
        there = (g.file.parent / to).resolve()
        return "../bilder/" + there.relative_to(self.folder.resolve()).as_posix().replace("bilder/", "").replace("/", "_")

    def page(self, lang: str, level: str) -> str:
        g = self.guide(lang, level)
        say = lambda key: self.say(key, lang)
        level_name = lambda x, c=lang: self.button(LEVELS[x], c)
        body = Writer(g, lambda to: self.link(g, lang, to), lambda to: self.image(g, to)).write()
        toc, inside = [], False
        for deep, text, mark in g.heads[1:]:
            a = f'<a href="#{urllib.parse.quote(mark)}">{html.escape(text)}</a>'
            if deep == 2:
                toc.append(("</ul></li>" if inside else "") + f"<li>{a}<ul>")
                inside = True
            else:
                toc.append(f"<li>{a}</li>")
        toc.append("</ul></li>" if inside else "")
        named = lambda key, x: self.say(key, lang).replace("{}", level_name(x))
        before = ""
        if base := BUILT_ON.get(level):
            rows = "".join(f'<li><a href="{base}.html#{urllib.parse.quote(mark)}">{html.escape(text)}</a></li>' for deep, text, mark in self.guide(lang, base).heads if deep == 2)
            before = f'<details class="also" open><summary>{named("also", base)}</summary><ul>{rows}</ul></details><p class="only">{named("only", level)}</p>'
        where = json.dumps([h[2] for h in g.heads], ensure_ascii=False)
        notes = ""
        if g.lang != lang:
            notes += f'<p class="note">{say("fallback")}</p>'
        if g.lang != "de":
            url = f"{HOME}/issues/new?" + urllib.parse.urlencode({"title": f"[Translation] {lang}: {LEVELS[level]}"}, quote_via=urllib.parse.quote)
            notes += f'<p class="note">{self.button(AI_MADE, lang)} <a href="{html.escape(url, quote=True)}" rel="noopener">{self.button("✏ Falschen Text melden …", lang)}</a></p>'
        current = ' aria-current="page"'
        return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="{POLICY}">
<title>{html.escape(g.title)}</title><meta name="description" content="{say("about")}"><meta name="theme-color" content="#14224a"><link rel="icon" href="../argus.png" type="image/png">
<script src="../seite.js?v={self.stamp}"></script><script src="suche.js?v={self.stamp}" defer></script><link rel="stylesheet" href="../style.css?v={self.stamp}">
{"".join(f'<link rel="alternate" hreflang="{c}" href="../{c}/{level}.html">' for c in LANGUAGES if (c, level) in self.guides)}</head>
<body data-lang="{lang}" data-level="{level}" data-heads="{html.escape(where, quote=True)}" data-light="{say("light")}" data-dark="{say("dark")}" data-none="{say("none")}">
<a class="skip" href="#text">{say("skip")}</a>
<header class="top"><div><img class="logo" src="../argus.png" alt="" width="44" height="44"><a class="home" href="anfaenger.html">A.R.G.U.S.<small>{say("about")}</small></a>
<details id="lang"><summary aria-label="{say("language")}"><img src="../flaggen/{lang}.svg" alt="">{LANGUAGES[lang]}</summary><div>{"".join(f'<a href="../{c}/{level}.html" lang="{c}" hreflang="{c}"{current if c == lang else ""}><img src="../flaggen/{c}.svg" alt="">{name}</a>' for c, name in LANGUAGES.items())}</div></details>
<button type="button" id="theme" hidden></button>
<nav aria-label="{say("levels")}">{"".join(f'<a href="{x}.html"{current if x == level else ""}>{level_name(x)}</a>' for x in LEVELS)}</nav></div></header>
<div class="both"><aside><div id="search" hidden><input type="search" id="find" placeholder="{say("search")}" aria-label="{say("search")}" autocomplete="off"><div id="hits" aria-live="polite"></div></div>
<details id="toc" open><summary>{say("contents")}</summary>{before}<ul>{"".join(toc)}</ul></details></aside>
<main id="text">{notes}
{body}
</main></div>
<a class="up" href="#" hidden aria-label="{say("up")}" title="{say("up")}">↑</a>
<footer class="foot"><span>{say("version")} {self.version}</span><a href="{HOME}" rel="noopener">{say("source")}</a><a href="{REPORTS}" rel="noopener">STNH Reports</a><a href="{HOME}/blob/master/{g.file.resolve().relative_to(self.folder.resolve().parent).as_posix()}" rel="noopener">{say("markdown")}</a></footer>
</body></html>
"""

    def search(self, lang: str) -> list[list]:
        """[Stufe, Überschrift, Sprungmarke, Text]"""
        return [[level, h, a, t] for level in LEVELS for h, a, t in self.guide(lang, level).parts()]

    def build(self, out: Path) -> None:
        out.mkdir(parents=True, exist_ok=True)
        for lang in LANGUAGES:
            (out / lang).mkdir(exist_ok=True)
            for level in LEVELS:
                (out / lang / f"{level}.html").write_text(self.page(lang, level), encoding="utf-8")
            names = {x: html.unescape(self.button(name, lang)) for x, name in LEVELS.items()}
            (out / lang / "suche.js").write_text(f"window.GUIDE={json.dumps({'levels': names, 'parts': self.search(lang)}, ensure_ascii=False)}\n", encoding="utf-8")
        for f in ("style.css", "seite.js"):
            shutil.copy2(OWN / f, out / f)
        shutil.copytree(OWN / "flaggen", out / "flaggen", dirs_exist_ok=True)
        shutil.copy2(ROOT / "icons" / "argus-fadenkreuz-128.png", out / "argus.png")
        (out / "bilder").mkdir(exist_ok=True)
        for f in self.folder.rglob("bilder/*.png"):
            shutil.copy2(f, out / self.image(self.guide("de", "anfaenger"), f.resolve().as_posix()).removeprefix("../"))
        links = "".join(f'<li><a href="{c}/anfaenger.html" lang="{c}">{name}</a></li>' for c, name in LANGUAGES.items())
        (out / "index.html").write_text(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="{POLICY}"><title>A.R.G.U.S.</title><link rel="icon" href="argus.png" type="image/png">'
                                        f'<script src="seite.js?v={self.stamp}"></script><link rel="stylesheet" href="style.css?v={self.stamp}"></head><body data-languages="{" ".join(LANGUAGES)}"><main><h1>A.R.G.U.S.</h1><ul>{links}</ul></main></body></html>\n', encoding="utf-8")
        # Danach fragt das Werkzeug, bevor es die Seite öffnet (guide.py)
        (out / "stand.json").write_text(json.dumps({"guide": 1, "version": self.version, "languages": list(LANGUAGES), "levels": list(LEVELS)}), encoding="utf-8")


def main(args: list[str]) -> None:
    site = Site()
    site.build(Path(args[0]))
    print(f"{len(LANGUAGES) * len(LEVELS)} Seiten, davon {len(site.guides)} mit eigenem Text")


if __name__ == "__main__":
    main(sys.argv[1:])
