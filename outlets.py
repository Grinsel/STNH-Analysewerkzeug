"""
Benutzt der Tester Discord? Die Einstellung „Discord benutzen“, Vorgabe an. Das ist die einzige Stelle, die es entscheidet.
Solange er den Haken nicht selbst gesetzt hat, gilt der gemeinsame Schalter der Entwickler (settings.json im Berichte-Repo, zuletzt gelesener Stand).

  discord  True, solange sie an ist
  use      umschalten: andere Texte (WORDS), und alles in app.outlets kommt oder geht

Aus heißt: Niemand wird mehr nach einem Link gefragt, gemeldet wird nur im Berichte-Repo. Vorhandene Links bleiben im Fall, und Fälle, die nur in Discord stehen, gelten weiter als gemeldet.
Neue Bedienelemente nur für Discord gehören in app.outlets.add(…), neue Texte mit „Discord“ oder „Forum“ in WORDS. tests/test_outlets.py sucht in allem Sichtbaren nach beiden Wörtern.
"""
from __future__ import annotations

import lang

KEY = "use_discord"
OWN, ALL = "discord_own", "discord_for_all"      # hat der Tester den Haken selbst gesetzt? Und was gilt für alle, True, False oder noch nie gelesen
PLACE, APP, BROWSER = "discord_place", "app", "browser"      # Einstellung: wo Beiträge aufgehen
_on = True

ENGLISH = "Texte aus dem Spiel in Anführungszeichen dürfen"
# Text mit Discord -> derselbe ohne. {} steht für beliebigen Text
WORDS = {
    "Discord": "Beitrag von früher",
    "Nach Discord": "Bericht melden",
    "Für Discord (English)": "Für den Bericht (English)",
    "Forum-Titel": "Titel des Berichts",
    "Titel im Forum": "Titel (englisch)",
    "Titel im Forum (englisch)": "Titel (englisch)",
    "leer = der Titel darüber. Das Forum ist englisch": "leer = der Titel darüber. Berichte sind englisch",
    "Beitrag (Discord-Markdown)": "So sieht der Bericht aus",
    f"Bitte auf Englisch schreiben, das Forum ist englisch. {ENGLISH} in deiner Sprache bleiben.": f"Bitte auf Englisch schreiben, Berichte sind englisch. {ENGLISH} in deiner Sprache bleiben.",
    f"Bitte auf Englisch schreiben oder selbst übersetzen, das Forum ist englisch. {ENGLISH} bleiben.": f"Bitte auf Englisch schreiben oder selbst übersetzen, Berichte sind englisch. {ENGLISH} bleiben.",
    f"Noch deutsch. Das Forum ist englisch, bitte umschreiben. {ENGLISH} bleiben:": f"Noch deutsch. Berichte sind englisch, bitte umschreiben. {ENGLISH} bleiben:",
    "Noch deutsch (Forum ist englisch) – „🌐 Felder ins Englische“ klicken oder anpassen. Spieltexte in „…“ dürfen deutsch bleiben:": "Noch deutsch (Berichte sind englisch) – „🌐 Felder ins Englische“ klicken oder anpassen. Spieltexte in „…“ dürfen deutsch bleiben:",
    "Kein Link zum Beitrag eingetragen. In Discord: Rechtsklick auf den Beitrag → Link kopieren.": "Zu diesem Fall gibt es noch keinen Bericht.",
    "Bitte zuerst den Link zum Beitrag eintragen. In Discord: Rechtsklick auf den Beitrag → Link kopieren.": "Zu diesem Fall gibt es noch keinen Bericht.",
    "↗ Forum": "↗ Alter Beitrag",
    "↗ Beitrag in Discord": "↗ Alter Beitrag",
    "Beitrag in Discord öffnen.": "Alten Beitrag öffnen.",
    "Geöffnet in Discord. Ist dort nichts zu sehen, nimm den Browser. Den gibt es auch mit einem Rechtsklick auf den Knopf.": "Alter Beitrag geöffnet. Ist nichts zu sehen, nimm den Browser. Den gibt es auch mit einem Rechtsklick auf den Knopf.",
    "↗ In der Discord-App öffnen": "↗ In der App öffnen",
    "Welche Tags der Beitrag im Forum bekommt.": "Welche Tags der Bericht bekommt.",
    "Discord erlaubt höchstens {} Tags je Beitrag, „{}“ zählt mit. Bitte {} weniger.": "Höchstens {} Tags je Bericht, „{}“ zählt mit. Bitte {} weniger.",
    "Vorschläge haben im Forum eigene Tags, hier geht es nur um Fehler.": "Vorschläge haben eigene Tags, hier geht es nur um Fehler.",
    "im Forum:": "im Repo:",
    "gibt es im Forum nicht": "gibt es im Repo nicht",
    "im Forum erbeten": "von Entwicklern erbeten",
    "Antwort auf Englisch, für Discord": "Antwort auf Englisch",
    "Hier den Text aus Discord einfügen": "Hier den Text des Entwicklers einfügen",
    "Gilt für das Werkzeug. Berichte fürs Forum bleiben englisch.": "Gilt für das Werkzeug. Berichte bleiben englisch.",
    "Tags im Bug-Forum": "Tags für Berichte",
    "Danach richten sich Bericht, Forum und Vergleich. Das Werkzeug schlägt es nach dem Ort vor.": "Danach richten sich Bericht und Vergleich. Das Werkzeug schlägt es nach dem Ort vor.",
    "Öffentlich auf GitHub, zuerst mit einer Vorschau. Der Weg nach Discord bleibt daneben.": "Öffentlich auf GitHub, zuerst mit einer Vorschau.",
    "Forum und Repo sind englisch, bitte hier selbst übersetzen.": "Berichte sind englisch, bitte hier selbst übersetzen.",
    "Steht im Forum. Auch ins Berichte-Repo?": "Steht noch nicht im Berichte-Repo.",
    "✓ Im Forum und im Repo (Nr. {})": "✓ Im Berichte-Repo (Nr. {})",
    "Diesen Nachtrag löschen?\n\n{}: {}{}\n\nWas schon im Forum oder im Repo steht, bleibt dort.": "Diesen Nachtrag löschen?\n\n{}: {}{}\n\nWas schon im Repo steht, bleibt dort.",
    "Den Fall von diesem Bericht lösen? Der Link wird aus dem Fall genommen, und er ist wieder ein Entwurf.\n\nIm Berichte-Repo und in Discord ändert sich nichts.": "Den Fall von diesem Bericht lösen? Der Link wird aus dem Fall genommen, und er ist wieder ein Entwurf.\n\nIm Berichte-Repo ändert sich nichts.",
    "🌐 Ohne Discord: nur ins Berichte-Repo melden …": "🌐  Ins Berichte-Repo melden …",
    "🌐 Auch ins Berichte-Repo melden …": "🌐  Ins Berichte-Repo melden …",
    "Dieser Bericht ist noch nicht gemeldet. Trag den Link zu deinem Beitrag ein, oder melde ohne Discord nur ins Berichte-Repo.": "Dieser Bericht ist noch nicht gemeldet. Klicke auf „🌐  Ins Berichte-Repo melden …“.",
    "Kurz und auf Englisch, zum Beispiel für Discord.": "Kurz und auf Englisch, zum Weitergeben.",
    "Der Fall ist danach wieder ein Entwurf. Steht er auch in Discord, gilt er dort weiter als gemeldet": "Der Fall ist danach wieder ein Entwurf. Gibt es einen Beitrag von früher, gilt er weiter als gemeldet",
    "Den Fall vom gelöschten Bericht lösen? Steht er auch in Discord, gilt er dort weiter als gemeldet. Sonst ist er wieder ein Entwurf.": "Den Fall vom gelöschten Bericht lösen? Gibt es einen Beitrag von früher, gilt er weiter als gemeldet. Sonst ist er wieder ein Entwurf.",
    "Kopiert, aber noch nicht gesendet. Im Beitrag einfügen (Strg + V), danach hier „steht im Forum“ anhaken.": "Kopiert, aber noch nicht gesendet.",
    "geht nach {}": "",
    "Der Fall ist gelöst. Soll er auch hier in den Papierkorb?\n\n{}\n\n⚠ Er steht auch in Discord. Der Link dorthin geht dann verloren.": "Der Fall ist gelöst. Soll er auch hier in den Papierkorb?\n\n{}\n\n⚠ Es gibt einen Beitrag von früher. Der Link dorthin geht dann verloren.",
}


def discord() -> bool:
    return _on


def use(on: bool) -> None:
    global _on
    _on = on
    lang.swap({} if on else WORDS)


def chosen(cfg: dict) -> bool:
    """Eigene Wahl. Wer Discord schon abgeschaltet hatte, bevor es den gemeinsamen Schalter gab, hat sie getroffen."""
    return cfg.get(OWN) is True or cfg.get(KEY, True) is False


def wanted(cfg: dict) -> bool:
    return cfg.get(KEY, True) is not False if chosen(cfg) else cfg.get(ALL) is not False


def start(cfg: dict) -> None:
    use(wanted(cfg))
