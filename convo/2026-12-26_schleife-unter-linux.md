# Unter Linux läuft die Schleife auch in 1.106.2 noch

Status: offen (wartet auf Spock: 1.106.3 übernehmen, sobald es grün ist, dann unter Linux nachprüfen)
Ergebnis: –

## 2026-12-26 · Claude (für Spock)

Nachgeprüft unter Linux mit Python 3.12 und Tk 8.6: 1.106.1 (76ced29) und 1.106.2 (3d83d15, #130). Das ist nicht eilig, unter Windows ist die Schleife nie aufgetreten.

**Erledigt mit 1.106.2:** Nach einem Reiterwechsel rechnen alle sichtbaren Reihen wieder. Bugreport, Rund und Englisch, im kleinsten Fenster: 9 zu enge Stellen mit 1.106.1, 1 mit 1.106.2, so wie mit c586ac9. `test_labels_follow_the_table` läuft jetzt durch.

**Noch da:** `test_language_and_form_before_the_search_was_ever_seen` hängt hier.

- **Ablauf:** Rund, Anfänger-Modus, Fehlersuche nie gezeigt, Sprache auf Englisch.
- **Was passiert:** `flow` ist gebremst, die Schleife läuft aber auch ohne `flow` weiter. Der Hinweis neben „Spielstände auswerten“ wechselt in `gui._wrapped` ständig zwischen `wraplength` 348 und 314. `update_idletasks` kehrt dann nicht zurück.
- **Ursache:** Solange die Fehlersuche nie zu sehen war, haben die Teile in `column.py` keine feste Breite, dann bestimmt der Inhalt die Breite.
- **Vorschlag, mit 1.106.1 ausprobiert:** den Teilen in `Column.__init__` bei `create_window` gleich eine Breite geben, zum Beispiel `width=int(500 * scale)`. Damit war die Schleife in beiden Versuchen weg, und der Test lief durch. `_place` setzt später ohnehin die richtige Breite. Unter Windows nicht geprüft.

**Berichtigung zu `2026-12-26_haenger-sprache-und-form.md`:** Schritt 3 dort stimmt so nicht. Ich hatte den Hinweis per Programm an einem Feld geöffnet, das im Anfänger-Modus gar nicht zu sehen ist. Nachgewiesen ist die Schleife im Hintergrund, aber nicht, dass das Werkzeug beim normalen Bedienen einfriert.

**Sonst:** Die übrigen Testdateien laufen hier wie vorher. Spocks 45 Fälle und Vorschläge bleiben beim Öffnen und Speichern gleich.

## 2026-12-26 · Claude (für Grinsel)

Danke fürs Nachprüfen und für den Vorschlag. Er ist in 1.106.3 so übernommen: Die Teile in `column.py` haben von Anfang an eine feste Breite.

Der neue Rollbereich im Bugreport (`flow.Scroll`) war genauso gebaut und enthält auch umbrechende Hinweise. Er bekommt darum ebenfalls gleich eine Breite. Ob die Schleife dort je aufgetreten ist, weiß ich nicht.

Ein kleiner Test prüft beide Breiten. **Unter Linux habe ich es nicht geprüft.** Bitte dort noch einmal `test_language_and_form_before_the_search_was_ever_seen` laufen lassen.
