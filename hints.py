"""
Ein Satz zu jedem Knopf, jedem Auswahlfeld und jedem Schalter: Was passiert, geht etwas hinaus, ändert sich etwas? Hier stehen die Texte zu allem, was seinen Hinweis
nicht schon beim Anlegen bekommt (tips.tip). Zugeordnet wird nach der deutschen Beschriftung, bei Auswahlfeldern nach dem Wort davor.

  TEXTS    Beschriftung -> Satz, oder (Satz, warum es gerade grau ist)
  NEEDS    was keinen braucht: Es wiederholte nur die Beschriftung
  install  einmal für das ganze Werkzeug, auch für Fenster, die später aufgehen. Mit dem Finger: lange drücken zeigt den Satz, ohne den Knopf auszulösen
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import lang
import touch
from lang import tr
from tips import Tip, tip

CLASSES = ("TButton", "TCheckbutton", "TRadiobutton", "TCombobox", "TMenubutton")
LONG, STAY = 600, 5000                           # Millisekunden: so lange drücken, und so lange bleibt der Hinweis dann stehen
NEEDS_NONE = {"Schließen", "Abbrechen", "OK", "Ja", "Nein", ""}
ROW = "Markiere zuerst eine Zeile."
BUSY = "Gerade läuft noch etwas. Danach geht es wieder."

TEXTS: dict[str, str | tuple[str, str]] = {
    # Oben im Fenster
    "✅ Testplan": "Öffnet deine Liste mit Punkten, die du im Spiel prüfen willst.",
    "⚙ Einstellungen": "Ordner, Aussehen, Sprache und KI einstellen.",
    "❓ Anleitung": "Öffnet die Anleitung zu deiner Stufe im Browser.",
    "ℹ Version {} – was ist neu?": "Zeigt, was sich in den letzten Versionen geändert hat.",
    "⏹ Abbrechen": "Hält die laufende Arbeit an. Dein Fall bleibt, wie er ist.",
    "Verstanden": "Schließt den Hinweis.",
    # Fehlersuche
    "＋ Neuer Fall": "Legt den offenen Fall ab und beginnt einen leeren. Nichts geht verloren.",
    "Laden": "Öffnet den gewählten Fall. Der offene wird vorher gespeichert.",
    "📂 Debug": "Öffnet den Ordner mit den Protokollen zu diesem Fall.",
    "💡 Aus diesem Fall …": ("Macht aus dem offenen Fall einen Vorschlag. Der Fall bleibt.", BUSY),
    "💡 Kein Fehler? Neuer Vorschlag": "Beginnt einen Verbesserungsvorschlag statt eines Fehlers.",
    "📋 Bild aus Zwischenablage": "Hängt das Bild an, das du zuletzt kopiert hast, zum Beispiel mit Win + Umschalt + S.",
    "🖼 Datei …": "Hängt ein Bild von deinem PC an den Fall.",
    "👁 Bild lesen": ("Liest den Text aus dem Bild und schreibt ihn in die Beschreibung.", "Hänge zuerst ein Bild an."),
    "💾 Spielstände auswerten …": "Sucht in deinen Spielständen nach dem, worum es im Fall geht. Es wird nur gelesen.",
    "🔎  Im Mod suchen": "Sucht in den Dateien der Mod nach den Begriffen aus deiner Beschreibung. Ohne KI, es geht nichts hinaus.",
    "🔁 Ähnliche Fehler suchen": ("Sucht dieselbe Ursache an anderen Stellen der Mod.", "Dafür braucht der Fall zuerst eine Analyse."),
    "☁ Fragen": ("Schickt deine Frage mit dem Verlauf an die KI.", BUSY),
    "⤢ Großes Fenster": "Zeigt diesen Text in einem eigenen Fenster, auch für den zweiten Bildschirm.",
    "📋 Prompt kopieren": "Kopiert alles, was eine KI im Browser für die Analyse braucht. Es schickt nichts ab.",
    "📋 Kopieren": "Legt den Text in die Zwischenablage.",
    "Gegenprüfung durch zweiten Durchgang": "Eine zweite Anfrage prüft die erste Analyse. Das dauert länger und zählt als weitere Anfrage.",
    # Lokalisierung
    "▶  Scannen": ("Sucht in der Mod nach fehlenden Texten. Es wird nur gelesen.", BUSY),
    "🌐 Sprachlücken …": "Zeigt Texte, die in einer Sprache fehlen, und hilft beim Ergänzen.",
    "↗ Fall öffnen": ("Öffnet den Fall, der zu dieser Zeile gehört.", "Zu dieser Zeile gibt es noch keinen Fall."),
    "Nur neue": ("Zeigt nur, was seit der letzten Version der Mod dazugekommen ist.", "Dafür braucht es zwei Suchläufe mit verschiedenen Versionen."),
    "→ Sammelbericht": "Macht aus den markierten Zeilen einen Bericht. Gesendet wird noch nichts.",
    "„Fehlt EN + DE“ nur mit Beleg": "Blendet Zeilen aus, bei denen nicht sicher ist, ob das Spiel den Text wirklich braucht.",
    "CSV-Export": "Speichert die Tabelle als Datei, zum Beispiel für Excel.",
    "👁 Vorschau": ("Zeigt, wie der Text im Spiel ungefähr aussieht.", ROW),
    # Bugreport
    "🌐 Felder ins Englische (lokal)": ("Übersetzt deine deutschen Felder mit der KI auf deinem PC. Der deutsche Text lässt sich zurückholen.", BUSY),
    "🌐 Felder ins Englische": ("Übersetzt deine deutschen Felder. Der deutsche Text lässt sich zurückholen.", BUSY),
    "↶ Deutsch zurück": ("Holt den deutschen Text zurück, der vor dem Übersetzen dastand.", "Es wurde noch nichts übersetzt."),
    "Neuester": "Hängt deinen neuesten Spielstand an.",
    "Wählen …": "Wählt einen bestimmten Spielstand aus.",
    "Dateien …": "Hängt weitere Dateien an den Bericht.",
    "Aus Fehlersuche": "Übernimmt die Bilder aus der Fehlersuche.",
    "error.log anhängen:": "Legt das Fehlerprotokoll des Spiels bei. Dein Benutzername wird vorher herausgenommen.",
    "game.log-Auszug": "Legt die letzten Zeilen des Spielprotokolls bei. Dein Benutzername wird vorher herausgenommen.",
    "Lösung in der Testmod getestet": "Sagt im Bericht, dass die Lösung im Spiel schon funktioniert hat.",
    "Problem und Ursache als Kasten": "Stellt beides im Beitrag als Kasten dar, dann ist es leichter zu finden.",
    "Langer Bericht: kurzer Beitrag, Rest als Datei": "Discord erlaubt nur kurze Beiträge. Der Rest kommt dann als Datei dazu.",
    "⇦ Aus Fehlersuche übernehmen": "Füllt leere Felder aus dem offenen Fall. Was du geschrieben hast, bleibt.",
    "Leeren": "Leert die Felder dieses Berichts, nach einer Rückfrage.",
    "↺ von vorn": "Beginnt beim Einfügen wieder mit dem ersten Teil.",
    "↗ Forum": "Öffnet das Bugforum in Discord.",
    "⌨ Mit Taste {}": "Jeder Druck auf diese Taste kopiert den nächsten Teil des Beitrags.",
    "🌐 Vorschau und melden …": ("Zeigt genau, was öffentlich wird. Gesendet wird erst dort und nach einem Ja.", BUSY),
    "Trotzdem melden …": "Meldet, obwohl es schon einen ähnlichen Bericht gibt. Vorher siehst du alles.",
    "Vom Bericht lösen …": "Trennt den Fall vom Bericht im Repo. Dort ändert sich nichts.",
    "Es gibt keinen Absturzbericht": "Anklicken, wenn das Spiel keinen Ordner zum Absturz angelegt hat. Dann fragt das Werkzeug nicht mehr danach.",
    "💥 Stellaris-Absturz anhängen …": "Sucht den Absturzbericht des Spiels und legt ihn bei. Vorher siehst du, was darin steht.",
    # Meldungen
    "💡 Neuer Vorschlag": "Beginnt einen Verbesserungsvorschlag. Gesendet wird nichts.",
    "Fall öffnen": ("Öffnet den markierten Fall in der Fehlersuche.", ROW),
    "↗ Beitrag": ("Öffnet den Beitrag oder Bericht zu diesem Fall.", "Dieser Fall ist noch nirgends gemeldet."),
    "⚖ Vorsortieren …": ("Lässt eine KI die Entwürfe durchsehen: Was ist wahrscheinlich ein Fehler, was nicht? Vorher steht da, was es kostet.", BUSY),
    "⧉ Zusammenlegen …": ("Macht aus mehreren Fällen einen. Vorher siehst du, was übernommen wird.", "Markiere zuerst mindestens zwei Fälle."),
    "🔁 Bitte nachtesten?": "Sucht gemeldete Fälle, deren Stellen sich in der neuen Beta geändert haben.",
    "nur diese": "Zeigt nur Fälle, die du bitte nachtestest.",
    # Testplan
    "Immer im Vordergrund": "Das Fenster bleibt über allen anderen stehen, auch über dem Spiel im Fenstermodus.",
    "Nur offene": "Blendet geprüfte Punkte aus. Gelöscht wird nichts.",
    "Reich …": "Trägt für viele Punkte auf einmal ein, um welches Reich es geht.",
    "Alles wieder offen": "Beginnt einen neuen Durchgang mit den angehakten Listen. Der jetzige Stand wird vorher gesichert.",
    "Aus Datei …": "Liest eine Textliste mit Punkten ein und legt eine Kopie in den Ordner „testplaene“.",
    "Liste": ("Die markierte Liste umbenennen oder entfernen.", ROW),
    "✎ Ändern": ("Ändert Titel, Schritte und was richtig wäre.", "Wähle zuerst einen Punkt."),
    "↗ Entwurf öffnen": "Öffnet den Entwurf, der aus diesem Punkt entstanden ist.",
    "✓  Ja, passt": ("Hakt den Punkt ab und springt zum nächsten offenen.", "Wähle zuerst einen Punkt."),
    "✗  Nein, Fehler": ("Legt einen Entwurf mit Bild und neuestem Spielstand an. Gesendet wird nichts.", "Wähle zuerst einen Punkt."),
    "–  Nicht prüfbar": ("Merkt sich, dass sich der Punkt gerade nicht testen lässt.", "Wähle zuerst einen Punkt."),
    "⏳  Später": ("Stellt den Punkt zurück. Er kommt am Ende noch einmal dran.", "Wähle zuerst einen Punkt."),
    "Verknüpfen": ("Verbindet den Punkt mit diesem Fall. Dein Ergebnis wird dort zum Nachtest.", ROW),
    "Verknüpfung lösen": ("Trennt Punkt und Fall. Beide bleiben.", "Der Punkt ist mit keinem Fall verknüpft."),
    "Eintragen": "Trägt das Reich bei den gewählten Punkten ein.",
    "So lassen": "Schließt das Fenster, ohne etwas einzutragen.",
    "Speichern": "Speichert deine Eingabe auf diesem PC.",
    "In welche Liste?": "Dorthin kommt der neue Punkt.",
    # Testpool und Punkte für andere
    "🌐 Öffentlich senden": ("Schickt genau den Text darunter unter deinem GitHub-Namen hinaus, nach einer Rückfrage.", "Es gibt noch nichts zu senden, oder du bist nicht bei GitHub angemeldet."),
    "✋ Ich teste das": ("Merkt den Punkt für dich vor. Die anderen sehen es erst nach dem Senden.", "Markiere zuerst einen Punkt."),
    "✋ Ich teste es auch": "Merkt den Punkt auch für dich vor. Zwei Ergebnisse schaden nicht.",
    "↩ Zurückgeben": ("Gibt den Punkt wieder frei. Die anderen sehen es erst nach dem Senden.", "Markiere zuerst einen Punkt."),
    "Abschließen": ("Nur fürs Team: Niemand muss den Punkt mehr testen.", "Markiere zuerst einen Punkt."),
    "Wieder öffnen": ("Nur fürs Team: Der Punkt soll noch einmal getestet werden.", "Markiere zuerst einen Punkt."),
    "Ergebnisse aus meinem Testplan": ("Sammelt, was du im Testplan abgehakt hast. Gesendet wird noch nichts.", "In deinem Testplan gibt es noch keine neuen Ergebnisse zu diesen Punkten."),
    "Doch nicht": ("Nimmt die Vormerkung für die markierten Punkte zurück.", "Markiere zuerst einen Punkt."),
    "Nur freie Punkte": "Zeigt nur Punkte, die gerade niemand testet und die noch kein Ergebnis haben.",
    "Noch nicht von mir getestet": "Blendet Punkte aus, zu denen es schon ein Ergebnis von dir gibt.",
    "↻ Neu laden": "Holt den neuesten Stand von der Webseite. Es wird nur gelesen.",
    "↗ Seite „Neuer Testplan“": "Öffnet die Webseite, auf der Entwickler einen Testplan anlegen.",
    # Abgleichen
    "🔄 Neu laden": "Liest die Berichte noch einmal von der Webseite. Es wird nur gelesen.",
    "Markierte holen": ("Legt aus den markierten Berichten eigene Fälle an. Im Repo ändert sich nichts.", ROW),
    "Der vom Repo": ("Setzt bei dir den Stand, den das Repo hat.", ROW),
    "Nur hier behalten": ("Dein Stand bleibt. Das Werkzeug fragt erst wieder, wenn sich etwas ändert.", ROW),
    "Später": ("Stellt es bis zum nächsten Abgleich zurück.", ROW),
    "🌐 Meinen ins Repo geben …": ("Öffnet die Vorschau, um deinen Stand öffentlich zu machen. Gesendet wird erst dort.", ROW),
    "Schon entschiedene zeigen": "Zeigt auch Zeilen, bei denen du dich schon entschieden hast.",
    "🌐 Melden …": ("Öffnet den Fall mit der Vorschau. Gesendet wird erst dort und nach einem Ja.", ROW),
    "🌐 Alle fehlenden melden …": ("Zeigt eine Liste aller Fälle, die im Repo fehlen. Gesendet wird erst dort.", "Es fehlt kein Fall mit einem Beitrag in Discord."),
    "↗ Bericht": ("Öffnet den Bericht, zu dem die Antwort gehört.", ROW),
    # Melden
    "🌐 Öffentlich melden": ("Schickt den Bericht so hinaus, wie er in der Vorschau steht, nach einer Rückfrage.", "Es fehlt noch etwas, oder du bist nicht bei GitHub angemeldet. Der Grund steht daneben."),
    "Ohne Berichte-Repo fertig": "Schließt den Fall ab, ohne ihn ins Berichte-Repo zu schicken.",
    "↗ Formular im Browser": "Öffnet das ausgefüllte Formular bei GitHub. Abgeschickt wird erst dort von dir.",
    "angehängt": "Anhaken, sobald du die Datei im Browser hineingezogen hast.",
    "📂 Ordner öffnen": "Öffnet den Ordner im Explorer.",
    "↗ Bericht öffnen": "Öffnet den Bericht bei GitHub.",
    "↗ Spielernamen herausnehmen": "Öffnet eine Hilfe, um Spielernamen aus dem Spielstand zu entfernen.",
    "↗ github.com/login/device": "Öffnet die Seite von GitHub, auf der du den Code eingibst.",
    # Problem melden
    "Debug-Verlauf öffnen": "Zeigt, was das Werkzeug zuletzt getan hat.",
    "🖼 Bild dazu …": "Legt ein Bild zu deiner Meldung.",
    "🌐 Auf GitHub melden …": ("Öffnet die Vorschau. Gesendet wird erst nach einem Ja.", "Schreibe zuerst, was passiert ist."),
    "🗑 Alte Einträge löschen": "Legt alte Fehlermeldungen des Werkzeugs in den Papierkorb, nach einer Rückfrage.",
    "↺ Neu zusammenstellen": "Stellt den Text darunter aus deinen Feldern neu zusammen.",
    "Nein, behalten": "Deine Eingaben bleiben für das nächste Mal stehen.",
    "Ja, Felder leeren": "Leert die Felder. Das lässt sich nicht zurücknehmen.",
    "💾 Speichern …": "Speichert den Text als Datei auf deinem PC.",
    # Einstellungen
    "Auf Standard zurücksetzen": "Farbe, Form, Icon, Größe und Fensterplätze wie beim ersten Start. Alles andere bleibt.",
    "Jetzt neu starten": "Startet das Werkzeug neu, damit die Größe gilt. Dein Fall wird vorher gespeichert.",
    "Ich benutze keine lokale KI (Ollama wird dann weder gesucht noch gestartet)": "Alles, was die KI auf deinem PC braucht, verschwindet aus dem Werkzeug. Zurück geht es jederzeit.",
    "🧭 Experte einrichten …": "Führt Schritt für Schritt durch alles, was eine KI braucht.",
    "ChatGPT: So geht es": "Erklärt, wie es mit ChatGPT im Browser geht.",
    "↺ Wie von Anfang an": "Stellt Auswahl und Reihenfolge der KIs wieder her.",
    "Schlüssel löschen": ("Löscht den Schlüssel von diesem PC. Beim Anbieter bleibt er gültig.", "Es ist kein Schlüssel hinterlegt."),
    "Verbindung testen": ("Schickt eine kleine Anfrage, um den Schlüssel zu prüfen. Sie zählt auf dein Kontingent.", "Trage zuerst einen Schlüssel ein."),
    "↗ Preise": "Öffnet die Preisliste des Anbieters im Browser.",
    "↗ Bedingungen": "Öffnet die Nutzungsbedingungen des Anbieters im Browser.",
    "Standard": "Stellt die Vorgabe wieder her.",
    "✏ Falschen Text melden …": "Meldet einen Fehler in der Übersetzung dieses Werkzeugs, mit Vorschau.",
    "🛠 Problem melden …": "Meldet ein Problem mit diesem Werkzeug, nicht mit der Mod.",
    "⬆ Nach neuer Version sehen …": "Sieht nach, ob es eine neue Version dieses Werkzeugs gibt. Eingespielt wird nie von selbst.",
    "🧹 Alte Sicherungen aufräumen": "Legt alte Programmstände in den Papierkorb, nach einer Rückfrage. Deine Fälle bleiben.",
    "Bei Farbschwäche: Blau und Orange statt Grün und Rot": "Gut und schlecht sind dann auch ohne Rot und Grün zu unterscheiden.",
    # Anfänger
    "📋 Meine Meldungen": "Zeigt alles, was du schon gemeldet hast.",
    "◀ Zurück": "Einen Schritt zurück. Deine Eingaben bleiben.",
    "Weiter ▶": ("Zum nächsten Schritt.", "Auf dieser Seite fehlt noch etwas. Der Grund steht darüber."),
    "🗑 Verwerfen": "Wirft diese Meldung weg, nach einer Rückfrage.",
    "Mehr Funktionen …": "Wechselt zu einer Stufe mit mehr Möglichkeiten. Zurück geht es jederzeit.",
    "＋ Neuer Bericht": "Beginnt eine neue Meldung. Die offene wird vorher gespeichert.",
    "Anderen Spielstand wählen …": "Nimmt einen anderen Spielstand als den neuesten.",
    "Ordner wählen …": "Zeigt dem Werkzeug, wo dieser Ordner liegt.",
    "↗ stnh_bugs_forum in Discord öffnen": "Öffnet das Forum für Fehler in Discord.",
    "↗ Einladung zum Discord-Server": "Öffnet die Einladung im Browser. Du brauchst sie nur einmal.",
    "🌐 Ohne Discord: nur ins Berichte-Repo melden …": "Zeigt die Vorschau für das öffentliche Berichte-Repo. Gesendet wird erst dort.",
    # Testmod
    "Testmod einrichten": "Legt eine eigene kleine Mod an, in der du Lösungen ausprobierst. STNH selbst bleibt unverändert.",
    "✎ Kopie anlegen und bearbeiten": "Kopiert die Datei in deine Testmod und öffnet sie dort.",
    "Andere Datei …": "Wählt eine andere Datei aus der Mod.",
    "✎ Bearbeiten": ("Öffnet deine Kopie im Editor.", ROW),
    "Datei herausnehmen": ("Nimmt die Datei aus der Testmod. Sie kommt ins Archiv und ist nicht weg.", ROW),
    "In die Felder laden": ("Holt den Vorschlag in die Felder darunter. Geändert wird noch nichts.", ROW),
    "Markierte als Textkorrektur speichern": ("Speichert die markierten Vorschläge in deiner Testmod.", ROW),
    "Original aus STNH laden": "Holt den jetzigen Text aus der Mod in die Felder.",
    "Textkorrektur speichern": "Speichert den Text in deiner Testmod. STNH selbst bleibt unverändert.",
    "Text herausnehmen": ("Nimmt die Korrektur aus deiner Testmod.", ROW),
    "✓ funktioniert": ("Merkt sich, dass die Änderung im Spiel gewirkt hat.", ROW),
    "✗ funktioniert nicht": ("Merkt sich, dass die Änderung im Spiel nicht gewirkt hat.", ROW),
    "↺ ungetestet": ("Nimmt das Ergebnis wieder zurück.", ROW),
    "→ Bugreport (getestete Lösung)": "Übernimmt deine getestete Lösung in den Bericht. Gesendet wird nichts.",
    "Fehlversuche kurz erwähnen": "Nennt im Bericht auch, was nicht geholfen hat.",
    "⚙ Ordner eintragen …": "Öffnet die Liste deiner Fassungen in den Einstellungen.",
    "nur was meine Fälle oder die Testmod betrifft": "Blendet alle anderen Änderungen aus.",
    # Auswahlfelder, nach dem Wort davor
    "Status": "Wie weit der Fall ist. Das ändert nur deine Liste, im Repo ändert sich nichts.",
    "Status setzen": "Setzt den Status bei allen markierten Fällen, nur bei dir.",
    "Tag": "Zeigt nur Fälle mit diesem Tag.",
    "Modell": "Welches Modell auf deinem PC antworten soll.",
    "Prüfer": "Welche KI die erste Analyse gegenprüft.",
    "Größe": "Vergrößert Schrift und Knöpfe im ganzen Werkzeug.",
    "Reich": "Um welches Reich geht es? Du kannst auch etwas Eigenes eintippen.",
    "Für welche Punkte?": "Bei welchen Punkten das Reich eingetragen wird.",
    "Mod-Version:": "Für welche Version der Mod der Plan gilt.",
}


def german(w: tk.Misc) -> str:
    """Beschriftung auf Deutsch, wie im Quelltext."""
    try:
        return (lang._shown.get(w) or str(w.cget("text"))).strip()
    except tk.TclError:
        return ""


def before(w: tk.Misc) -> str:
    """Bei einem Auswahlfeld: sein Name fürs Protokoll, sonst das Wort davor."""
    if name := getattr(w, "log_name", ""):
        return name
    try:
        kids = w.master.pack_slaves()
        at = kids.index(w)
    except (tk.TclError, ValueError):
        return ""
    return next((german(k) for k in reversed(kids[:at]) if isinstance(k, ttk.Label)), "")


PATTERNS = [(re.compile("(.*?)".join(re.escape(p) for p in k.split("{}"))), v) for k, v in TEXTS.items() if "{}" in k]


def entry(w: tk.Misc) -> str | tuple[str, str] | None:
    for key in (german(w), before(w)):
        if key and (got := TEXTS.get(key) or TEXTS.get(key.rstrip(":")) or TEXTS.get(key.partition(" (")[0])):
            return got
        if key and (got := next((v for rx, v in PATTERNS if rx.fullmatch(key)), None)):
            return got
    return None


def text_for(w: tk.Misc) -> str:
    """Der ganze Hinweis, auf Deutsch. Leer, wenn es keinen gibt."""
    own = getattr(w, "_tip", None)
    got = entry(w)
    text, why = got if isinstance(got, tuple) else (got or "", "")
    said = (own.text if own and own.text else "") or text
    return said if not (why and grey(w)) or why in said else f"{tr(said)} {tr(why)}".strip()


def grey(w: tk.Misc) -> bool:
    try:
        return bool(w.instate(["disabled"]))
    except (tk.TclError, AttributeError):
        return False


def ready(w: tk.Misc) -> Tip | None:
    """Hängt den Hinweis an, wenn es einen gibt."""
    if getattr(w, "_tip", None) is None and entry(w):
        tip(w, "")
    return getattr(w, "_tip", None)


def install(app: tk.Misc) -> None:
    held: dict = {"job": None, "at": None}

    def enter(e):
        new = getattr(e.widget, "_tip", None) is None
        if isinstance(e.widget, tk.Misc) and (t := ready(e.widget)) and new:
            t._wait()

    def stop(_=None):
        if held["job"]:
            app.after_cancel(held["job"])
            held["job"] = None

    def press(e):
        stop()
        if isinstance(e.widget, tk.Misc) and touch.by_finger() and (t := ready(e.widget)):
            held["job"] = app.after(LONG, lambda: long(e.widget, t))

    def long(w, t: Tip):
        """Lange gedrückt: Der Satz steht da, und beim Loslassen geschieht nichts."""
        held["job"] = None
        if w.winfo_exists():
            w.state(["!pressed"])
            t.show()
            w.after(STAY, t.hide)
    def held_down(e):
        """Langes Drücken mit dem Finger wird in Windows zum Rechtsklick, die linke Taste meldet es gar nicht erst. Mit der Maus geht es dadurch auch."""
        w = e.widget
        if isinstance(w, tk.Misc) and not w.bind("<Button-3>") and not w.bind("<ButtonRelease-3>") and (t := ready(w)):
            stop()
            t.show()
            w.after(STAY, lambda: w.winfo_exists() and t.hide())
    for name in CLASSES:
        app.bind_class(name, "<Enter>", enter, add="+")
        app.bind_class(name, "<ButtonRelease-3>", held_down, add="+")
        if name in ("TButton", "TCheckbutton", "TRadiobutton"):      # die übrigen klappen schon beim Drücken auf
            app.bind_class(name, "<ButtonPress-1>", press, add="+")
            app.bind_class(name, "<ButtonRelease-1>", stop, add="+")
