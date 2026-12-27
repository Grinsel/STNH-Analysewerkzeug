"""
KI im Internet mit eigenem Schlüssel. Zurzeit nur Gemini, ein weiterer Anbieter braucht nur einen Eintrag in PROVIDERS.

  PROVIDERS   feste Liste: Adresse, Modelle, Seiten zum Nachlesen. Eine frei eintragbare Adresse gibt es mit Absicht nicht, sonst könnte der Schlüssel irgendwohin gehen
  key, keep   der Schlüssel, nur im Anmeldespeicher von Windows (signin.Vault), je Anbieter ein eigener Eintrag
  turn        eine Anfrage im Format von OpenAI, passend für localtools.converse. Die KI darf dort nur suchen und lesen, wie die lokale

Der Schlüssel steht im Kopf der Anfrage, nie in der Adresse und nie in einer Meldung. Weiterleitungen folgt http.client nicht, sie gelten als Fehler.
Beschreibung: https://aistudio.google.com/docs/openai (laut Google noch „beta“)
"""
from __future__ import annotations

import http.client
import json
import re
import socket
import ssl
import sys
import urllib.parse
from dataclasses import dataclass

import cases as cs
import costs
import signin

ROOM = 200_000                                   # so viele Token bekommt sie höchstens auf einmal, auch wenn das Modell mehr kann: Jedes kostet
WAIT = 300                                       # Sekunden ohne ein Zeichen
MOST = 8 << 20                                   # Bytes je Antwort
SAID = 200                                       # Zeichen aus einer Fehlermeldung des Anbieters


@dataclass(frozen=True)
class Model:
    id: str
    context: int                                 # Token laut Anbieter
    note: str = ""


@dataclass(frozen=True)
class Provider:
    id: str
    name: str
    company: str
    url: str
    models: tuple[Model, ...]                    # das erste ist die Vorgabe
    key_page: str
    prices: str
    limits: str
    terms: str


PROVIDERS = {"gemini": Provider("gemini", "Gemini", "Google", "https://generativelanguage.googleapis.com/v1beta/openai/",
                                (Model("gemini-3.8-flash", 1_048_576), Model("gemini-3.5-flash-lite", 1_048_576, "sparsam"), Model("gemini-helium", 1_048_576), Model("gemini-4-hydrogen", 1_048_576),
                                 Model("gemini-4-carbon", 1_048_576, "nur mit Abrechnung")),      # Stand 27.12.2026, https://aistudio.google.com/docs/models
                                "https://aistudio.google.com/apikey", "https://aistudio.google.com/docs/pricing", "https://aistudio.google.com/rate-limit", "https://ai.google.dev/gemini-api/terms")}


class Failed(RuntimeError):
    """Der Text ist fertig für die Anzeige."""


# --------------------------------------------------------------------------
# Schlüssel und Modell
# --------------------------------------------------------------------------

_vaults: dict[str, signin.Vault] = {}


def vault(p: Provider) -> signin.Vault:
    if p.id not in _vaults:
        _vaults[p.id] = signin.Vault(f"ARGUS (STNH) {p.name}", f"Schlüssel für {p.name}, angelegt von A.R.G.U.S.")
    return _vaults[p.id]


def key(p: Provider) -> str:
    return str((vault(p).read() or {}).get("token") or "")


def keep(p: Provider, text: str) -> None:
    """Nur was ein Schlüssel sein kann: Ein Zeilenumbruch darin könnte den Kopf der Anfrage verändern."""
    text = text.strip()
    if not re.fullmatch(r"[\x21-\x7e]{20,300}", text):
        raise Failed("Das sieht nicht nach einem Schlüssel aus. Bitte ganz und ohne Leerzeichen einfügen.")
    vault(p).write({"token": text, "login": p.name})


def forget(p: Provider) -> None:
    vault(p).drop()


def ready(engine: str) -> bool:
    return engine in PROVIDERS and bool(key(PROVIDERS[engine]))


def model(p: Provider, cfg: dict) -> Model:
    chosen = cfg.get("cloud_models")
    wish = chosen.get(p.id) if isinstance(chosen, dict) else ""
    return next((m for m in p.models if m.id == wish), p.models[0])


CUT = "Die Antwort ist abgeschnitten, der Schluss fehlt."


# --------------------------------------------------------------------------
# Anfragen
# --------------------------------------------------------------------------

def connect(p: Provider) -> http.client.HTTPConnection:
    return http.client.HTTPSConnection(urllib.parse.urlsplit(p.url).netloc, timeout=WAIT, context=ssl.create_default_context())


def cut(sock) -> None:
    """Verbindung sofort trennen, aus einem anderen Faden. Unter Windows wacht ein wartendes Lesen nur auf, wenn der Anschluss wirklich geschlossen wird."""
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    if sys.platform == "win32" and (n := sock.detach()) >= 0:
        socket.close(n)


def _said(raw: str, secret: str) -> str:
    """Meldung des Anbieters, kurz und ohne den Schlüssel."""
    try:
        d = json.loads(raw)
        d = d[0] if isinstance(d, list) and d else d
        raw = str(d["error"]["message"] if isinstance(d["error"], dict) else d["error"])
    except (ValueError, KeyError, TypeError, IndexError):
        raw = re.sub(r"<[^>]*>", " ", raw)
    return " ".join((raw.replace(secret, "…") if secret else raw).split())[:SAID]


def limit(raw: str, header: str = "") -> tuple[float, str]:
    """(Wartezeit in Sekunden, „Minute“ oder „Tag“) aus der Meldung zu einer Grenze. Was nicht dasteht, ist 0 oder leer."""
    m = re.search(r'"retryDelay"\s*:\s*"(\d+(?:\.\d+)?)s"', raw) or re.search(r"retry in (\d+(?:\.\d+)?)\s?s\b", raw, re.I) or re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*", header or "")
    span = "Tag" if re.search(r"per[\s_-]?day", raw, re.I) else "Minute" if re.search(r"per[\s_-]?minute", raw, re.I) else ""
    return float(m[1]) if m else 0.0, span


def failure(p: Provider, code: int, raw: str, secret: str, name: str = "", retry: str = "") -> Exception:
    """HTTP-Fehler in einfachen Worten. retry: Kopfzeile „Retry-After“."""
    said = _said(raw, secret)
    told = f"\n{p.company} meldet: „{said}“" if said else ""
    low = said.lower()
    if code == 401 or code == 400 and "api key" in low or code == 403 and "key" in low:
        return Failed(f"{p.company} nimmt den Schlüssel nicht an ({code}). Bitte unter ⚙ Einstellungen, „KI“ neu eintragen.{told}")
    if code == 403:
        return Failed(f"{p.company} erlaubt das mit diesem Schlüssel nicht (403). Vielleicht braucht das Konto eine Bestätigung oder die Abrechnung.{told}")
    if code in (402, 429):
        out = costs.UsedUp(f"Die Grenze bei {p.name} ist erreicht.\nWie viele Anfragen dir zustehen, steht nur in deinem Konto bei {p.company}.{told}")
        out.wait, out.span = limit(raw, retry) if code == 429 else (0.0, "Tag")      # 402: Es fehlt Geld, Warten hilft nicht
        return out
    if code == 404:
        return Failed(f"Das Modell {name} gibt es bei {p.company} nicht mehr oder nicht für dein Konto (404).{told}")
    if 300 <= code < 400:
        return Failed(f"{p.company} wollte auf eine andere Adresse weiterleiten ({code}). Das lehnt das Werkzeug ab, sonst ginge der Schlüssel mit.")
    if code >= 500:
        return Failed(f"{p.name} ist gerade überlastet oder gestört ({code}). Bitte später noch einmal versuchen.{told}")
    return Failed(f"{p.company} hat die Anfrage nicht angenommen ({code}).{told}")


def ending(name: str, end: str, answered: bool) -> str:
    """Satz, wenn eine Antwort nicht von selbst zu Ende war. end: was der Anbieter oder Ollama als Grund nennt."""
    end = end.lower()
    if end in ("length", "max_tokens"):
        return CUT if answered else f"{name} hat die erlaubte Länge verbraucht, ohne eine Antwort zu schreiben. Bitte noch einmal versuchen oder ein anderes Modell wählen."
    if "content_filter" in end or end in ("safety", "prohibited_content", "recitation"):
        return (f"{name} hat die Antwort mittendrin gesperrt, der Schluss fehlt." if answered else f"{name} hat die Antwort gesperrt, sein Filter hat etwas im Text beanstandet.") + " Das liegt nicht an deinem Fall. Hilfreich ist oft eine andere KI."
    return ""


def unclear(review: str) -> str:
    """Ein abgeschnittenes Gutachten bestätigt nichts und widerlegt nichts."""
    return re.sub(r"(URTEIL:\s*\**\s*)(?:BESTÄTIGT|TEILWEISE|WIDERLEGT)", r"\1UNKLAR", review, flags=re.I)


class Parts:
    """Setzt die Antwort aus ihren Stücken zusammen. Was dabei steht und das Werkzeug nicht kennt, bleibt erhalten: Gemini verlangt seine „thought_signature“ unverändert zurück."""

    def __init__(self):
        self.message: dict = {"role": "assistant", "content": ""}
        self.calls: list[dict] = []
        self.at: dict[int, dict] = {}                        # laufende Nummer -> ihr letzter Aufruf
        self.usage: dict = {}
        self.end = ""

    def add(self, d: dict) -> str:
        """Ein Stück. Ergebnis: neuer Text."""
        if isinstance(d.get("usage"), dict):
            self.usage = d["usage"]
        choice = (d.get("choices") or [{}])[0]
        self.end = choice.get("finish_reason") or self.end
        delta = choice.get("delta") or choice.get("message") or {}
        for k, v in delta.items():
            if k not in ("role", "content", "tool_calls") and v:
                self.message[k] = v
        for c in delta.get("tool_calls") or []:
            self._call(c)
        text = delta.get("content") or ""
        self.message["content"] += text
        return text

    def _call(self, c: dict):
        no, ident = c.get("index") if isinstance(c.get("index"), int) else len(self.calls), c.get("id")
        old = self.at.get(no)
        if old is None or ident and old.get("id") and ident != old["id"]:      # mehrere Aufrufe kommen manchmal alle mit der Nummer 0
            old = self.at[no] = {"id": ident or f"call_{len(self.calls)}", "type": "function", "function": {"name": "", "arguments": ""}}
            self.calls.append(old)
        f = c.get("function") or {}
        old["function"]["name"] = old["function"]["name"] or str(f.get("name") or "")
        args = f.get("arguments")
        old["function"]["arguments"] += args if isinstance(args, str) else json.dumps(args) if args else ""
        for k, v in c.items():
            if k not in ("index", "id", "type", "function") and v:
                old[k] = v                                   # extra_content.google.thought_signature

    def done(self) -> dict:
        """Wie localtools.converse es braucht. „message“ geht genau so wieder zurück."""
        if self.calls:
            self.message["tool_calls"] = self.calls
        read, wrote = (int(self.usage.get(k) or 0) for k in ("prompt_tokens", "completion_tokens"))
        total = max(int(self.usage.get("total_tokens") or 0), read + wrote)      # was sie nachdenkt, steckt bei manchen nur in der Summe
        return {"content": self.message["content"], "thinking": "", "calls": self.calls, "tokens": total, "read": read, "wrote": total - read,
                "cached": int((self.usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0), "message": self.message, "end": self.end}


def clean(m: dict) -> dict:
    """Benutzernamen in Pfaden gehen nie hinaus. Eigene Nachrichten der KI bleiben unverändert."""
    return m if m.get("role") == "assistant" else m | {"content": cs.private(str(m.get("content") or ""))}


def turn(p: Provider, secret: str, name: str, messages: list[dict], tools: list | None = None, stopped=lambda: False, tell=lambda text: None, opened=lambda sock: None) -> dict:
    """Eine Anfrage. opened(Verbindung): damit „Abbrechen“ auch wirkt, während noch nichts kommt. Von selbst wiederholt wird nichts."""
    body = {"model": name, "stream": True, "stream_options": {"include_usage": True}, "messages": [clean(m) for m in messages]} | ({"tools": tools} if tools else {})
    path = urllib.parse.urlsplit(p.url).path + "chat/completions"
    conn, got, there = connect(p), Parts(), False
    try:
        conn.connect()
        there = True
        opened(conn.sock)
        conn.request("POST", path, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json", "Authorization": f"Bearer {secret}", "User-Agent": "ARGUS"})
        with conn.getresponse() as r:
            if r.status != 200:
                raise failure(p, r.status, r.read(20000).decode("utf-8", "replace"), secret, name, r.getheader("Retry-After") or "")
            size = 0
            for raw in r:
                size += len(raw)
                if size > MOST:
                    got.end = "length"
                if stopped() or size > MOST:
                    break
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                line = line[5:].strip()
                if line == "[DONE]":
                    break
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                d = d[0] if isinstance(d, list) and d else d
                if not isinstance(d, dict):
                    continue
                if d.get("error"):
                    code = d["error"].get("code") if isinstance(d["error"], dict) else 0
                    raise failure(p, code if isinstance(code, int) else 500, line, secret, name)
                if text := got.add(d):
                    tell(text)
    except (OSError, http.client.HTTPException, ValueError) as exc:      # ValueError: Verbindung von „Abbrechen“ geschlossen
        if stopped():
            return got.done()                                # der Aufrufer sieht selbst nach und verwirft es
        raise Failed(f"{p.name} hat zu lange nichts geschickt. Bitte noch einmal versuchen." if there and isinstance(exc, TimeoutError) else
                     f"{p.name} ist nicht zu erreichen. Gibt es gerade eine Verbindung ins Internet?") from None      # ohne die Vorgeschichte: Dort könnte die Anfrage stehen
    finally:
        opened(None)
        conn.close()
    return got.done()
