"""Tests für die Nur-Lese-Werkzeuge der lokalen KI. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import localtools as lt  # noqa: E402


class Tools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.put("mod/common/terraform/links.txt", "a\nfrom = pc_arid\nto = pc_proto\n" + "x = 1\n" * 300)
        self.put("mod/common/name_lists/n.txt", "pc_arid\n" * 50)
        self.put("mod/localisation/french/f.yml", "pc_arid")
        self.put("mod/.git/config.txt", "pc_arid geheim")
        self.put("mod/bild.dds", "pc_arid")
        self.put("game/common/v.txt", "pc_arid")
        self.put("modgeheim/s.txt", "pc_arid geheim")
        self.put("geheim.txt", "pc_arid geheim")
        self.r = lt.Reader({"mod": self.root / "mod", "stellaris": self.root / "game", "fall": self.root / "gibt_es_nicht"})

    def put(self, rel, text):
        f = self.root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def out(self, name, **args):
        return self.r.call(name, args)[1]

    # ---------- nur lesen, nur in den erlaubten Ordnern ----------
    def test_outside_is_refused(self):
        secret = self.root / "geheim.txt"
        for bad in ("../geheim.txt", "mod/../geheim.txt", "mod/../../geheim.txt", "mod\\..\\..\\geheim.txt", str(secret), secret.as_posix(), "/geheim.txt",
                    "\\\\server\\share\\x.txt", "//server/share/x.txt", "mod/C:/geheim.txt", "mod/common/terraform/links.txt:strom", "~/geheim.txt", "mod/~/x", "mod/a\0b",
                    "mod/... /../geheim.txt", "`../geheim.txt`", "modgeheim/s.txt"):
            for tool, arg in (("lies", "datei"), ("ordner", "pfad")):
                got = self.out(tool, **{arg: bad})
                self.assertNotIn("geheim", got.replace(bad, "").replace("gibt es nicht", ""), bad)
                self.assertNotIn(str(self.root), got.replace(bad, ""), bad)
            self.assertNotIn("Treffer", self.out("suche", text="pc_arid", ordner=bad))

    def link(self, at, to):
        try:
            if sys.platform == "win32":
                import _winapi
                _winapi.CreateJunction(str(to), str(at))        # geht ohne Adminrechte, anders als symlink
            else:
                at.symlink_to(to, target_is_directory=True)
        except (OSError, ImportError, AttributeError) as exc:
            self.skipTest(f"keine Verknüpfung möglich: {exc}")

    def test_links_do_not_lead_outside(self):
        (self.root / "draussen").mkdir()
        self.put("draussen/s.txt", "pc_arid geheim")
        self.link(self.root / "mod" / "common" / "tuer", self.root / "draussen")
        self.assertIn("hinaus", self.out("lies", datei="mod/common/tuer/s.txt"))
        self.assertIn("hinaus", self.out("ordner", pfad="mod/common/tuer"))
        self.assertIn("hinaus", self.out("suche", text="pc_arid", ordner="mod/common/tuer"))
        self.assertNotIn("geheim", self.out("suche", text="pc_arid", ordner="mod/common"))

    def test_there_is_nothing_to_write_with(self):
        self.assertEqual([t["function"]["name"] for t in lt.SPEC], ["suche", "lies", "ordner", "bloecke"])
        for name in ("schreibe", "path", "call", "__init__", "", "used_up"):
            self.assertIn("gibt es nicht", self.out(name, datei="mod/x.txt"))
        source = Path(lt.__file__).read_text(encoding="utf-8")
        for word in ("write_text", "write_bytes", "unlink", "open(", "subprocess", "rmtree", "eval(", "exec("):
            self.assertNotIn(word, source)

    # ---------- Ergebnisse ----------
    def test_search(self):
        got = self.out("suche", text="PC_Arid")
        self.assertIn("mod/common/terraform/links.txt:2: from = pc_arid", got)
        self.assertIn("51 Treffer in 2 Dateien", got)               # französisch, .git, Bild und Stellaris gehören nicht dazu
        self.assertIn("weitere Treffer", got)
        self.assertIn("1 Treffer", self.out("suche", text="pc_arid", ordner="stellaris"))
        self.assertIn("1 Treffer", self.out("suche", text="pc_arid", ordner="mod/localisation/french"))
        self.assertIn("2 Treffer in 1", self.out("suche", text="pc_arid|pc_proto", ordner="common/terraform"))
        self.assertIn("drei Zeichen", self.out("suche", text="a"))

    def test_read(self):
        got = self.out("lies", datei="common/terraform/links.txt", ab="2", zeilen=2)
        self.assertEqual(got.split("\n(Das")[0], "mod/common/terraform/links.txt, Zeile 2 bis 3 von 303\n     2  from = pc_arid\n     3  to = pc_proto")
        self.assertEqual(len(self.out("lies", datei="common/terraform/links.txt", zeilen=9999).splitlines()), lt.LINES + 2)       # Kopf, Zeilen und der Hinweis, dass noch etwas kommt
        self.assertIn("keine lesbare", self.out("lies", datei="mod/bild.dds"))
        self.assertIn("Ordner", self.out("lies", datei="mod/common"))
        self.assertIn("Zeile 303 bis 303", self.out("lies", datei="common/terraform/links.txt", ab=99999))

    def test_odd_arguments_do_no_harm(self):
        for args in (None, "x", [], {"datei": None}, {"datei": ["a"]}, {"datei": "mod/common/terraform/links.txt", "ab": "viele", "fremd": 1}, {}):
            self.assertIsInstance(self.r.call("lies", args)[1], str)

    def test_limits(self):
        for n in range(lt.STEPS):
            self.assertEqual(self.r.used_up(), "")
            self.out("suche", text=f"nichts{n}")
        self.assertEqual(self.r.used_up(), "Schritte")
        other = lt.Reader({"mod": self.root / "mod"})
        other.chars = lt.TOTAL
        self.assertEqual(other.used_up(), "Textmenge")
        other = lt.Reader({"mod": self.root / "mod"})
        other.start -= lt.SECONDS + 1
        self.assertEqual(other.used_up(), "Zeit")
        self.assertLess(len(lt.Reader({"mod": self.root / "mod"}).call("lies", {"datei": "common/terraform/links.txt", "zeilen": 150}, room=300)[1]), 400)
        self.assertIn("Abgebrochen", lt.Reader({"mod": self.root / "mod"}, lambda: True).call("suche", {"text": "pc_arid"})[1])
        self.assertIn("schon", [self.r.call("suche", {"text": "nichts0"})][0][1])


class Talk(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        (Path(tmp.name) / "common").mkdir()
        (Path(tmp.name) / "common" / "a.txt").write_text("pc_arid", encoding="utf-8")
        self.reader = lt.Reader({"mod": Path(tmp.name)})
        self.asked = []

    def turn(self, *answers):
        answers = list(answers)

        def ask(messages, tools, think):
            self.asked.append((len(messages), bool(tools), think, messages[-1]))
            a = answers.pop(0) if len(answers) > 1 else answers[0]
            if isinstance(a, Exception):
                raise a
            return {"content": "", "thinking": "", "calls": [], "tokens": 0} | a
        return ask

    CALL = {"calls": [{"function": {"name": "suche", "arguments": {"text": "pc_arid"}}}], "thinking": "Hm"}

    def test_looks_then_answers(self):
        got = lt.converse(self.turn(self.CALL, {"content": "fertig"}), "p", 32768, self.reader)
        self.assertEqual((got, len(self.reader.log)), ("fertig", 1))
        self.assertEqual((self.asked[1][3]["role"], self.asked[1][3]["tool_name"]), ("tool", "suche"))
        self.assertIn("1 Treffer", self.asked[1][3]["content"])

    def test_endless_calls_come_to_an_end(self):
        got = lt.converse(self.turn(*[self.CALL] * 40, {"content": "x"}), "p", 32768, self.reader)
        self.assertEqual(got, "")
        self.assertEqual(len(self.reader.log), lt.STEPS)
        self.assertEqual(self.asked[-1][1], False)
        self.assertIn("nicht möglich (Schritte)", self.asked[-1][3]["content"])

    def test_model_without_tools_or_thinking(self):
        got = lt.converse(self.turn(RuntimeError("x does not support tools"), RuntimeError("x does not support thinking"), {"content": "ok"}), "p", 32768, self.reader, True)
        self.assertEqual((got, [(t, k) for _, t, k, _ in self.asked]), ("ok", [(True, True), (False, True), (False, None)]))
        self.assertTrue(self.reader.refused)
        with self.assertRaises(RuntimeError):
            lt.converse(self.turn(RuntimeError("kaputt")), "p", 32768, self.reader)

    def test_giving_up_without_looking_is_questioned_once(self):
        gap = {"content": "### Belege fehlen\n- x"}
        self.assertEqual(lt.converse(self.turn(gap, self.CALL, gap), "p", 32768, self.reader), gap["content"])
        self.assertEqual((self.asked[1][3]["content"], len(self.asked)), (lt.PUSH, 3))
        self.asked.clear()
        lt.converse(self.turn(gap), "p", 32768, lt.Reader(self.reader.roots))
        self.assertEqual(len(self.asked), 2)

    def test_a_cause_without_looking_is_questioned_once(self):
        cause = {"content": "### Ursache\n`is_planet_class = pc_proto_bio` fehlt."}
        no = lambda answer: False
        self.assertEqual(lt.converse(self.turn(cause, self.CALL, cause), "p", 32768, self.reader, enough=no), cause["content"])
        self.assertEqual((self.asked[1][3]["content"], len(self.asked), self.reader.looks), (lt.PUSH_CAUSE, 3, [("suche", "suche pc_arid")]))
        for enough, want in ((no, 2), (lambda answer: True, 1)):       # bleibt sie dabei, wird nicht weiter gefragt
            self.asked.clear()
            lt.converse(self.turn(cause), "p", 32768, lt.Reader(self.reader.roots), enough=enough)
            self.assertEqual(len(self.asked), want)

    def test_refused_calls_and_lists_are_no_looking(self):
        for name, args in (("suche", {"text": "a"}), ("lies", {"datei": "../x"}), ("ordner", {"pfad": "mod"}), ("lies", {"datei": "mod/nix.txt"})):
            self.reader.call(name, args)
        self.assertEqual((len(self.reader.log), self.reader.looks), (4, []))

    def test_thoughts_only(self):
        got = lt.converse(self.turn({"thinking": "lang"}, {"content": "Antwort"}), "p", 32768, None, True)
        self.assertEqual((got, self.asked[1][2]), ("Antwort", False))

    def test_call_written_as_text(self):
        got = lt.converse(self.turn({"content": "<tool_call>{}</tool_call>"}, {"content": "Antwort"}), "p", 32768, self.reader)
        self.assertEqual((got, self.asked[1][1]), ("Antwort", False))

    def test_written_call_is_really_done_and_invented_result_dropped(self):
        for text in ('[{"name":"suche","arguments":{"text":"pc_arid"}}]\n\nErgebnis:\nERFUNDEN.txt:1: x',
                     "Ich suche.\n<function=suche>\n<parameter=text>\npc_arid\n</parameter>\n</function>\n</tool_call> ERFUNDEN"):
            self.asked.clear()
            reader, seen = lt.Reader(self.reader.roots), []
            ask = self.turn({"content": text}, {"content": "fertig"})
            self.assertEqual(lt.converse(lambda m, t, k: (seen.append(list(m)), ask(m, t, k))[1], "p", 32768, reader), "fertig")
            self.assertEqual([s for s, _ in reader.log], ["suche pc_arid"])
            self.assertIn("1 Treffer", seen[1][-1]["content"])
            self.assertNotIn("ERFUNDEN", str(seen[1]))

    def test_short_prompts_stay_and_long_ones_are_cut_for_every_model(self):
        block, notes = "\n### common/a.txt (Zeile 1, Treffer: x)\n```\n" + "x = 1\n" * 40 + "```\n", []
        lt.converse(self.turn({"content": "ok"}), block * 50, 32768, cut=notes.append)
        self.assertEqual((self.asked[0][3]["content"], notes), (block * 50, []))
        self.asked.clear()
        lt.converse(self.turn({"content": "ok"}), block * 700, 32768, cut=notes.append)
        self.assertLess(lt.tokens(self.asked[0][3]["content"]), 32768)
        self.assertRegex(notes[0][0], r"^\d+ Fundstellen$")

    def test_ollama_read_almost_nothing(self):
        """Gemeldet: 58 Token bei 90.000 Zeichen. Das ist kein „Belege fehlen“."""
        with self.assertRaisesRegex(RuntimeError, "meldet nur 58 gelesene"):
            lt.converse(self.turn({"content": "### Belege fehlen", "read": 58}), "wort " * 5000, 32768)
        for read in (0, 6000):                               # nichts gemeldet, oder alles gelesen
            self.assertEqual(lt.converse(self.turn({"content": "ok", "read": read}), "wort " * 5000, 32768), "ok")


class Room(unittest.TestCase):
    def test_last_places_go_first(self):
        block = lambda n: f"\n### common/x/{n}.txt (Zeile {n}, Treffer: k)\n```\n" + "a = 1\n" * 200 + "```"
        prompt = "REGELN" + "".join(block(n) for n in range(10)) + "\nAUFGABE"
        got = lt.fit(prompt, 2000)
        self.assertLessEqual(lt.tokens(got), 2000)
        self.assertTrue(got.startswith("REGELN\n### common/x/0.txt") and got.endswith("AUFGABE"))
        self.assertIn("- (weitere Fundstelle) common/x/9.txt:9", got)
        self.assertEqual(lt.fit(prompt, 10 ** 6), prompt)

    def test_what_goes_and_what_stays(self):
        code = lambda name: f"\n### {name} (Zeile 5)\n```\n" + "a = 1\n" * 60 + "```"
        text = lambda key, n: f'EN {key}  (localisation/english/x.yml:{n}):\n   "{"Wort " * 200}Ende"'
        ctx = ("## GESICHERTER BEFUND\n- Befund\n## VORPRÜFUNG\nVorprüfung bleibt\n\n## ABHÄNGIGKEITEN von a.1 (x)\n" + "- setzt x\n" * 300 + "„keine Stelle gefunden“\n\n## Event a.1 – events/a.txt (Zeile 1)\n```\nid = a.1\n```"
               "\n### Texte dieses Events\n" + "\n".join(text(f"a.1.{n}", n) for n in range(4)) + "\n### Weitere Texte mit diesem Anfang, der Event-Block nennt sie nicht\n" + "\n".join(text(f"a.1.x{n}", n) for n in range(40))
               + "\n### Auslöser: 60 Stellen rufen a.1 auf" + code("Auslöser von a.1 – events/b.txt") + code("Folge-Event a.2 – events/c.txt")
               + "\n## Gefundene Anzeigetexte (Lokalisierung)\n- klingt_nur (x:1): \"y\"\n\n## Fundstellen im Skript" + code("common/d.txt") + "\nWichtige Hinweise: AUFGABE")
        sizes = []
        for room, gone in ((20000, ("a = 1",)), (6000, ("a = 1", "klingt_nur")), (1500, ("klingt_nur", "Wort " * 100))):
            got, notes = lt.shorten("BESCHREIBUNG\n" + ctx, room)
            sizes.append(lt.tokens(got))
            for x in ("BESCHREIBUNG", "- Befund", "Vorprüfung bleibt", "id = a.1", "60 Stellen rufen", "AUFGABE", "a.1.0", "a.1.3", "a.1.x7"):
                self.assertIn(x, got, room)
            for x in gone if room < 20000 else ():
                self.assertNotIn(x, got, room)
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertLessEqual(sizes[-1], 1500)
        self.assertEqual(notes, ["1 Auslöser", "2 Fundstellen", "1 ähnlich klingende Texte", "unbenutzte Texte des Events", "lange Texte"])
        self.assertIn("- (Auslöser) events/b.txt:5", got)
        self.assertIn(lt.CUT, got)
        self.assertEqual(lt.shorten("BESCHREIBUNG\n" + ctx, 10 ** 6), ("BESCHREIBUNG\n" + ctx, []))

    def test_thoughts_never_reach_the_answer(self):
        for text, want in (("<think>a\nb</think>\nAntwort", "Antwort"), ("a b</think>Antwort", "Antwort"), ("<think>nie fertig", ""), ("Antwort", "Antwort")):
            self.assertEqual(lt.without_thoughts(text), want)


if __name__ == "__main__":
    unittest.main()
