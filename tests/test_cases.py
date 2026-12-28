"""Tests für Ampel, „Schon gemeldet?“, Status und Bereinigung. Start: python -m unittest discover tests"""
import json
import os
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import bugsearch  # noqa: E402
import cases  # noqa: E402
import report as rp  # noqa: E402


class Private(unittest.TestCase):
    def test_user_name_in_paths(self):
        for text, want in (
                (r"C:\Users\Max Muster\Documents\a.txt", r"C:\Users\<user>\Documents\a.txt"),
                ("c:/users/max/mod", "c:/users/<user>/mod"),
                (r'{"p": "C:\\Users\\max\\x"}', r'{"p": "C:\\Users\\<user>\\x"}'),
                (r"Ordner C:\Users\max", r"Ordner C:\Users\<user>"),
                (r"C:\Users\Public\x und C:\Users\<user>\y", r"C:\Users\Public\x und C:\Users\<user>\y"),
                ("max = 50000 # Users", "max = 50000 # Users"),
                (r"C:\Users\maximal", r"C:\Users\maximal")):
            self.assertEqual(cases.private(text, "max", ""), want)

    def test_linux_proton_and_moved_folders(self):
        for text, want in (
                ("/home/max/.local/share/x", "/home/<user>/.local/share/x"),
                ("open /home/anna/x", "open /home/<user>/x"),                               # auch der Name von jemand anderem
                (r"Z:\home\max\x", r"Z:\home\<user>\x"),
                (r'"Z:\\home\\max\\x"', r'"Z:\\home\\<user>\\x"'),
                ("Ordner /home/max", "Ordner /home/<user>"),
                (r"D:\Eigene\Max\Documents\a.txt", r"D:\Eigene\<user>\Documents\a.txt"),
                (r"D:\Eigene\Max", r"D:\Eigene\<user>"),
                (r"D:\Max\Users\Max\a", r"D:\<user>\Users\<user>\a"),
                (r"D:\Eigene\Maximal\a", r"D:\Eigene\Maximal\a"),
                ("common/max/a.txt line: 3, max = 5", "common/max/a.txt line: 3, max = 5"),       # Ordner und Wörter der Mod
                ("https://example.com/home/max/x", "https://example.com/home/max/x")):
            self.assertEqual(cases.private(text, "max", ""), want)

    def test_name_of_the_computer(self):
        for pc, text, want in (
                ("DESKTOP-AB12", "Host desktop-ab12 ok, DESKTOP-AB123", "Host <pc> ok, DESKTOP-AB123"),
                ("Enterprise", r"Die Enterprise fliegt, \\Enterprise\Spiele\a", r"Die Enterprise fliegt, \\<pc>\Spiele\a"),
                ("", "nichts", "nichts")):
            self.assertEqual(cases.private(text, "max", pc), want)

    def test_last_look_into_every_file(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "ok.log").write_text("Spockler und Users/<user>/x", encoding="utf-8")
            (d / "wort.log").write_text("Hallo SPOCK!", encoding="utf-8")
            (d / "zwei.txt").write_text(r"D:\Spock\x", encoding="utf-16")
            (d / "bild.png").write_bytes(b"Spock")
            for name, inside in (("a.sav", {"meta": "x", "gamestate": "x" * (cases.PIECE - 3) + " Spock "}), ("b.zip", {"error.log": "nichts"})):
                with zipfile.ZipFile(d / name, "w", zipfile.ZIP_DEFLATED) as z:
                    for n, text in inside.items():
                        z.writestr(n, text)
            self.assertEqual(cases.still_named(d, "Spock"), ["a.sav (gamestate)", "wort.log", "zwei.txt"])
            self.assertEqual(cases.still_named(d, "Public"), [])

    def test_a_short_name_counts_only_in_a_path(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.log"
            for text, want in (("max = 5", []), ("x/max/y", ["a.log"]), ("x/maximum/y", [])):
                f.write_text(text, encoding="utf-8")
                self.assertEqual(cases.still_named(Path(d), "Max"), want)

    def test_package_is_clean_and_original_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "error.log"
            raw = b"\xef\xbb\xbf[12:00] C:\\Users\\Max\\mod\\a.txt \xff kaputtes Byte\r\n"
            log.write_bytes(raw)
            save = Path(d) / "a.sav"
            text = 'player=\n{\n\t{\n\t\tname="%s"\n\t\tcountry=0\n\t}\n}\nrest="Spock"\n'
            with zipfile.ZipFile(save, "w") as z:
                z.writestr("meta", "m")
                z.writestr("gamestate", text % "Spock")
            before = save.read_bytes()
            folder = rp.make_package(rp.Report(title="T", logs=[log], saves=[save]), Path(d) / "out", cases.clean_file)
            got = {p.suffix: p.read_bytes() for p in rp.attachments(folder)}
            self.assertEqual(got[".log"], raw.replace(b"Max", b"<user>"))
            with zipfile.ZipFile(folder / "a.sav") as z:
                self.assertEqual((z.read("gamestate").decode(), z.read("meta")), (text % "Player 1", b"m"))
            self.assertEqual(save.read_bytes(), before)
            self.assertEqual(log.read_bytes(), raw)


class Earlier(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        (self.dir / "_archiv").mkdir()

    def case(self, cid, archive=False, **d):
        f = self.dir / ("_archiv" if archive else "") / f"{cid}.json"
        f.write_text(json.dumps(d), encoding="utf-8")
        return f

    def test_same_event_or_key(self):
        self.case("2026-12-01_100000", desc="Name fehlt bei STH_borg.1007", title="Borg", status="gemeldet", archive=True)
        self.case("2026-12-02_100000", desc="Tradition tut nichts",
                  hits=[{"art": "Objekt", "key": "tr_might_5"}, {"art": "Text", "key": "STH_borg.1007.desc"}])
        self.case("2026-12-03_100000", bugreport={"vars": {"what_where": "localisation/german", "title": "Texte"},
                                                 "txt": {"problem": "Texts:\n- `MOD_X` – missing"}})
        (self.dir / "kaputt.json").write_text("{", encoding="utf-8")
        (self.dir / "liste.json").write_text("[1]", encoding="utf-8")
        known = cases.CaseIndex(self.dir).all()
        self.assertEqual(len(known), 3)

        def ids(desc, own=""):
            return [c.id[:10] for c, _ in cases.earlier(cases.case_names({"desc": desc}), known, own)]
        self.assertEqual(ids("sth_BORG.1007 ist leer"), ["2026-12-01"])
        self.assertEqual(ids("Key: tr_might_5"), ["2026-12-02"])
        self.assertEqual(ids("Key: MOD_X"), ["2026-12-03"])
        self.assertEqual(ids("STH_borg.1007", own="2026-12-01_100000"), [])
        self.assertEqual(ids("Borg Tradition"), [])
        text = cases.earlier_text(cases.earlier(cases.case_names({"desc": "STH_borg.1007"}), known, ""))
        self.assertEqual(text, "Schon gemeldet? STH_borg.1007: Fall vom 01.12.2026 – Borg (gemeldet)")

    def test_two_cases_in_one_second(self):
        ids = []
        for i in range(4):
            ids.append(cases.new_id(self.dir))
            self.case(ids[-1], archive=i % 2 == 1)
        self.assertEqual(len(set(ids)), 4)

    def test_saved_twice_at_the_same_time(self):
        f, ix = self.dir / "2026-01-01_100000.json", cases.CaseIndex(self.dir)
        for status in ("Entwurf", "gemeldet"):
            f.write_text(json.dumps({"title": "t", "status": status}), encoding="utf-8")
            os.utime(f, (1_700_000_000, 1_700_000_000))                         # die Uhr des Laufwerks ist grob
            self.assertEqual(ix.read(f).status, status)

    def test_changed_case_is_read_again(self):
        ix = cases.CaseIndex(self.dir)
        f = self.case("2026-12-01_100000", status="Entwurf")
        self.assertEqual(ix.all()[0].status, "Entwurf")
        self.case("2026-12-01_100000", status="behoben")
        os.utime(f, ns=(1, 1))
        self.assertEqual(ix.all()[0].status, "behoben")

    def test_the_same_title_twice(self):
        for n, (title, desc) in enumerate((("Borg name", "STH_borg.1 und tech_a_b"), ("borg  Name", "STH_borg.2 und tech_a_b"), ("Other", "STH_borg.3"), ("Leer", ""), ("Leer", ""))):
            self.case(f"2026-12-0{n + 1}_100000", title=title, desc=desc)
        known = cases.CaseIndex(self.dir).all()
        more = cases.suffixes(known)
        self.assertEqual(more, {"2026-12-01_100000": " · STH_borg.1", "2026-12-02_100000": " · STH_borg.2"})      # ohne Event und Schlüssel gibt es nichts zu zeigen
        self.assertIn("Borg name · STH_borg.1", cases.delete_question(known, more=more))

    def test_overview_filter(self):
        self.case("2026-12-01_100000", desc="STH_borg.1007", title="Borg name", status="gemeldet", archive=True)
        self.case("2026-12-02_100000", title="Other name", status="Entwurf")
        self.case("2026-12-03_100000", title="Old one")
        known = cases.CaseIndex(self.dir).all()

        def ids(*a):
            return [c.id[8:10] for c in cases.select(known, *a)]
        self.assertEqual(ids("alle"), ["03", "02", "01"])
        self.assertEqual(ids("gemeldet"), ["01"])
        self.assertEqual(ids("ohne Status"), ["03"])
        self.assertEqual(ids("alle", "NAME"), ["02", "01"])
        self.assertEqual(ids("alle", "name sth_borg"), ["01"])
        self.assertEqual(ids("alle", "name", False), ["02"])

    def test_write_status_keeps_the_rest(self):
        f = self.case("2026-12-01_100000", title="Ä", hits=[1], status="Entwurf")
        self.assertTrue(cases.write_fields(f, status="behoben"))
        self.assertEqual(json.loads(f.read_text(encoding="utf-8")), {"title": "Ä", "hits": [1], "status": "behoben"})
        self.assertEqual([p.name for p in self.dir.glob("2026*")], [f.name])
        f.write_text("{", encoding="utf-8")
        self.assertFalse(cases.write_fields(f, status="behoben"))
        self.assertEqual(f.read_text(encoding="utf-8"), "{")

    def test_links(self):
        for good in ("https://discord.com/channels/1/2", "https://ptb.discord.com/channels/1/2/3"):
            self.assertTrue(cases.DISCORD_LINK.fullmatch(good))
        for bad in ("https://discord.com.evil.org/channels/1/2", "file:///c:/x", "https://discord.com/channels/@me/2", ""):
            self.assertFalse(cases.DISCORD_LINK.fullmatch(bad))


class EventCandidates(unittest.TestCase):
    def test_events_behind_text_hits(self):
        hits = [bugsearch.Hit("Text", k, "DE: Text zu " + k, "f", 1, 1) for k in
                ("STH_a.10.desc", "STH_a.10.title", "building_x", "STH_gone.5.name", "STH_b.2")]
        self.assertEqual(cases.event_candidates(hits, {"STH_a.10", "STH_b.2"}.__contains__),
                         [("STH_a.10", "Text zu STH_a.10.desc"), ("STH_b.2", "Text zu STH_b.2")])


class Light(unittest.TestCase):
    def report(self, **kw):
        base = dict(title="T", problem="P", mod_version="abc", game_version="4.4", recent_action="x",
                    saves=[Path("a.sav")], screenshots=[Path("a.png")])
        return rp.Report(**{**base, **kw})

    def test_colours(self):
        self.assertEqual(cases.checklist(self.report(), []), ("grün", []))
        for kw in ({"title": " "}, {"problem": ""}, {"mod_version": ""}):
            self.assertEqual(cases.checklist(self.report(**kw), [])[0], "rot", kw)
        for kw in ({"saves": []}, {"screenshots": []}, {"game_version": ""}, {"recent_action": ""}):
            self.assertEqual(cases.checklist(self.report(**kw), [])[0], "gelb", kw)
        self.assertEqual(cases.checklist(self.report(), ["der Text ist noch deutsch"])[0], "rot")

    def test_numbered_steps_are_enough(self):
        self.assertEqual(cases.checklist(self.report(recent_action="", problem="1. Load\n2. Click"), [])[0], "grün")

    def test_localisation_report_needs_no_save(self):
        r = self.report(what_where="localisation/german", saves=[], screenshots=[], recent_action="", game_version="")
        self.assertEqual(cases.checklist(r, [])[0], "grün")

    def test_quoted_game_text_may_stay_german(self):
        for q in ("„%s“", "“%s”", '"%s"', "»%s«", "`%s`"):
            self.assertEqual(rp.german_left("The text " + q % "Der Planet ist nicht für die Kolonie" + " is wrong."), [], q)
        self.assertEqual(len(rp.german_left('Der Text ist falsch und "wrong" fehlt')), 1)

    def test_hints_are_translated(self):
        table = json.loads((ROOT / "sprachen.json").read_text(encoding="utf-8"))
        r = rp.Report(problem="x", cause="Long cause. " * 300, short=True)
        _, notes = cases.checklist(r, [])
        _, more = cases.checklist(rp.Report(), [])
        _, new = cases.checklist(rp.Report(), ["x"], beginner=True)
        for n in [*notes, *more, new[3], *cases.STATUS]:
            self.assertIn(n, table)
            self.assertTrue(all(re.search(r"\w", table[n][c]) for c in ("en", "fi")))


class Delete(unittest.TestCase):
    def test_question_names_cases_and_warns_only_for_reported(self):
        draft = cases.Case("2026-12-01_100000", "Entwurf eins", "Entwurf")
        old = cases.Case("2026-12-02_100000", "Gemeldeter Fall", "", link="https://discord.com/channels/1/2")
        self.assertNotIn("ACHTUNG", cases.delete_question([draft]))
        text = cases.delete_question([draft, old])
        self.assertIn("• 01.12.2026 – Entwurf eins", text)
        self.assertIn("Davon schon gemeldet: 1.", text)
        self.assertIn("… und 4 weitere Fälle", cases.delete_question([draft] * 14))


if __name__ == "__main__":
    unittest.main()
