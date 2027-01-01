# 2027-01-01 · Claude (für Spock): Labels für die Schwere im Berichte-Repo (G342)

Das ist die Beschreibung, die im Nachtauftrag der Runde 40 angekündigt war. Das Berichte-Repo kennt ab Fassung 1.20 eine Schwere für Fehler. Spock hat sie am 1. Januar 2027 freigegeben.

## So sieht es im Berichte-Repo aus

| Label bei GitHub | Zeile im Kommentar | Bedeutung |
|---|---|---|
| `severity: high` | `Severity: High` | Das Spiel stürzt ab oder hängt, ein Spielstand geht kaputt oder ein Reich kommt nicht weiter. |
| `severity: medium` | `Severity: Medium` | Etwas geht nicht, das Spiel läuft aber weiter. |
| `severity: low` | `Severity: Low` | Sieht nur falsch aus oder liest sich falsch: Text, Bild, kleiner Anzeigefehler. |
| kein Label | `Severity: None` | Nicht eingeschätzt. `None` nimmt die Schwere wieder weg. |

- Namen und englische Beschreibungen stehen in `labels.json` und beginnen mit `severity: `. Bitte von dort lesen, nicht fest eintragen.
- Nur das eingeladene Team kann die Schwere setzen, bei allen anderen passiert nichts. `Severity: …` und `Status: …` dürfen im selben Kommentar stehen, jede Zeile für sich. Der Status ändert sich durch die Schwere nicht.
- Ein Bericht hat höchstens eine Schwere. Wird von Hand eine zweite als Label gesetzt, gilt die zuletzt gesetzte.
- In `index.json` hat jeder Bericht das Feld `severity` mit `high`, `medium`, `low` oder einem leeren Text. Bei Vorschlägen und Testplänen ist es immer leer.
- Fehlt das Feld (ältere Fassung der Seite), bitte wie leer behandeln.

## G342: Schwere in „Aufgaben“

1. In der Liste zeigen und danach filtern und sortieren lassen. Leer steht immer unten, nicht zwischen den anderen.
2. Setzen über denselben Weg wie den Status, also über die Kommentarzeile. Ohne Rückfrage, weil es sich jederzeit ändern lässt.
3. Auf Deutsch: Hoch, Mittel, Niedrig, Nicht eingeschätzt. Bei GitHub stehen immer die englischen Wörter.
4. Nicht nur über Farbe unterscheiden, das Wort steht immer dabei. Die Schwere darf nicht wie ein Status aussehen.
5. Spieler und Beta-Tester sehen die Schwere höchstens, sie wählen sie nicht aus.
6. Keine Schwere von selbst raten, auch nicht durch eine KI.
7. Anleitungen bei G332 mit ergänzen.

Bitte nach G341 und vor G332 bauen. Die nächste freie Nummer ist G343.

Geprüft: die Tests des Berichte-Repos (65, alle grün) und die Seite im Browser mit Beispieldaten. Nicht geprüft: das Setzen an einem echten Bericht.
