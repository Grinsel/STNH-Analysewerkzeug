"""Der Name des Repos steht im Code nur an einer Stelle. Start: python -m unittest discover tests"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import guide  # noqa: E402
import guidesite  # noqa: E402
import newversion  # noqa: E402
import ourrepo  # noqa: E402
import signin  # noqa: E402
import trouble  # noqa: E402

BEFORE = "STNH-Analyse" + "werkzeug"             # so hieß es bis Ende 2026, geteilt geschrieben, sonst fände der Test sich selbst


class Name(unittest.TestCase):
    def files(self) -> dict[str, str]:
        try:
            names = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.split("\n")
        except (OSError, subprocess.SubprocessError):
            self.skipTest("kein Git")
        return {n: (ROOT / n).read_text(encoding="utf-8", errors="replace") for n in names if n and not n.startswith("convo/") and n != "versionen.json" and (ROOT / n).suffix not in (".png", ".ico") and (ROOT / n).is_file()}

    def test_the_old_name_is_gone(self):
        self.assertEqual([n for n, text in self.files().items() if BEFORE.lower() in text.lower()], [])

    def test_only_one_place_in_the_code(self):
        found = [n for n, text in self.files().items() if ourrepo.REPO in text and n.endswith((".py", ".pyw", ".js", ".yml", ".bat")) and not n.startswith("tests/")]
        self.assertEqual(found, ["ourrepo.py"])

    def test_the_guides_lead_there(self):
        for n, text in self.files().items():
            if n.endswith(".md"):
                for name in re.findall(rf"github\.com/{ourrepo.OWNER}/([\w.\-]+)", text):
                    with self.subTest(file=n):
                        self.assertIn(name, (ourrepo.REPO, "stnh-reports"))

    def test_everything_uses_it(self):
        name = f"{ourrepo.OWNER}/{ourrepo.REPO}"
        for url in (guide.FILES, guidesite.HOME, newversion.API, newversion.NOTES, newversion.FILES, trouble.ISSUE, signin.TOOL_API):
            self.assertIn(f"/{name}/", url + "/")
            self.assertTrue(url.startswith("https://"))
        self.assertEqual(guide.SITE, f"https://spock55000.github.io/{ourrepo.REPO}/")
        self.assertIn(signin.TOOL_API, signin.OURS)


if __name__ == "__main__":
    unittest.main()
