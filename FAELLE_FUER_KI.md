# So legt eine KI einen Fall an

Für Claude, ChatGPT und andere KI-Programme, die auf dem PC des Testers Dateien schreiben dürfen. Der Tester erzählt einen Fund, du legst daraus einen Entwurf in ARGUS an. Das geht auch, wenn das Werkzeug zu ist.
*English: how an AI creates a case file for this tool. Write the texts in the language the tester speaks.*

## Wohin

Ein Fall ist eine Datei im Ordner `faelle` neben dieser Anleitung. Gibt es den Ordner noch nicht, lege ihn an.

**Name:** `JJJJ-MM-TT_HHMMSS.json`, also Datum und Uhrzeit von jetzt, zum Beispiel `2026-12-26_143005.json`.
Gibt es den Namen schon in `faelle` oder in `faelle/_archiv`, zähle die Sekunden weiter, bis er frei ist.

## Regeln

1. **Nur neue Dateien anlegen.** Nie eine vorhandene ändern, überschreiben, umbenennen oder löschen.
2. **Nichts erfinden.** Was der Tester nicht gesagt hat, bleibt leer. Frage lieber nach.
3. **Neue Fälle sind immer Entwürfe:** `"status": "Entwurf"`. Etwas anderes wählt nur der Tester im Werkzeug.
4. **Ein Fund, ein Fall.** Bei mehreren Funden mehrere Dateien.
5. Zeichensatz **UTF-8**, gültiges JSON. Zeilenumbrüche im Text sind `\n`.
6. **Bilder nur mit vollem Pfad** und nur, wenn es die Datei wirklich gibt. Verschiebe und ändere sie nicht.
7. Keine Passwörter, Zugangsschlüssel oder Namen anderer Personen eintragen.
8. Sag dem Tester am Ende, wie die Datei heißt und was darin leer geblieben ist.

## Felder

| Feld | Nötig? | Was hinein kommt |
|---|---|---|
| `when` | ja | Datum und Uhrzeit, `JJJJ-MM-TT HH:MM` |
| `title` | ja | kurzer Titel, höchstens 80 Zeichen |
| `desc` | ja | die Beschreibung in den Worten des Testers, dazu Event-ID, Schlüssel und Spieltexte genau so, wie sie im Spiel stehen |
| `status` | ja | `Entwurf` |
| `terms` | nein | Suchbegriffe mit Komma, zum Beispiel ein Schlüssel oder ein angezeigter Text |
| `images` | nein | Liste mit vollen Pfaden zu Bildern |
| `bugreport.vars.title` | ja | derselbe Titel wie oben |
| `bugreport.vars.…` | nein | `empire` (Reich), `year` (Spieljahr), `map` (Karte), `recent_event` (Event-ID), `recent_action` (was zuletzt getan wurde), `what_where` (wo im Spiel), `mod_version`, `game_version` |
| `bugreport.edition` | nein | `beta` oder `public`, leer = weiß ich nicht |
| `bugreport.txt.problem` | nein | das Problem für den Bericht. Leer lassen ist in Ordnung, das Werkzeug füllt es aus der Beschreibung |

Alle anderen Felder weglassen, das Werkzeug ergänzt sie. **`status` kennt noch mehr Werte** (bereit, gemeldet, angesehen, bestätigt, Rückfrage, angenommen, in Entwicklung behoben, bitte nachtesten, teilweise behoben, Tester sagt: behoben, so gewollt, Bedienfehler, behoben, abgelehnt, Duplikat). Du brauchst sie nur, um vorhandene Fälle zu verstehen.

## Beispiel

```json
{
 "when": "2026-12-26 14:30",
 "title": "Borg-Event zeigt keinen Reichsnamen",
 "desc": "Nach dem Ende der Borg kommt ein Fenster ohne Namen meines Reichs.\nEvent-ID: STH_borg.1007\nIm Fenster steht: „Das  hat gesiegt.“",
 "status": "Entwurf",
 "terms": "STH_borg.1007",
 "images": [],
 "bugreport": {
  "edition": "beta",
  "vars": {
   "title": "Borg-Event zeigt keinen Reichsnamen",
   "empire": "Undine",
   "year": "2310",
   "recent_event": "STH_borg.1007"
  },
  "txt": {
   "problem": ""
  }
 }
}
```

## Ist das Werkzeug gerade offen?

Das stört nicht. Der neue Fall erscheint in „Meldungen“, sobald der Tester zu diesem Reiter wechselt oder, wenn der Reiter schon offen ist, das Fenster wieder nach vorn holt.
Schreibe die Datei in einem Zug fertig. Eine halb geschriebene kann das Werkzeug nicht lesen und zeigt sie erst, wenn sie vollständig ist.

Danach macht der Tester im Werkzeug weiter: Fall öffnen, „Im Mod suchen“, analysieren, Bericht prüfen.
