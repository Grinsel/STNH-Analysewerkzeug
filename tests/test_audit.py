"""Tests für die Prüfung von Events, Flags und Zielen. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import audit  # noqa: E402
import bugsearch  # noqa: E402
import deps  # noqa: E402
import scanner  # noqa: E402


def event(eid, body="", triggered=True):
    return "country_event = {\n\tid = " + eid + "\n" + ("\tis_triggered_only = yes\n" if triggered else "") + body + "\n}\n"


class Audit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.mod, self.game = Path(self.tmp.name) / "mod", Path(self.tmp.name) / "game"
        self.put(self.game, "events/van.txt", event("van.1"))
        self.put(self.game, "common/on_actions/00.txt", "on_x = {\n\tevents = {\n\t\tvan.1\n\t}\n}\n")

    @staticmethod
    def put(root, rel, text):
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def run_audit(self, leftovers=False, **files):
        for rel, text in files.items():
            self.put(self.mod, {"events": "events/a.txt", "more": "events/b.txt", "effects": "common/scripted_effects/e.txt",
                                "actions": "common/on_actions/a.txt", "karte": "map/setup_scenarios/m.txt", "tests": "events/STH_test_events.txt"}[rel], text)
        s = bugsearch.ModSearch(self.mod, scanner.LocIndex(), self.game)
        s._load_files()
        return {(i.kind, i.name): i for i in audit.audit(deps.Index(s, self.game), self.game) if leftovers or not i.leftover}

    # ---------- Events ----------
    def test_missing_event(self):
        got = self.run_audit(events=event("a.1", "\timmediate = { country_event = { id = a.99 days = 3 } fleet_event = a.98 country_event = { id = van.1 } }"),
                             more=event("b.1", "\timmediate = {\n\t\tcountry_event = {\n\t\t\tid = a.97\n\t\t}\n\t\t# country_event = { id = a.96 }\n"
                                                "\t\tcountry_event = { id = a.$NR$ }\n\t}"),
                             actions="on_y = {\n\trandom_events = {\n\t\t10 = a.1\n\t\t20 = a.95\n\t\t5 = 0\n\t}\n}\n")
        missing = {n for k, n in got if k == audit.MISSING}
        self.assertEqual(missing, {"a.99", "a.98", "a.97", "a.95"})
        self.assertEqual(got[audit.MISSING, "a.99"].level, audit.SURE)

    def test_never_fired(self):
        got = self.run_audit(events=event("a.1") + event("a.2") + event("a.3", triggered=False) + event("a.4", "\ttrigger = { always = no }")
                             + event("a.5", "\toption = { country_event = { id = a.5 days = 9 } }") + event("A.6"),
                             more=event("b.1") + "# country_event = { id = b.1 }\n",
                             effects="x = {\n\tcountry_event = { id = a.2 }\n\tcountry_event = { id = a.6 }\n}\n", tests=event("t.1"))
        unused = {n: i.note for (k, n), i in got.items() if k == audit.UNUSED}
        self.assertEqual(set(unused), {"a.1", "a.5", "b.1"})         # A.6: Schreibweise egal, t.1: Test-Event
        self.assertEqual(unused["a.5"], "startet nur sich selbst")
        self.assertIn("Kommentar", unused["b.1"])
        self.assertEqual(got[audit.UNUSED, "a.1"].level, audit.CHECK)

    def test_composed_event_names_are_no_finding(self):
        got = self.run_audit(events=event("story.1") + event("other.1"), effects="x = {\n\tcountry_event = { id = story.$NR$ }\n}\n")
        self.assertEqual({n for k, n in got if k == audit.UNUSED}, {"other.1"})

    def test_same_file_order_everywhere(self):
        names = ["events/sub/a.txt", "events/b.txt", "events/A.txt", "events/_z.txt"]
        got = [p.as_posix() for p in sorted(map(Path, names), key=bugsearch.file_order)]
        self.assertEqual(got, ["events/A.txt", "events/b.txt", "events/_z.txt", "events/sub/a.txt"])

    def test_double_event(self):
        got = self.run_audit(events=event("a.1"), more=event("a.1") + event("van.1"))
        self.assertEqual({n for k, n in got if k == audit.DOUBLE}, {"a.1"})     # Vanilla ersetzen ist erlaubt
        self.assertIn("events/a.txt:2", got[audit.DOUBLE, "a.1"].note)

    # ---------- Flags und Ziele ----------
    def names(self, kind, body, **more):
        got = self.run_audit(events=event("a.1", body, triggered=False), **more)
        return {n: i for (k, n), i in got.items() if k == kind}

    def test_flag_never_set(self):
        got = self.names(audit.FLAG, "\ttrigger = {\n\t\thas_country_flag = nie\n\t\thas_country_flag = da\n\t\thas_planet_flag = falsch\n\t\thas_country_flag = zeit\n"
                                     "\t\thas_star_flag = karte\n\t\thas_country_flag = start\n\t\thas_country_flag = weg\n\t}\n"
                                     "\timmediate = { set_country_flag = da set_ship_flag = falsch set_timed_country_flag = { flag = zeit days = 3 } remove_country_flag = weg }",
                         effects="c = { create_country = { flags = { start } } }\n", karte="system = { effect = { set_star_flag = karte } }\n")
        self.assertEqual(set(got), {"nie", "falsch", "weg"})
        self.assertIn("nur als ship_flag", got["falsch"].note)

    def test_flags_from_parameters_are_no_finding(self):
        got = self.names(audit.FLAG, "\ttrigger = {\n\t\thas_country_flag = art_rot\n\t\thas_country_flag = per_name\n\t\thas_country_flag = helfer\n\t\thas_country_flag = nie\n\t}\n"
                                     "\timmediate = {\n\t\tmach = { FLAG = per_name }\n\t\tset_event_target_flag = helfer\n\t}",
                         effects="mach = {\n\tset_country_flag = $FLAG$\n\tset_country_flag = art_$FARBE$\n}\n")
        self.assertEqual(set(got), {"nie"})

    def test_target_never_saved(self):
        got = self.names(audit.TARGET, "\timmediate = {\n\t\tset_country_flag = ziel\n\t\tsave_event_target_as = da\n\t\tevent_target:da = { }\n"
                                       "\t\tevent_target:ziel = { }\n\t\tset_owner = event_target:ziel\n\t\tevent_target:teil_$X$ = { }\n\t}")
        self.assertEqual(set(got), {"ziel"})                        # ein gleichnamiges Flag ist kein Ziel
        self.assertEqual(got["ziel"].places, 2)

    def test_vanilla_leftovers_are_marked(self):
        self.put(self.game, "events/old.txt", event("old.1", "\timmediate = { set_global_flag = alt }"))
        self.put(self.mod, "events/old.txt", "# von der Mod geleert\n")
        files = dict(events=event("a.1", "\ttrigger = { has_global_flag = alt }\n\timmediate = { country_event = { id = old.1 } }", triggered=False))
        self.assertEqual(self.run_audit(**files), {})
        got = self.run_audit(leftovers=True, **files)
        self.assertEqual(set(got), {(audit.MISSING, "old.1"), (audit.FLAG, "alt")})

    def test_without_the_game_nothing_is_certain(self):
        self.put(self.mod, "events/a.txt", event("a.1", "\timmediate = { country_event = { id = x.1 } }", triggered=False))
        s = bugsearch.ModSearch(self.mod, scanner.LocIndex(), None)
        s._load_files()
        self.assertEqual([i.level for i in audit.audit(deps.Index(s, None))], [audit.CHECK])


if __name__ == "__main__":
    unittest.main()
