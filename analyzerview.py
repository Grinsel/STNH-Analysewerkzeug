"""
Eine oder zwei Partien in Grinsels Log-Analyzer öffnen (analyzer/index.html). Daneben entsteht eine Datei mit den Logs, der Browser liest beide von der Platte.
Kein Server, kein offener Port, kein Internet. Die Dateien liegen in spiellogs/_ansicht und werden beim nächsten Öffnen ersetzt.
"""
from __future__ import annotations

import base64
import gzip
import json
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "analyzer" / "index.html"
VIEW = "_ansicht"
# Auspacken im Browser, dann derselbe Weg wie beim Hineinziehen von Dateien
LOADER = """<script src="logs.js"></script>
<script>
(async () => {
  if (!window.ARGUS_LOGS || !window.ARGUS_LOGS.length) return;
  try {
    const files = [];
    for (const x of window.ARGUS_LOGS) {
      const bytes = Uint8Array.from(atob(x.data), c => c.charCodeAt(0));
      const text = new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')));
      files.push(new File([await text.arrayBuffer()], x.name));
    }
    window.ARGUS_LOGS = null;
    await stageFiles(files);
    document.getElementById('analyzeBtn').click();
  } catch (err) {
    alert('A.R.G.U.S.: ' + err);
  }
})();
</script>
"""


def build(folder: Path, logs: list[tuple[str, bytes]]) -> Path:
    """logs: [(Name der Partie, ganzer Text)]. Zwei stehen im Analyzer als zwei Läufe nebeneinander."""
    page, view = PAGE.read_text(encoding="utf-8"), Path(folder) / VIEW
    at = page.rindex("</body>")
    view.mkdir(parents=True, exist_ok=True)
    rows = [{"name": name + ".log", "data": base64.b64encode(gzip.compress(data, 6)).decode("ascii")} for name, data in logs]
    (view / "logs.js").write_text("window.ARGUS_LOGS = " + json.dumps(rows).replace("<", "\\u003c") + ";\n", encoding="utf-8")
    out = view / "index.html"
    out.write_text(page[:at] + LOADER + page[at:], encoding="utf-8")
    return out


def show(page: Path) -> bool:
    return webbrowser.open(page.as_uri())
