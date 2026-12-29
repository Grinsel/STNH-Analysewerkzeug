"""Webseite der Anleitungen in einem echten Browser ohne Fenster: Ist immer der angeklickte Abschnitt hervorgehoben? Start: python -m unittest discover tests"""
import functools
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import guidesite as gs  # noqa: E402

BROWSERS = (*(rf"{os.environ.get(x, 'C:')}\\{y}" for x in ("ProgramFiles", "ProgramFiles(x86)") for y in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe")), *(shutil.which(x) or "" for x in ("google-chrome", "chromium", "chrome")))
WIDE, NARROW = (1300, 900), (500, 900)
# Ohne Fenster gibt es keine Bilder und darum keine Ereignisse beim Rollen: Die Probe meldet sie selbst
PROBE = """addEventListener("load", async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), out = {clicks: [], n: 0}, toc = document.getElementById("toc");
  const on = () => [...toc.querySelectorAll("a.on")].map(a => a.hash).join(" "), told = async () => { dispatchEvent(new Event("scroll")); await wait(100); };
  const says = a => { a.addEventListener("click", e => e.preventDefault(), {once: true}); a.click(); return +(a.hash.slice(4) || 0); }, french = document.querySelector("#lang a[lang=fr]");
  const heads = JSON.parse(document.body.dataset.heads);
  await wait(100);
  out.first = on();
  for (const a of toc.querySelectorAll("#toc>ul a")) {
    out.n++;
    a.click();
    await told();
    const nr = says(french);
    if (on() !== a.hash || "#" + encodeURIComponent(heads[nr]) !== a.hash) out.clicks.push([a.hash, on(), heads[nr]]);
  }
  const all = [...toc.querySelectorAll("#toc>ul a")], roll = async y => {                    // solange Bilder nachladen, springt der Browser von selbst zur Sprungmarke zurück: dann noch einmal
    for (let n = 0; n < 9; n++) {
      dispatchEvent(new WheelEvent("wheel"));
      scrollTo(0, y);
      await told();
      if (y ? scrollY + innerHeight >= document.documentElement.scrollHeight - 2 : !scrollY) break;
    }
  };
  await roll(0);
  out.top = on();
  await roll(1e6);
  out.bottom = [on(), all.at(-1).hash];
  all[1].click();
  await told();
  all[0].click();
  await told();
  out.back = [on(), all[0].hash];
  const inside = document.querySelector('#text p a[href^="#"], #text li a[href^="#"]');
  if (inside) { inside.click(); await told(); out.inside = [on(), inside.hash]; }
  const box = document.getElementById("find");
  box.value = "a.r.g.u.s";
  box.dispatchEvent(new Event("input"));
  const hit = [...document.querySelectorAll("#hits a")].find(a => a.pathname === location.pathname && a.hash);
  if (hit) { const to = hit.hash; hit.click(); await told(); out.hit = [on(), to]; }
  const pre = document.createElement("pre");
  pre.id = "probe";
  pre.textContent = JSON.stringify(out);
  document.body.append(pre);
});"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class InTheBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.browser = next((b for b in BROWSERS if b and Path(b).is_file()), "")
        if not cls.browser:
            assert not os.environ.get("GITHUB_ACTIONS"), "auf GitHub gibt es immer einen Browser"
            raise unittest.SkipTest("kein Browser")
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(tmp.cleanup)
        cls.out = Path(tmp.name) / "seite"
        gs.Site().build(cls.out)
        (cls.out / "probe.js").write_text(PROBE, encoding="utf-8")
        for f in cls.out.glob("*/*.html"):
            f.write_text(f.read_text(encoding="utf-8").replace("</body>", '<script src="../probe.js"></script></body>'), encoding="utf-8")
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(cls.out)))
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.at = f"http://127.0.0.1:{server.server_port}/"

    def look(self, page: str, size: tuple[int, int]) -> dict:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            got = subprocess.run([self.browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-sandbox", "--force-prefers-reduced-motion", f"--user-data-dir={d}", f"--window-size={size[0]},{size[1]}", "--virtual-time-budget=60000", "--dump-dom", self.at + page],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120).stdout
        found = re.search(r'<pre id="probe">(.*?)</pre>', got, re.S)
        self.assertTrue(found, got[-500:])
        return json.loads(html.unescape(found[1]))

    def test_the_clicked_one_is_marked(self):
        for page in (*(f"de/{x}.html" for x in gs.LEVELS), "ru/experte.html"):
            for size in (WIDE, NARROW):
                with self.subTest(page=page, size=size):
                    got = self.look(page, size)
                    self.assertGreaterEqual(got["n"], 9)
                    self.assertEqual(got["clicks"], [])                                       # [angeklickt, hervorgehoben, nach dem Wechsel der Sprache]
                    self.assertEqual((got["first"], got["top"]), ("", ""))                    # über dem ersten Kapitel
                    for what in ("bottom", "back", "inside", "hit"):
                        if what in got:
                            self.assertEqual(*got[what], what)

    def test_an_address_with_a_mark(self):
        mark = "17-bekannte-grenzen"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            f = self.out / "de" / "nur.html"
            f.write_text((self.out / "de" / "fortgeschritten.html").read_text(encoding="utf-8").replace('<script src="../probe.js"></script>', ""), encoding="utf-8")
            got = subprocess.run([self.browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-sandbox", f"--user-data-dir={d}", "--window-size=1300,900", "--virtual-time-budget=3000", "--dump-dom", f"{self.at}de/nur.html#{mark}"],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120).stdout
        self.assertEqual(re.findall(r'<a href="#([^"]+)" class="on"', got), [mark])


if __name__ == "__main__":
    unittest.main()
