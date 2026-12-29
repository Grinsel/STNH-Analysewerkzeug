"""Webseite aus den Anleitungen (guidesite.py): Verweise, Bilder, Sprungmarken und Suche. Start: python -m unittest discover tests"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import guidesite as gs  # noqa: E402

EMPTY = {"meta", "link", "img", "input", "br"}
# Ein Wort je Sprache, das jemand wohl eintippt, manche ohne Akzent
TYPED = {"de": "Spielstand", "en": "save", "fr": "sauvegarde", "fi": "tallennus", "es": "partida", "it": "salvataggio", "pt": "jogo salvo", "pl": "zapis", "ru": "сохранен", "cy": "gem"}


class Page(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.ids, self.links, self.loads, self.open, self.faults, self.words = [], [], [], [], [], []
        self.feed(text)
        self.close()
        self.faults += self.open

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids += [a["id"]] if "id" in a else []
        self.links += [a["href"]] if tag == "a" else []
        self.loads += [a[k] for k in ("src", "href") if k in a and tag in ("img", "script", "link", "iframe", "source")]
        self.faults += [f"{tag} {k}" for k in a if k.startswith("on") or k == "style"]        # beides verbietet die eigene Richtlinie
        if tag not in EMPTY:
            self.open.append(tag)

    def handle_endtag(self, tag):
        if not self.open or self.open.pop() != tag:
            self.faults.append(f"/{tag}")

    def handle_data(self, data):
        if self.open and self.open[-1] not in ("script", "style"):
            self.words.append(data)


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.site = gs.Site()
        cls.site.build(cls.out)
        cls.pages = {f.relative_to(cls.out).as_posix(): Page(f.read_text(encoding="utf-8")) for f in cls.out.rglob("*.html")}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_one_page_for_every_language_and_level(self):
        self.assertEqual(set(self.pages), {"index.html", *(f"{c}/{x}.html" for c in gs.LANGUAGES for x in gs.LEVELS)})
        self.assertEqual({n: p.faults for n, p in self.pages.items() if p.faults}, {})
        self.assertEqual({n for n, p in self.pages.items() if len(set(p.ids)) < len(p.ids)}, set())

    def test_every_link_picture_and_mark_is_there(self):
        for name, p in self.pages.items():
            here = (self.out / name).parent
            for to in {*p.links, *p.loads}:
                with self.subTest(page=name, to=to):
                    if to.startswith("http"):
                        self.assertIn(to, p.links)                                            # laden darf die Seite von dort nichts
                        self.assertTrue(to.startswith("https://"))
                        continue
                    path, _, mark = to.partition("#")
                    file = (here / path.split("?")[0]).resolve() if path else self.out / name
                    self.assertTrue(file.is_file())
                    if mark:
                        self.assertIn(urllib.parse.unquote(mark), self.pages[file.relative_to(self.out.resolve()).as_posix() if path else name].ids)

    def test_the_expert_reaches_every_chapter_of_the_level_before(self):
        """„Experte“ ergänzt nur „Fortgeschritten“: Jedes Kapitel von dort steht mit einem Klick im Inhaltsverzeichnis, und oben steht ein Kasten."""
        for lang in gs.LANGUAGES:
            chapters = [f"fortgeschritten.html#{urllib.parse.quote(a)}" for deep, _, a in self.site.guide(lang, "fortgeschritten").heads if deep == 2]
            text = (self.out / lang / "experte.html").read_text(encoding="utf-8")
            with self.subTest(lang=lang):
                self.assertEqual(len(chapters), 17)
                box = re.search(r'<details class="also" open>(.*?)</details>', text, re.S)[1]
                self.assertEqual([urllib.parse.unquote(x) for x in re.findall(r'href="([^"]+)"', box)], [urllib.parse.unquote(x) for x in chapters])
                self.assertRegex(text, r'</h1>\n<p class="note">[^\n]*href="fortgeschritten.html"')
                self.assertNotIn("{}", text)
                self.assertTrue(self.site.guide(lang, "experte").lines[2].startswith("> "))       # auch auf GitHub zu sehen
                for level in ("anfaenger", "fortgeschritten"):
                    self.assertNotIn('class="also"', (self.out / lang / f"{level}.html").read_text(encoding="utf-8"))

    def test_nothing_from_the_text_is_lost(self):
        """Jedes Wort der .md-Datei steht auch auf der Seite."""
        words = lambda s: re.findall(r"\w{3,}", s)
        for (lang, level), g in self.site.guides.items():
            shown = set(words(" ".join(self.pages[f"{lang}/{level}.html"].words)))
            text = re.sub(r"!\[[^\]]*\]\([^)]*\)|\]\([^)]*\)", " ", g.file.read_text(encoding="utf-8"))
            with self.subTest(lang=lang, level=level):
                self.assertEqual(sorted(set(words(text)) - shown), [])
                self.assertNotIn("**", " ".join(self.pages[f"{lang}/{level}.html"].words))

    def test_marks_are_the_same_as_on_github(self):
        self.assertEqual(gs.anchor("9. Texte & Vorschau"), "9-texte--vorschau")
        self.assertEqual(gs.anchor("13. Benchmarks: Wie gut ist welche lokale KI?"), "13-benchmarks-wie-gut-ist-welche-lokale-ki")

    def test_foreign_signs_stay_text(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "anfaenger.md"
            f.write_text("# <script>x</script>\n\n<img src=x onerror=y> `a<b>` **<i>** [<u>](https://example.org/?a=1&b=2)\n\n- eins\n  noch dazu\n  - innen\n- zwei\n\n| a | b |\n|---|---|\n| 1 | <b> |\n", encoding="utf-8")
            got = gs.Writer(gs.Guide(f, "de", "anfaenger"), lambda to: to, lambda to: to).write()
        self.assertNotRegex(got, r"<(script|img|i|u)\b")
        self.assertIn("<code>a&lt;b&gt;</code>", got)
        self.assertIn("<li>eins<p>noch dazu</p><ul><li>innen</li></ul></li><li>zwei</li>", got)
        self.assertEqual(Page(got).faults, [])

    def test_missing_ones_are_english_and_say_so(self):
        for lang in gs.LANGUAGES:
            for level in gs.LEVELS:
                g, text = self.site.guide(lang, level), " ".join(self.pages[f"{lang}/{level}.html"].words)
                with self.subTest(lang=lang, level=level):
                    self.assertEqual(self.site.words["fallback"][lang] in text, g.lang != lang)
                    self.assertEqual(any("issues/new" in x for x in self.pages[f"{lang}/{level}.html"].links), g.lang != "de")

    def test_own_words_in_every_language(self):
        self.assertEqual({k for k, v in self.site.words.items() if set(v) != set(gs.LANGUAGES) or not all(v.values())}, set())

    def test_the_search_finds_something_in_every_language(self):
        node = shutil.which("node")
        if not node:
            self.assertFalse(os.environ.get("GITHUB_ACTIONS"), "auf GitHub gibt es node immer")
            self.skipTest("kein node")
        run = ("const fs=require('fs'),{find}=require(process.argv[1]);const typed=JSON.parse(process.argv[3]),out={};for(const l in typed){const window={};eval(fs.readFileSync(process.argv[2]+'/'+l+'/suche.js','utf8'));"
               "const p=window.GUIDE.parts,f=t=>find(p,t,'experte');out[l]={typed:f(typed[l]).length,none:f('qqxyzzy').length,short:f('a').length,all:[...new Set(p.map(x=>x[0]))],own:p.every(x=>f(x[1]).some(y=>y.head===x[1])),marks:f('MIDAS').map(x=>x.level+'.html#'+x.mark)}}console.log(JSON.stringify(out))")
        got = json.loads(subprocess.run([node, "-e", run, str(gs.OWN / "seite.js"), str(self.out), json.dumps({c: TYPED[c] if self.site.guide(c, "anfaenger").lang == c else TYPED[self.site.guide(c, "anfaenger").lang] for c in gs.LANGUAGES})], capture_output=True, text=True, encoding="utf-8", check=True).stdout)
        for lang, x in got.items():
            with self.subTest(lang=lang):
                self.assertGreater(x["typed"], 0)
                self.assertEqual((x["none"], x["short"], x["all"], x["own"]), (0, 0, list(gs.LEVELS), True))
                self.assertGreater(len(x["marks"]), 3)
                for to in x["marks"]:
                    page, _, mark = to.partition("#")
                    self.assertIn(mark or self.pages[f"{lang}/{page}"].ids[0], self.pages[f"{lang}/{page}"].ids)


if __name__ == "__main__":
    unittest.main()
