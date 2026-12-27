"""Skriptdateien lesen und schreiben (scriptfile.py), ohne Fenster. Start: python -m unittest discover tests"""
import difflib
import random
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import scriptfile as sf  # noqa: E402


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.f = Path(tmp.name) / "a.txt"

    def doc(self, data: bytes) -> sf.Doc:
        self.f.write_bytes(data)
        return sf.read(self.f)


class Bytes(Case):
    def test_unchanged_is_the_same_byte_for_byte(self):
        for data in (b"", b"a = 1", b"a = 1\n", b"a\r\nb\r\n", b"\xef\xbb\xbfl_german:\r\n A:0 \"\xc3\xa4\"\r\n", b"a\nb\r\nc\n", b"a\rb\n", "ü\u2028x\n😀\n".encode(), b"\xef\xbb\xbf\xef\xbb\xbfa\n", b"a\n\n\n"):
            d = self.doc(data)
            self.assertTrue(d.fine, data)
            self.assertEqual(sf.encode(d, d.text), data)

    def test_only_what_was_typed_changes(self):
        self.assertEqual(sf.encode(d := self.doc(b"\xef\xbb\xbfa\r\nb\r\n"), d.text.replace("b", "b\nneu")), b"\xef\xbb\xbfa\r\nb\r\nneu\r\n")
        d = self.doc(b"a\nb\r\nc\nd\ne\r\n")                                                    # gemischt: jede alte Zeile behält ihr Ende
        self.assertEqual(sf.encode(d, d.text.replace("c", "c\nneu")), b"a\nb\r\nc\nneu\nd\ne\r\n")

    def test_unreadable_is_only_for_looking(self):
        for data in (b"\xe4\xf6", b"a\0b"):
            self.assertFalse(self.doc(data).fine)


class Brackets(Case):
    def test_where_it_does_not_fit(self):
        self.assertEqual(sf.brackets('a = { b = "}" # }\n}\n'), [])
        self.assertEqual([n for n, _ in sf.brackets("a = {\n}\n}\n")], [3])
        n, why = sf.brackets("a = {\n b = {\n}\nc = {\n}\n")[0]
        self.assertEqual(n, 4)                                                                  # nicht am Ende der Datei, sondern wo es auffällt
        self.assertIn("Zeile 1", why)
        self.assertEqual([n for n, _ in sf.brackets("a = {\n b = {\n")], [2])

    def test_partner(self):
        lines = ['a = { b = "}" # }', " c = { d }", "}"]
        self.assertEqual(sf.partner(lines, 0, 4), (2, 0))
        self.assertEqual(sf.partner(lines, 2, 0), (0, 4))
        self.assertEqual((sf.partner(lines, 1, 5), sf.partner(lines, 0, 0), sf.partner(lines, 0, 11)), ((1, 9), None, None))
        self.assertIsNone(sf.partner(["a = {"], 0, 4))


class Diffs(Case):
    def test_same_as_the_slow_way(self):
        rnd = random.Random(7)
        for _ in range(60):
            a = [f"zeile {rnd.randrange(8)}" for _ in range(rnd.randrange(0, 25))]
            b = list(a)
            for _ in range(rnd.randrange(0, 4)):
                at = rnd.randrange(len(b) + 1)
                b[at:at + rnd.randrange(3)] = [f"neu {rnd.randrange(99)}"] * rnd.randrange(3)
            text = sf.diff(a, b)
            self.assertEqual(self.patched(a, text), b)
            self.assertEqual(text == "", a == b)

    @staticmethod
    def patched(a, text):
        """Den Unterschied wieder einbauen."""
        out, at = [], 0
        for line in text.split("\n") if text else []:
            if line.startswith("@@"):
                start, count = (line.split(" ")[1][1:] + ",1").split(",")[:2]
                start = int(start) - (1 if int(count) else 0)
                out += a[at:start]
                at = start
            elif line.startswith("+"):
                out.append(line[1:])
            else:
                assert a[at] == line[1:], (a[at], line)
                at += 1
                if line.startswith(" "):
                    out.append(line[1:])
        return out + a[at:]

    def test_fast_in_a_long_file(self):
        a = [f"\tschluessel_{n} = {{ wert = {n % 7} }}" for n in range(19000)]
        b = list(a)
        b[9000] = "neu"
        t0 = time.perf_counter()
        self.assertEqual(len(sf.diff(a, b).split("\n")), 7)
        self.assertLess(time.perf_counter() - t0, 1)


class Keeping(Case):
    def test_drafts_survive_and_belong_to_one_file(self):
        base = self.f.parent
        d = sf.Drafts(base / "e", base / "testmod", "common/a.txt")
        self.assertIsNone(d.get())
        self.assertTrue(d.keep("getippt", "abc"))
        self.assertEqual(sf.Drafts(base / "e", base / "testmod", "common/a.txt").get(), ("getippt", "abc"))
        self.assertIsNone(sf.Drafts(base / "e", base / "testmod", "common/b.txt").get())
        d.file.write_text("{halb", encoding="utf-8")
        self.assertIsNone(d.get())
        d.drop()
        d.drop()

    def test_backup_never_leaves_its_folder(self):
        self.f.write_bytes(b"alt")
        copy = sf.backup(self.f, self.f.parent / "s", "common/a.txt")
        self.assertEqual(copy.read_bytes(), b"alt")
        self.assertRaises(ValueError, sf.backup, self.f, self.f.parent / "s", "../../x.txt")
        sf.write(self.f, b"neu")
        self.assertEqual((self.f.read_bytes(), list(self.f.parent.glob("*.tmp"))), (b"neu", []))


if __name__ == "__main__":
    unittest.main()
