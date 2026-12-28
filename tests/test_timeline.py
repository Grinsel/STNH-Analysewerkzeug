"""Verlauf über mehrere Spielstände (timeline.py, timelinewin.py). Alle Spielstände sind nachgebaut. Start: python -m unittest discover tests"""
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cards  # noqa: E402
import sweep  # noqa: E402
import timeline as t  # noqa: E402
import timelinewin  # noqa: E402
from appcase import AppCase  # noqa: E402

GIANT, PLAIN = "origin_sleeping_giant", "origin_default"


def realm(i, name, origin=PLAIN, food=5, ships=20, broke="", lack="", kind="default", authority="auth_democratic"):
    flags = "\n\t\t\tcountry_defaulted=63000000" if broke == "flag" else ""
    mods = "".join(f'\n\t\t\t\t{{\n\t\t\t\t\tmodifier="{m}"\n\t\t\t\t}}' for m in (["country_defaulted"] if broke == "modifier" else []) + ([lack] if lack else []))
    return f"""
	{i}=
	{{
		name=
		{{
			key="{name}"
		}}
		budget=
		{{
			last_month=
			{{
				income=
				{{
					planet_farmers=
					{{
						food=10
					}}
				}}
				expenses=
				{{
					pops=
					{{
						food={10 - food}
					}}
				}}
			}}
		}}
		government=
		{{
			authority="{authority}"
			origin="{origin}"
		}}
		timed_modifier=
		{{
			items=
			{{{mods}
			}}
		}}
		flags=
		{{
			some_flag=1{flags}
		}}
		owned_planets=
		{{
			{i} 100
		}}
		type="{kind}"
		modules=
		{{
			standard_economy_module=
			{{
				resources=
				{{
					food=50
				}}
			}}
		}}
		fleets_manager=
		{{
			owned_fleets=
			{{
				{{
					fleet={i}0
				}}
				{{
					fleet={i}1
				}}
			}}
		}}
	}}"""


def save(path, date, realms, world="A"):
    """realms: Nummer -> Angaben für realm. ships steht dort dabei."""
    stars = "".join(f"\n\t{n}=\n\t{{\n\t\tcoordinate=\n\t\t{{\n\t\t\tx={n if world == 'A' else -n}.5\n\t\t\ty={n}\n\t\t}}\n\t}}" for n in range(1, 30))
    fleets = "".join(f"\n\t{i}0=\n\t{{\n\t\tships=\n\t\t{{\n\t\t\t{' '.join(map(str, range(r.get('ships', 20))))} \n\t\t}}\n\t}}\n\t{i}1=\n\t{{\n\t\tstation=yes\n\t\tships=\n\t\t{{\n\t\t\t1 2 3 \n\t\t}}\n\t}}" for i, r in realms.items())
    g = f'version="x"\ngalactic_object=\n{{{stars}\n}}\nfleet=\n{{{fleets}\n}}\ncountry=\n{{{"".join(realm(i, **r) for i, r in realms.items())}\n\t99=none\n}}\nrandom_seed={hash(date) % 1000}\n'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("meta", f'version="v4"\ndate="{date}"\n')
        z.writestr("gamestate", g)
    return path


def world(year, broke=(), extra=()):
    """Vier schlafende Riesen, fünf andere."""
    out = {i: {"name": f"Riese {i}", "origin": GIANT} for i in range(1, 5)} | {i: {"name": f"Reich {i}"} for i in range(5, 10)}
    for n, i in enumerate(broke):
        out[i] = out[i] | {"broke": ("modifier", "flag")[n % 2]}
    for i, more in dict(extra).items():
        out[i] = out[i] | more
    return year, out


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def line(self, *worlds):
        return t.in_line([t.read(save(self.dir / f"{n}.sav", date, realms)) for n, (date, realms) in enumerate(worlds)])


class Reading(Case):
    def test_one_realm(self):
        p = t.read(save(self.dir / "a.sav", "2152.01.01", {1: {"name": "A", "origin": GIANT, "food": -3, "ships": 7, "broke": "modifier", "lack": "food_deficit"}, 2: {"name": "U", "authority": "auth_psionic_consensus"}, 3: {"name": "F", "kind": "fallen_empire"}, 4: {"name": "P", "kind": "primitive"}}))
        r = p.realms["1"]
        self.assertEqual((p.date, sorted(p.realms), r.name, r.origin, r.ships, r.planets, r.broke, set(r.lacks), t.net(r), r.stock), ("2152.01.01", ["1", "2", "3"], "A", GIANT, 7, 2, True, {"food_deficit"}, {"food": -3}, {"food": 50.0}))      # Stationen zählen nicht
        self.assertEqual([p.realms[i].kind for i in "123"], ["gewöhnliche Reiche", "Undine", "fallen_empire"])
        self.assertTrue(t.read(save(self.dir / "b.sav", "2152.01.01", {1: {"name": "A", "broke": "flag"}})).realms["1"].broke)

    def test_broken_files(self):
        (self.dir / "x.sav").write_bytes(b"PK kaputt")
        for f in (self.dir / "x.sav", self.dir / "fehlt.sav", save(self.dir / "leer.sav", "2152.01.01", {}), save(self.dir / "datum.sav", "gestern", {1: {"name": "A"}})):
            with self.assertRaises(ValueError, msg=f.name):
                t.read(f)

    def test_another_game_is_refused(self):
        a, b = save(self.dir / "a.sav", "2152.01.01", world("")[1]), save(self.dir / "b.sav", "2162.01.01", world("")[1], world="B")
        with self.assertRaisesRegex(t.Other, "2152.01.01 und 2162.01.01"):
            t.in_line([t.read(b), t.read(a)])


class Comparing(Case):
    def test_bankruptcy_with_the_right_span(self):
        line = self.line(world("2162.01.01", (1, 2, 3)), world("2142.01.01"), world("2152.01.01"))      # die Reihenfolge der Auswahl ist egal
        self.assertEqual([p.date for p in line], ["2142.01.01", "2152.01.01", "2162.01.01"])
        found = t.signs(line)
        self.assertEqual({(s.kind, s.realm, t.told(s)) for s in found}, {(t.BROKE, i, "zwischen 2152 und 2162") for i in "123"})
        g, = t.every(line, found)
        self.assertEqual((g.group, g.since, g.until, g.numbers), (GIANT, "2152.01.01", "2162.01.01", "3 von 4 Reichen der Gruppe, 0 von 5 der übrigen"))

    def test_no_gap_no_finding(self):
        line = self.line(world("2152.01.01"), world("2162.01.01", (1, 2, 5, 6, 7)))
        self.assertEqual((len(t.signs(line)), t.every(line, t.signs(line))), (5, []))
        line = self.line(world("2152.01.01"), world("2162.01.01", (1,)))                      # ein einzelnes Reich ist keine Gruppe
        self.assertEqual(t.every(line, t.signs(line)), [])

    def test_already_there_in_the_first_save(self):
        line = self.line(world("2152.01.01", (1, 2, 3)), world("2162.01.01", (1, 2, 3)))
        self.assertEqual({t.told(s) for s in t.signs(line)}, {"vor 2152 oder früher"})
        self.assertEqual(t.every(line, t.signs(line)), [])

    def test_shortage_minus_and_ships(self):
        bad = {1: {"food": -2, "lack": "food_deficit"}, 2: {"food": -2, "lack": "food_deficit"}}
        line = self.line(world("2152.01.01", extra=bad), world("2153.01.01", extra=bad), world("2154.01.01", extra={1: {"ships": 9}, 2: {"ships": 11}, 5: {"food": -9}}))
        got = {(s.kind, s.realm, t.told(s), s.what) for s in t.signs(line)}
        self.assertEqual(got, {(k, i, "2152 bis 2153", w) for i in "12" for k, w in ((t.SHORT, "food_deficit"), (t.MINUS, "food"))} | {(t.SHIPS, "1", "zwischen 2153 und 2154", "20 → 9")})      # ein einzelner Spielstand im Minus zählt nicht
        self.assertEqual({(g.kind, g.group, g.what) for g in t.every(line, t.signs(line))}, {(t.SHORT, GIANT, "food_deficit"), (t.MINUS, GIANT, "food")})

    def test_own_choice_flag_and_holes(self):
        line = self.line(world("2152.01.01"), world("2170.01.01", (5, 6)))
        found = t.signs(line)
        self.assertEqual([g.numbers for g in t.versus(line, found, "eigene Auswahl", {"5", "6"})], ["2 von 2 Reichen der Gruppe, 0 von 7 der übrigen"])
        self.assertEqual(t.members(line, "flag:some_flag"), {"some_flag": {str(i) for i in range(1, 10)}})
        self.assertEqual(t.holes(line), ["2152 bis 2170"])

    def test_findings_become_cards_with_a_date(self):
        line = self.line(world("2152.01.01"), world("2162.01.01", (1, 2, 3)))
        file = self.dir / "g" / "v.json"
        t.keep(line, t.every(line, t.signs(line)), file)
        self.assertNotIn(str(self.dir), file.read_text(encoding="utf-8"))
        with mock.patch.object(t, "FILE", file):
            st = sweep.State(self.dir / "s.json")
            st.checked(t, w := t.build(), "v1")
            g, = sweep.groups(t, st)
            card = cards.load(g.rows[0]["card"])
            self.assertEqual((card.proof, card.date, card.clear, st.open_cards(), g.ready), (cards.SAVE, "2152.01.01 bis 2162.01.01", True, [], False))
            self.assertIn("2162.01.01 Riese 1: Schiffe 20, Planeten 2, bankrott", sweep.second_prompt(t, w, [g]))
            d = sweep.draft(t, g, "v1", "beta")
            self.assertEqual(d["bugreport"]["vars"]["what_where"], "save game, 2152.01.01 to 2162.01.01")
            self.assertIn("3 of 4 empires", d["bugreport"]["txt"]["problem"])
        for bad in ("", "[]", '{"rows": 5}', '{"rows": [{"kind": "x"}]}'):
            file.write_text(bad, encoding="utf-8")
            with mock.patch.object(t, "FILE", file):
                self.assertEqual(t.sure(t.build()), [])


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.app.app_dir = self.dir = Path(self.app.CASES).parent
        self.win = sweep.show(self.app)
        self.win.cmb_area.current(list(sweep.AREAS).index("saves"))
        self.win.load()
        self.win.btn_saves.invoke()
        self.w, = [x for x in self.win.winfo_children() if isinstance(x, timelinewin.Window)]
        p = mock.patch.object(timelinewin.winhelp, "running", lambda name: self.playing)
        p.start()
        self.addCleanup(p.stop)
        self.playing = False

    def files(self, *worlds, **k):
        return [save(self.dir / f"{n}.sav", date, realms, **k) for n, (date, realms) in enumerate(worlds)]

    def go(self):
        self.w.run()
        end = time.time() + 20
        while self.w.busy and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.app.update()
        self.assertFalse(self.w.busy)

    def test_from_the_saves_to_midas(self):
        w = self.w
        w.choose(self.files(world("2152.01.01"), world("2162.01.01", (1, 2, 3))))
        self.go()
        self.assertEqual(len(w.tree.get_children()), 3)
        self.assertIn("3 von 4 Reichen der Gruppe, 0 von 5 der übrigen", w.txt.get("1.0", "end"))
        self.assertEqual([g.title for g in self.win.found], [GIANT])
        w.tree.selection_set(w.tree.get_children()[:2])
        self.app.update()
        w.btn_own.invoke()
        self.assertIn("eigene Auswahl", w.txt.get("1.0", "end"))

    def test_refused_stopped_and_not_next_to_the_game(self):
        w = self.w
        w.choose(self.files(world("2152.01.01")))
        self.assertEqual(str(w.btn.cget("state")), "disabled")                                # einer ist kein Verlauf
        a, = self.files(world("2152.01.01"))
        b = save(self.dir / "anders.sav", *world("2162.01.01"), world="B")
        w.choose([a, b])
        self.playing = True
        w.run()
        self.assertTrue(not w.busy and "Stellaris läuft" in w.lbl.cget("text"))
        self.playing = False
        self.go()
        self.assertIn("nicht zum selben Spiel", w.lbl.cget("text"))
        self.assertEqual(w.tree.get_children(), ())


if __name__ == "__main__":
    unittest.main()
