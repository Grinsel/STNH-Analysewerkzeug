"""
Bei GitHub anmelden und dort Berichte anlegen. Nur auf Klick, nur in den beiden Repos von Spock (OURS).

  begin, wait   Anmeldung mit einem Code, den der Tester im Browser bei GitHub eingibt („device flow“). Kein Passwort und nichts Geheimes im Werkzeug
  Vault         der Zugang im Anmeldespeicher von Windows. Er steht nie in einer Datei des Werkzeugs, in einem Protokoll oder in einem Fall
  Account       Anfragen mit diesem Zugang. Läuft er ab, holt er sich einen neuen

Fehler kommen als online.NotThere mit einer Meldung, die man dem Tester zeigen kann. Der Zugang steht nie darin.
"""
from __future__ import annotations

import json
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import ourrepo
import role
from online import NotThere

CLIENT = "Iv23liD122zn4e0kYND8"                  # Kennung der GitHub-App von Spock. Sie ist öffentlich, ein „Client secret“ gibt es hier nicht
REPO = "Spock55000/stnh-reports"
TOOL = ourrepo.NAME                              # Berichte über das Werkzeug selbst (troublewin.py)
API = f"https://api.github.com/repos/{REPO}"
TOOL_API = ourrepo.API
OURS = (API, TOOL_API)
CODE, TOKEN, ME = "https://github.com/login/device/code", "https://github.com/login/oauth/access_token", "https://api.github.com/user"
PLACE = "https://github.com/login/device"        # nur diese Seite wird geöffnet, egal was die Antwort nennt
TARGET = "ARGUS (STNH) GitHub"                   # so heißt der Eintrag im Anmeldespeicher
EARLY = 300                                      # Sekunden vor dem Ablauf schon erneuern
MOST, PAGE = 1 << 20, 64 << 20                   # Bytes je Antwort, und für eine Seite mit hundert Berichten
PAGES = 200

WHY = {"device_flow_disabled": "Für diese GitHub-App ist das Anmelden mit einem Code nicht eingeschaltet („Enable Device Flow“). Das kann nur Spock ändern.",
       "incorrect_client_credentials": "GitHub kennt diese App nicht. Stimmt die Client ID noch?",
       "expired_token": "Der Code ist abgelaufen. Bitte noch einmal anmelden.",
       "access_denied": "Die Anmeldung wurde im Browser abgelehnt.",
       "bad_refresh_token": "Die Anmeldung ist abgelaufen. Bitte noch einmal anmelden."}


class SignIn(NotThere):
    """Es braucht eine neue Anmeldung."""


class Closed(NotThere):
    """Die GitHub-App darf in diesem Repo nicht schreiben. Der Weg über den Browser geht trotzdem."""


class Unsure(NotThere):
    """Abgeschickt, aber ohne Antwort: Vielleicht ist es angekommen."""


class Refused(NotThere):
    """GitHub nimmt genau diesen Bericht nicht an. Mit anderen kann es weitergehen."""


class _Never(urllib.request.HTTPRedirectHandler):
    """Weiterleitungen gar nicht: Der Zugang ginge sonst mit."""

    def redirect_request(self, *a):
        return None


def send(url: str, data: dict | None = None, token: str = "", form: bool = False, many: bool = False, method: str = "") -> tuple[int, dict | list]:
    """(Antwort, Inhalt). form: als Formular statt als JSON, so will es die Anmeldung. many: Die Antwort ist eine Liste, sonst kommt ein leeres {} zurück. method: sonst GET oder, mit data, POST."""
    most = PAGE if many else MOST
    head = {"Accept": "application/json" if form else "application/vnd.github+json", "User-Agent": "ARGUS"} | ({"Authorization": f"Bearer {token}"} if token else {})
    body = None if data is None else urllib.parse.urlencode(data).encode() if form else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=head | ({} if form or data is None else {"Content-Type": "application/json"}), method=method or None)
    try:
        with urllib.request.build_opener(_Never).open(req, timeout=30) as r:
            code, raw = r.status, r.read(most)
    except urllib.error.HTTPError as exc:
        code, raw = exc.code, exc.read(MOST)
        exc.close()
    except (OSError, ValueError) as exc:
        early = isinstance(getattr(exc, "reason", exc), (socket.gaierror, ConnectionRefusedError, ssl.SSLCertVerificationError))      # da ging noch nichts hinaus
        if data is not None and not form and not early:
            raise Unsure("GitHub hat nicht geantwortet. Vielleicht ist es trotzdem angekommen, bitte zuerst im Repo nachsehen.") from None
        raise NotThere("GitHub ist nicht zu erreichen. Gibt es gerade eine Verbindung ins Internet?") from None
    try:
        d = json.loads(raw.decode("utf-8", "replace") or "{}")
    except ValueError:
        d = {}
    return code, d if isinstance(d, list if many else dict) else {}


# --------------------------------------------------------------------------
# Anmelden
# --------------------------------------------------------------------------

def begin() -> dict:
    """{"code": was der Tester eingibt, "device", "every", "until"}"""
    _, d = send(CODE, {"client_id": CLIENT}, form=True)
    if not isinstance(d.get("device_code"), str) or not isinstance(d.get("user_code"), str):
        raise NotThere(WHY.get(str(d.get("error")), "GitHub hat keinen Code geschickt. Bitte später noch einmal versuchen."))
    every = d.get("interval") if isinstance(d.get("interval"), int) else 5
    return {"code": d["user_code"][:20], "device": d["device_code"], "every": max(5, min(60, every)), "until": time.time() + min(1800, d.get("expires_in") if isinstance(d.get("expires_in"), int) else 900)}


def wait(started: dict, stopped, sleep=time.sleep) -> dict:
    """Fragt in dem Abstand nach, den GitHub vorgibt, bis der Code eingegeben ist. stopped(): Fenster zu?"""
    every = started["every"]
    while time.time() < started["until"]:
        sleep(every)
        if stopped():
            raise NotThere("Anmeldung abgebrochen.")
        _, d = send(TOKEN, {"client_id": CLIENT, "device_code": started["device"], "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}, form=True)
        if isinstance(d.get("access_token"), str):
            return kept(d)
        why = str(d.get("error") or "")
        if why == "slow_down":
            every += 5
        elif why != "authorization_pending":
            raise NotThere(WHY.get(why, "GitHub hat die Anmeldung nicht angenommen. Bitte noch einmal versuchen."))
    raise NotThere(WHY["expired_token"])


def kept(d: dict) -> dict:
    """Was gespeichert wird. Zeiten als Uhrzeit des Ablaufs, 0 = läuft nicht ab."""
    at = lambda k: time.time() + d[k] if isinstance(d.get(k), int) else 0
    return {"token": d["access_token"], "until": at("expires_in"), "refresh": d["refresh_token"] if isinstance(d.get("refresh_token"), str) else "", "refresh_until": at("refresh_token_expires_in")}


# --------------------------------------------------------------------------
# Anmeldespeicher von Windows
# --------------------------------------------------------------------------

class Vault:
    """Ohne Windows gilt der Zugang nur, solange das Werkzeug läuft."""
    kept: dict | None = None
    target, about = TARGET, "Zugang zum Berichte-Repo, angelegt von A.R.G.U.S."

    def __init__(self, target: str = "", about: str = ""):
        """target: eigener Eintrag, zum Beispiel für den Schlüssel einer KI (cloud.py). Ohne Angabe ist es der Zugang zu GitHub."""
        self.target, self.about = target or self.target, about or self.about

    @staticmethod
    def _api():
        import ctypes
        from ctypes import wintypes as w

        class Credential(ctypes.Structure):
            _fields_ = [("Flags", w.DWORD), ("Type", w.DWORD), ("TargetName", w.LPWSTR), ("Comment", w.LPWSTR), ("LastWritten", w.FILETIME), ("BlobSize", w.DWORD), ("Blob", ctypes.POINTER(ctypes.c_char)),
                        ("Persist", w.DWORD), ("AttributeCount", w.DWORD), ("Attributes", w.LPVOID), ("TargetAlias", w.LPWSTR), ("UserName", w.LPWSTR)]
        a = ctypes.WinDLL("advapi32", use_last_error=True)
        a.CredWriteW.argtypes = [ctypes.POINTER(Credential), w.DWORD]
        a.CredReadW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, ctypes.POINTER(ctypes.POINTER(Credential))]
        a.CredDeleteW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD]
        a.CredFree.argtypes = [ctypes.c_void_p]
        return ctypes, a, Credential

    def read(self) -> dict | None:
        if self.kept is not None or sys.platform != "win32":
            return self.kept
        ctypes, a, Credential = self._api()
        p = ctypes.POINTER(Credential)()
        if not a.CredReadW(self.target, 1, 0, ctypes.byref(p)):
            return None
        try:
            d = json.loads(ctypes.string_at(p.contents.Blob, p.contents.BlobSize).decode("utf-8"))
        except ValueError:
            d = None
        finally:
            a.CredFree(p)
        self.kept = d if isinstance(d, dict) and isinstance(d.get("token"), str) else None
        return self.kept

    def write(self, d: dict) -> None:
        self.kept = d
        if sys.platform == "win32":
            ctypes, a, Credential = self._api()
            raw = json.dumps(d).encode("utf-8")
            c = Credential(Type=1, TargetName=self.target, Comment=self.about, BlobSize=len(raw), Blob=ctypes.create_string_buffer(raw, len(raw)), Persist=2, UserName=str(d.get("login") or "GitHub"))
            if not a.CredWriteW(ctypes.byref(c), 0):
                raise NotThere("Der Anmeldespeicher von Windows hat den Zugang nicht angenommen. Er gilt nur, bis du das Werkzeug schließt.")

    def drop(self) -> None:
        self.kept = None
        if sys.platform == "win32":
            _, a, _ = self._api()
            a.CredDeleteW(self.target, 1, 0)


# --------------------------------------------------------------------------
# Anfragen
# --------------------------------------------------------------------------

class Account:
    def __init__(self, vault: Vault | None = None):
        self.vault = vault or Vault()

    @property
    def login(self) -> str:
        """Name bei GitHub, leer ohne Anmeldung."""
        return str((self.vault.read() or {}).get("login") or "")

    def finish(self, got: dict) -> str:
        """Nach dem Code: Wer ist es? Erst dann wird der Zugang gespeichert."""
        code, d = send(ME, token=got["token"])
        if code != 200 or not isinstance(d.get("login"), str):
            raise NotThere("GitHub hat die Anmeldung nicht bestätigt. Bitte noch einmal versuchen.")
        self.vault.write(got | {"login": d["login"][:60]})
        return self.login

    def sign_out(self) -> None:
        self.vault.drop()

    def _token(self) -> str:
        d = self.vault.read()
        if not d:
            raise SignIn("Bitte zuerst bei GitHub anmelden.")
        if not d.get("until") or time.time() < d["until"] - EARLY:
            return d["token"]
        if d.get("refresh") and (not d.get("refresh_until") or time.time() < d["refresh_until"]):
            _, new = send(TOKEN, {"client_id": CLIENT, "grant_type": "refresh_token", "refresh_token": d["refresh"]}, form=True)
            if isinstance(new.get("access_token"), str):
                self.vault.write(kept(new) | {"login": d.get("login", "")})
                return new["access_token"]
        self.sign_out()
        raise SignIn(WHY["bad_refresh_token"])

    def ask(self, url: str, data: dict | None = None, many: bool = False, method: str = "") -> dict | list:
        if not any(url == x or url.startswith(x + "/") for x in OURS) or "/." in url:      # der Zugang geht nie woandershin
            raise NotThere("Diese Adresse gehört zu keinem der beiden Repos.")
        if data and role.told("\n".join(str(x) for x in data.values())):      # Name oder Adresse des Entwicklungsstands gehen nie hinaus
            raise Refused(role.SECRET)
        code, d = send(url, data, self._token(), **({"many": True} if many else {}), **({"method": method} if method else {}))
        if code in (200, 201):
            return d
        if code == 401:
            self.sign_out()
            raise SignIn(WHY["bad_refresh_token"])
        if code in (403, 404, 410) and url.startswith(TOOL_API):
            raise Closed("GitHub nimmt den Bericht so nicht an. Vielleicht hat Spock die GitHub-App für dieses Repo noch nicht freigegeben. Über den Browser geht es trotzdem.")
        if code == 422:
            raise Refused("GitHub hat den Bericht nicht angenommen, vielleicht ist er zu lang.")
        raise NotThere({403: "GitHub erlaubt das nicht. Entweder hat die GitHub-App nicht das Recht „Issues: Read and write“, oder es waren gerade zu viele Anfragen.",
                        404: "GitHub findet das Berichte-Repo mit dieser Anmeldung nicht. Ist die GitHub-App dort installiert? Das kann nur Spock einrichten.",
                        410: "Im Berichte-Repo sind Berichte gerade abgeschaltet."}.get(code, f"GitHub antwortet mit einem Fehler ({code}). Bitte später noch einmal versuchen."))

    def _may(self, *names: str) -> bool:
        got = self.ask(API).get("permissions")
        return isinstance(got, dict) and any(got.get(k) is True for k in names)

    def trusted(self) -> bool:
        """Darf dieser Mensch im Repo einen Status setzen? Nur wer dort Rechte hat."""
        return self._may("triage", "push", "maintain", "admin")

    def may_push(self) -> bool:
        """Schreibrechte: Nur damit nimmt GitHub Bilder über die Schnittstelle an."""
        return self._may("push", "maintain", "admin")

    def key(self) -> str:
        """Der Zugang selbst, nur für den einen Aufruf von gh (attach.Cli)."""
        return self._token()

    def issues(self) -> list[dict]:
        """Alle Berichte im Berichte-Repo, auch geschlossene, frisch von GitHub. NotThere, wenn auch nur eine Seite fehlt: Eine halbe Liste sähe aus, als gäbe es etwas nicht."""
        out: list[dict] = []
        for page in range(1, PAGES + 1):
            got = self.ask(f"{API}/issues?state=all&per_page=100&page={page}", many=True)
            if not isinstance(got, list):
                raise NotThere("GitHub hat die Liste der Berichte nicht vollständig geschickt. Bitte später noch einmal versuchen.")
            out += [x for x in got if isinstance(x, dict) and isinstance(x.get("number"), int) and "pull_request" not in x]
            if len(got) < 100:
                return out
        raise NotThere("Im Berichte-Repo stehen mehr Berichte, als das Werkzeug durchsehen kann.")

    def comment(self, no: int, text: str) -> None:
        self.ask(f"{API}/issues/{int(no)}/comments", {"body": text})

    def comments(self, no: int) -> list[dict]:
        """Alle Kommentare unter einem Bericht, frisch von GitHub, die ältesten zuerst."""
        out: list[dict] = []
        for page in range(1, PAGES + 1):
            got = self.ask(f"{API}/issues/{int(no)}/comments?per_page=100&page={page}", many=True)
            if not isinstance(got, list):
                raise NotThere("GitHub hat die Kommentare nicht vollständig geschickt. Bitte später noch einmal versuchen.")
            out += [x for x in got if isinstance(x, dict)]
            if len(got) < 100:
                return out
        raise NotThere("Unter diesem Bericht stehen mehr Kommentare, als das Werkzeug durchsehen kann.")

    def edit(self, comment: int, text: str) -> None:
        """Einen eigenen Kommentar ändern. Welcher das sein darf, entscheidet pool.own."""
        self.ask(f"{API}/issues/comments/{int(comment)}", {"body": text}, method="PATCH")

    def body(self, no: int) -> str:
        """Der erste Beitrag eines Berichts oder Testplans, frisch von GitHub."""
        got = self.ask(f"{API}/issues/{int(no)}").get("body")
        return got if isinstance(got, str) else ""

    def rewrite(self, no: int, text: str) -> None:
        """Den ersten Beitrag ersetzen. Nur für Testpläne, siehe newpoint.append: Davor wird frisch gelesen, danach nachgesehen."""
        self.ask(f"{API}/issues/{int(no)}", {"body": text}, method="PATCH")

    def report(self, title: str, body: str, api: str = API) -> int:
        """Bericht anlegen. Ergebnis: seine Nummer."""
        d = self.ask(api + "/issues", {"title": title, "body": body})
        if not isinstance(d.get("number"), int):
            raise Unsure("GitHub hat keine Nummer genannt. Bitte im Repo nachsehen, ob der Bericht da ist.")
        return d["number"]
