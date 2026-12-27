"""Das Git, das Fork mitbringt (versions.find_git). Start: python -m unittest discover tests"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import versions as vs  # noqa: E402


class Find(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.fork = Path(tmp.name) / "Fork"
        real = os.path.isfile
        for target, name, value in ((vs.shutil, "which", lambda n: None), (vs.os.path, "isfile", lambda p: str(p).startswith(tmp.name) and real(p))):      # ein echtes Git auf diesem PC zählt nicht
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.dict(os.environ, {"LOCALAPPDATA": tmp.name})
        p.start()
        self.addCleanup(p.stop)

    def put(self, *parts) -> str:
        exe = self.fork.joinpath(*parts, "git.exe")
        exe.parent.mkdir(parents=True)
        exe.write_bytes(b"")
        return str(exe)

    def test_none(self):
        self.assertIsNone(vs.find_git())

    def test_the_newest_by_number(self):
        self.put("gitInstance", "2.9.1", "bin")
        self.assertIn("2.9.1", vs.find_git())
        new = self.put("git", "2.56.1", "cmd")
        self.put("git", "2.56.1", "bin")
        self.assertEqual(vs.find_git(), new)
        self.fork.joinpath("git", "3.0.0").mkdir()                              # ein leerer Ordner stört nicht
        self.assertEqual(vs.find_git(), new)


if __name__ == "__main__":
    unittest.main()
