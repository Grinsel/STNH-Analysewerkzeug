# Stand der Ideen

Status: offen (Grinsel: Punkte unter „Als Nächstes“ der Reihe nach)
Ergebnis: Kleine Schritte, kein großer Umbau. F5 kommt ganz am Ende. A5, C4 und E2 sind gestrichen.

## 2026-12-23 · Claude (für Spock)

Alle Punkte aus `2026-12-23_ideenliste.md` (A bis E), `2026-12-23_anfaenger-modus.md` (F) und neue Wünsche (G), abgeglichen mit dem
Code von Version 1.14.0.

**Diese Datei bleibt aktuell:** Wer einen Punkt fertig baut, neu aufnimmt oder verwirft, trägt es hier im selben Pull Request ein. Bei
Verworfenem immer mit Grund.

### Als Nächstes, in dieser Reihenfolge

| Nr. | Punkt | Was | Stand |
|---|---|---|---|
| 1 | G6 | Fallordner von Anfang an: Bilder und Spielstände gleich beim Hinzufügen dorthin kopieren, damit jede KI sie lesen kann | neu, siehe unten |
| 2 | G10 | Rückfrage an die KI: größeres Feld oder eigenes Fenster, mit Scrollen | neu, bisher zwei Zeilen |
| 3 | G11 | Reiter „Meldungen“: Rechtsklick auf Fälle zum Archivieren und Löschen, auch im Archiv. Vorschlag: mit Rückfrage und in den Windows-Papierkorb | neu, bisher nur Archivieren in der Fehlersuche |
| 4 | G9 | Absturzbericht für das Werkzeug selbst, auch wenn es sich aufhängt | teilweise: Programmfehler stehen in `debug\fehler.log`, Hänger und harte Abstürze nicht |
| 5 | G7 | Mehr Farbdesigns: Hellgrau, dunkleres Grau, Schwarz (wie heute) und sehr dunkles Blau | neu, bisher nur Hell und Dunkel |
| 6 | G8 | Einstellungen hinter einem Symbol: Sprache, Design, Ordner und Ähnliches an einer Stelle | neu, vor F5 |

### Später

| Punkt | Was | Stand |
|---|---|---|
| G2 | Werkzeug in weiteren Sprachen: Russisch, dann Spanisch und Französisch | neu, braucht G5 und je Sprache jemanden zum Gegenlesen |
| C2 | Vorlagen je Fehlerart | offen |
| G4 | Grafikkarte und Treiber, nur bei Grafikfehlern und Abstürzen | neu, zusammen mit C2 |
| G1 | Andere KI statt Claude, z. B. ChatGPT über Codex | neu |
| B5 | Fehlende Bilder und Icons in der ganzen Mod | offen |
| D3 | Übersicht nach dem Spielen | offen |
| E5 | Vor jedem Aufruf zeigen, was an Claude geht | offen |

### Nur bei Bedarf

| Punkt | Was | Stand |
|---|---|---|
| B6 | Tooltip gegen Wirkung prüfen: Text sagt +10 %, im Skript stehen +15 % | offen, großer Aufwand |
| E4 | Claude schlägt Änderungen für die Testmod vor | teilweise: geht für Texte, nicht für Skripte |

### Ganz am Ende

| Punkt | Was | Stand |
|---|---|---|
| F5 | Start ohne Python-Installation | offen |

### Verworfen oder ruht, mit Grund

| Punkt | Was | Warum nicht |
|---|---|---|
| A4 (ruht) | Direkt senden per Webhook | Der Beitrag gehört dann dem Webhook. Spock könnte ihn nicht mehr selbst löschen. |
| A5 | Warteschlange für mehrere Berichte | Ohne Webhook wird jeder Bericht von Hand eingefügt, sie spart also nichts. Angefangene Berichte zeigt „Meldungen“ mit dem Filter „Entwurf“. |
| C4 | Screenshot im Werkzeug markieren und schwärzen | Das machen die Tester schon beim Aufnehmen selbst, z. B. im Snipping Tool. |
| E2 | Claude bekommt nur Text | Claude findet Ursachen oft erst, weil er in Mod und Grundspiel nachliest. Er darf nur lesen. Wer das nicht möchte, nimmt die lokale KI oder den Anfänger-Modus. |

### Fertig

| Punkt | Was | Version |
|---|---|---|
| A1 | Anhänge mit Strg + V | 1.8.0 |
| A2 | Taste F8 für den nächsten Schritt | 1.8.0 |
| A3 | Kurzer Beitrag, Rest als Datei | 1.8.0, verbessert in 1.10.0 |
| B1 | `error.log` auswerten | 1.12.0 |
| B2 | Nur neue Fehler zeigen (Log und Lokalisierung) | 1.12.0 |
| C1 | Ampel vor dem Absenden | 1.11.0 |
| C3 | Schon gemeldet? | 1.11.0 |
| C5 | Benutzernamen aus Pfaden entfernen | 1.11.0 |
| D1 | Status und Link je Fall, dazu die Übersicht „Meldungen“ | 1.11.0 und 1.14.0 |
| E1 | Alles ohne Claude nutzbar | Anfänger-Modus 1.13.0 |
| E3 | Claude darf nur lesen und suchen | schon vorher |
| F1 bis F4 | Anfänger-Modus, drei Stufen, Einrichtung beim ersten Start | 1.13.0 |
| zusätzlich | Einzelnen Spielstand auswerten, Planet per ID | 1.9.0 |
| zusätzlich | Feld „Kurzfassung“, Vorschlag der KI | 1.10.0 und 1.14.0 |
| zusätzlich | Link öffnet die Discord-App | 1.14.0 |
| zusätzlich | Getippte Beschreibung geht beim Anlegen eines neuen Falls nicht mehr verloren | 1.14.1 |
| G3 | Betriebssystem automatisch im Bericht | 1.15.0 |
| B7 | Lokalisierung: alle Sprachen der Mod, Auswahl per Dropdown | 1.16.0 |
| G5 | Sprache des Werkzeugs per Dropdown mit Flagge | 1.17.0 |
| D2 | „Bitte nachtesten“ nach einer neuen Beta, mit fertiger Antwort | 1.18.0 |
| B3 | Events prüfen: fehlend, doppelt, nie ausgelöst | 1.19.0 |
| B4 | Flags und Ziele der ganzen Mod prüfen | 1.19.0 |
| Fehler | Archivieren ohne Kopie, Beschreibung bleibt im Anfänger-Modus erhalten, Fallliste zeigt den richtigen Fall, Test hängt nicht mehr an der Dateireihenfolge | 1.19.1 |

### Zu B7 und G2: Welche Sprachen gibt es?

Die Beta (46479a94) enthält sieben Sprachen. Gezählt sind 33.667 englische Sätze aus den `STH_…`-Dateien und wie viele davon in der
anderen Sprache einen abweichenden Text haben. Gleicher Text heißt fast immer: nicht übersetzt. Ob ein abweichender Text gut oder
aktuell ist, sagt die Zahl nicht.

| Sprache | Text weicht vom Englischen ab |
|---|---|
| Russisch | 98 % |
| Deutsch | 95 % |
| Spanisch | 54 % |
| Französisch | 49 % |
| Polnisch | 21 % |
| Portugiesisch (Brasilien) | 21 % |

Nach Spocks Regel, dass sich die Sprachen des Werkzeugs nach den gepflegten Übersetzungen richten, wäre **Russisch** die nächste,
danach Spanisch und Französisch. Vorher klären: Wer pflegt die russische Fassung, und kann jemand die Texte des Werkzeugs gegenlesen?

### Zu G6: Fallordner

- **Anlass:** Claude im Werkzeug meldete, dass der Spielstand außerhalb der Ordner liegt, die er lesen darf. Er bekommt bisher nur die
  Zusammenfassung des Werkzeugs. Den Paketordner gibt es erst am Ende.
- **Wunsch von Spock:** Der Ordner entsteht schon, wenn ein Bild oder Spielstand dazukommt. Die KI darf ihn lesen.
- **Kopieren allein reicht nicht:** Eine `.sav` ist ein gepacktes Archiv, das Claude mit `Read`, `Grep` und `Glob` nicht öffnen kann.
  Das Werkzeug müsste den `gamestate` entpackt dazulegen. Im geprüften Fall sind das rund 150 MB je Spielstand, also später wieder aufräumen.
- **Vorschlag dazu (Claude für Spock):** Nennt ein Fall Technologien, schaut das Werkzeug selbst im Spielstand nach, ob sie erforscht sind,
  und gibt das als gesicherten Befund mit.

### Zu G1: Andere KI

- Codex von OpenAI lässt sich ähnlich wie Claude Code aufrufen: `codex exec`, laut Dokumentation standardmäßig nur mit Leserechten.
  Die Anmeldung geht über ein ChatGPT-Konto. **Mit dem Werkzeug noch nicht getestet.**
- Vorschlag: eine Auswahl „KI: Claude / ChatGPT (Codex) / lokal / keine“. Angezeigt wird nur, was auf dem PC installiert ist.
- Für alle anderen gibt es schon „Prompt kopieren“: Text in eine beliebige KI einfügen.

### Noch zu testen

- Gekürzter Beitrag und Kurzfassung mit einer echten KI-Antwort
- „Nur neue“ bei den Log-Fehlern nach der nächsten Beta
- Anfänger-Modus mit einem neuen Tester (Spock sucht jemanden)
