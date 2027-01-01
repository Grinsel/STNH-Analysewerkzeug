"""
Nimmt die Bilder für die Anleitungen auf, mit erfundenen Beispielen. Läuft nur auf GitHub: Dort stört es niemanden, und es gibt keine echten Namen und Pfade.

  python tests/guide_pictures.py <Zielordner> [Sprache]

Deutsch gehört nach anleitung/bilder, Englisch nach anleitung/en/bilder. Alle übrigen Sprachen zeigen die englischen.
"""
import json
import os
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import appcase  # noqa: E402
import gui  # noqa: E402
import hardware  # noqa: E402
import locate  # noqa: E402
import reposync  # noqa: E402
import role  # noqa: E402
import signin  # noqa: E402
import tasks  # noqa: E402
import tellrepo  # noqa: E402

OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("bilder").resolve()
LANG = sys.argv[2] if len(sys.argv) > 2 else "de"
EVENTS = """namespace = STH_example
country_event = {
	id = STH_example.12
	title = STH_example.12.name
	desc = STH_example.12.desc
	is_triggered_only = yes
	option = {
		name = STH_example.12.a
	}
}
country_event = {
	id = STH_example.13
	title = STH_example.13.name
	desc = STH_example.13.desc
	is_triggered_only = yes
	option = {
		name = STH_example.12.a
	}
}
"""
TEXTS = """l_english:
 STH_example.12.name:0 "Signal from the Example Nebula"
 STH_example.12.desc:0 "The scout ship reports a signal. [From.GetName] wants to know more."
 STH_example.13.name:0 "Signal from the Example Nebula Lost"
 STH_example.13.desc:0 "The signal is gone."
 STH_example.12.a:0 "Interesting."
"""
SHOOT = ("Add-Type -AssemblyName System.Drawing; $x,$y,$w,$h = $env:ARGUS_RECT.Split(','); $b = New-Object System.Drawing.Bitmap([int]$w,[int]$h); $g = [System.Drawing.Graphics]::FromImage($b); "
         "$g.CopyFromScreen([int]$x,[int]$y,0,0,$b.Size); $b.Save($env:ARGUS_TARGET,[System.Drawing.Imaging.ImageFormat]::Png)")


class Case(appcase.AppCase):
    def runTest(self):
        pass

    def shoot(self, win, name: str, level: str = "anfaenger"):
        win.lift()
        win.attributes("-topmost", True)
        end = time.time() + 2
        while time.time() < end:
            self.app.update()
            time.sleep(.02)
        rect = f"{win.winfo_rootx()},{win.winfo_rooty()},{win.winfo_width()},{win.winfo_height()}"
        subprocess.run(["powershell.exe", "-NoProfile", "-Command", SHOOT], check=True, env=os.environ | {"ARGUS_RECT": rect, "ARGUS_TARGET": str(OUT / f"{level}_{name}.png")})
        win.attributes("-topmost", False)

    def idle(self):
        end = time.time() + 60
        while self.app._busy and time.time() < end:
            self.app.update()
            time.sleep(.02)
        self.app.update()

    def take(self):
        app, page = self.app, self.app.report_page
        OUT.mkdir(parents=True, exist_ok=True)
        mod, base = Path(self.mods[locate.BETA]), Path(app.CASES).parent
        for name, text in {"events/STH_example.txt": EVENTS, "localisation/english/example_l_english.yml": TEXTS}.items():
            (mod / name).parent.mkdir(parents=True, exist_ok=True)
            (mod / name).write_text(text, encoding="utf-8-sig" if name.endswith("yml") else "utf-8")
        game, logs, saves = base / "game_root", base / "log_dir", base / "save_root" / "beispiel_1"
        for d in (game / "common", logs, saves):
            d.mkdir(parents=True, exist_ok=True)
        (game / "launcher-settings.json").write_text(json.dumps({"rawVersion": "v4.6.2", "version": "Beispiel v4.6.2"}), encoding="utf-8")
        (logs / "error.log").write_text("[12:00:00][example.cpp:1]: Error in STH_example.12\n", encoding="utf-8")
        with zipfile.ZipFile(saves / "2245.03.01.sav", "w") as z:
            z.writestr("meta", 'version="v4.6.2"\nname="Example Federation"\ndate="2245.03.01"\n')
            z.writestr("gamestate", 'galaxy={ template="huge" }\nplayer={ { name="x" country=0 } }\n')
        app.withdraw = lambda: None
        app.set_role(role.PLAYER)
        app.set_language(LANG)
        self.tk_show(app, "1100x760+0+0")
        app.cfg["choose_level"] = True
        app.set_mode("anfaenger")
        self.tk_show(app, "1100x520+0+0")
        self.shoot(app, "1")
        self.tk_show(app, "1100x760+0+0")
        app._first_choice("anfaenger")
        app.go_to("bug")
        b = app.beginner
        page.vars["title"].set("Event window shows no empire name")
        app._set_text(b.txt, "The event window has an empty space where the name of the other empire should be. I expected to see its name there.")
        b.var_game_text.set("Signal from the Example Nebula")
        page.vars["recent_action"].set("Sent a scout ship to the nebula")
        page.vars["game_mode"].set("single")
        subprocess.run(["powershell.exe", "-NoProfile", "-Command", SHOOT], check=True, env=os.environ | {"ARGUS_RECT": "0,0,200,120", "ARGUS_TARGET": str(base / "screenshot.png")})
        app.set_image(base / "screenshot.png", auto_read=False)
        self.shoot(app, "2")
        b.next()
        self.idle()
        print("Events:", b._events)
        self.shoot(app, "3")
        if b._events:
            b.lst.selection_set(0)
            b._choose()
        b.next()
        for key, value in (("empire", "Example Federation"), ("year", "2245"), ("map", "Milky Way (huge)")):
            page.vars[key].set(value)
        self.shoot(app, "4")
        b.next()
        page.var_link.set("https://discord.com/channels/111111111111111111/222222222222222222")
        self.shoot(app, "5")
        account = signin.Account(appcase.NoKey("Test")) if signin.Account.__init__.__code__.co_argcount > 1 else signin.Account()
        account.vault = appcase.NoKey("Test")
        account.vault.kept = {"token": "x", "until": time.time() + 9999, "refresh": "", "refresh_until": 0, "login": "beispiel" if LANG == "de" else "example"}
        page.link_entered()
        with mock.patch.object(tellrepo.Window, "ask_may", lambda s: None):
            win = tellrepo.Window(app, account, closing=True)
            self.tk_show(win, "820x700+40+0")
            self.shoot(win, "6")
            win.destroy()
        self.start()
        self.search()
        self.tasks()

    def start(self):
        """Startseite für Anfänger: etwas angefangen, und das Team hat eine Frage."""
        app, link = self.app, "https://github.com/Spock55000/stnh-reports/issues/77"
        for day, case in (("2026-12-29_100000", {"title": "Event window shows no empire name", "desc": "x", "status": "gemeldet", "link": link, "report": link, "sent": True, "bugreport": {"vars": {"title": "Event window shows no empire name"}, "txt": {}}}),
                          ("2026-12-30_100000", {"title": "Trade window shows a raw key", "desc": "x", "bugreport": {"vars": {"title": "Trade window shows a raw key"}, "txt": {}}})):
            (app.CASES / f"{day}.json").write_text(json.dumps(case), encoding="utf-8")
        app.refresh_cases()
        reposync._quietly(app, [{"number": 77, "kind": "bug", "title": "x", "status": "question", "reporter": "x", "edition": "beta", "created": "2026-12-29", "tags": ["Bug"], "history": [], "notes": [{"by": "Kira", "team": True, "date": "2026-12-31", "text": "Which empire did you play?"}]}], "31.12.2026")
        app.go_to("start")
        self.tk_show(app, "1100x520+0+0")
        self.shoot(app, "7")

    def search(self):
        """Der Bereich „Fall“, nachdem gesucht wurde."""
        app = self.app
        app.set_mode("fortgeschritten")
        app.set_role(role.TESTER)
        self.tk_show(app, "1300x760+0+0")
        app.go_to("bug")
        app.new_case()
        app.var_title.set("Event window shows no empire name")
        app._set_text(app.txt_desc, "The window STH_example.13 has an empty space where the name should be.")
        app.update()
        app.search_now()
        self.idle()
        app.show_step(2)
        self.shoot(app, "1", "fortgeschritten")

    def tasks(self):
        """„Aufgaben“ der Entwickler, angemeldet, aber ohne Verbindung."""
        app = self.app

        def bug(n, title, status="open", **more):
            return {"number": n, "title": title, "kind": "bug", "status": status, "tags": ["Bug", "Event"], "notes": [], "again": [], "too": 0, "closed": "", "created": f"2026-12-{n % 28 + 1:02}", "reporter": "Tester"} | more
        rows = [bug(101, "Example station does not build its module", where="common/buildings/STH_example.txt, events/STH_example.txt", cause="- `events/STH_example.txt`, line 214: the flag is set after the check", recent_action="Queued the module", year="2245", empire="Example Empire",
                    map="Milky Way (huge)", mode="Singleplayer", mod_version="aaaa1111", game_version="4.6.2", summary="The module can be queued but never finishes.", problem="1. Build the station\n2. Queue the module\n3. Wait: it stays at 0 %", too=2, severity="high"),
                bug(104, "Game closes when the example menu opens", tags=["Bug", "Crash"], where="interface/example.gui"), bug(107, "Trade window shows a raw key", "seen", severity="low", tags=["Localization (Text)"]),
                bug(109, "Example fleet costs twice", "to be fixed", severity="medium", tags=["Economy"], notes=[{"by": "Kira", "team": True, "date": "2026-12-30", "text": "Status: To be Fixed"}]), bug(112, "Event fires for the wrong empire", "confirmed")]
        app.tasks_page.account = mock.Mock(login="Dev")
        with mock.patch.object(tasks, "fetch", lambda: (rows, "31.12.2026")), mock.patch.object(tasks, "levels", lambda: {}):
            app.set_role(role.DEV)
            app.go_to("tasks")
            app.tasks_page.load()
            end = time.time() + 30
            while app.tasks_page.busy and time.time() < end:
                app.update()
                time.sleep(.02)
            self.shoot(app, "2", "fortgeschritten")

    @staticmethod
    def tk_show(win, size: str):
        """Wirklich nach vorn, anders als in den Tests."""
        win.tk.call("wm", "geometry", win._w, size)
        win.tk.call("wm", "state", win._w, "normal")


if __name__ == "__main__":
    if not os.environ.get("GITHUB_ACTIONS"):
        sys.exit("Nur auf GitHub.")
    case = Case()
    case.setUp()
    with mock.patch.object(hardware, "cards", lambda: ["NVIDIA GeForce RTX 4070, 12 GB, driver 572.16"]), mock.patch.object(hardware, "memory", lambda: "32 GB"):
        case.take()
    print("\n".join(p.name for p in OUT.glob("*.png")))
    os._exit(0)
