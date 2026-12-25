# Vierzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 93 bis 100 der Reihe nach übernehmen, testen, danach neue Punkte freigeben)
Ergebnis: Zu lange Fundstellen (G75) ist 1.82.0. Beide Titel (G76) ist 1.83.0. Status „bereit“ (G77) ist 1.84.0. Später angehängte Bilder (G78) ist 1.84.1. Testplan nach dem Zusammenlegen (G81) ist 1.84.2. Sprachübersicht (G80) ist 1.85.0. Große Fälle in Schritten (G79) ist 1.86.0. Nach mehreren Spalten sortieren (G82) ist 1.87.0.

## 2026-12-25 · Spock (eingetragen von Claude für Spock)

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf dem letzten der dreizehnten Runde auf. Nach jedem Punkt alle Tests
laufen lassen. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G75 Zu lange Fundstellen:** Ein Entwurf zu `sth_start.1001` hatte rund 90.000 Zeichen Fundstellen, dazu die Angaben zum Spielstand. Bei 32.768 Token Kontext meldete Ollama nur „58 Token ein“, die KI hat vom Fall also
   fast nichts gesehen und antwortete „Belege fehlen“. Für Claude wird bei 15.000 Zeichen gekürzt (`analyse_bug` in `gui.py`), für die lokale KI gar nicht. Bitte vor der Anfrage auf den eingestellten Kontext kürzen, mit
   Platz für Antwort und Nachsehen. Beschreibung, Auftrag, gesicherte Befunde, Vorprüfung und die Texte des genannten Events bleiben immer drin. Zuerst fallen die vielen gleichen Auslöser weg, das Event wird an rund 60
   Stellen aufgerufen: Anzahl und einige Beispiele reichen. Gekürztes steht in der Statuszeile. Meldet Ollama deutlich weniger Token, als geschickt wurden, soll das Werkzeug das sagen statt „Belege fehlen“.
2. **G76 Beide Titel behalten:** Der Titel im Bugreport ist zugleich der Titel in der Liste. Nach „🌐 Felder ins Englische“ verliert Spock deshalb den Überblick. Bitte den deutschen und den englischen Titel getrennt
   speichern. In „Meldungen“ und in der Fallauswahl steht immer der deutsche, auch nach dem Melden, der englische Forum-Titel in einer eigenen Spalte oder beim Draufzeigen. Suche und „Schon gemeldet?“ finden beide. Im
   Bericht, bei F8 und im Forum gilt der englische. Bei älteren Fällen, die schon übersetzt sind, steht der deutsche noch in `bugreport.german`.
3. **G77 Status „bereit“:** Neuer Status zwischen „Entwurf“ und „gemeldet“ für Berichte, die fertig sind und nur noch eingefügt werden müssen. Er steht im Filter, beim Sortieren nach Status an dieser Stelle und unter „Markierte
   auf:“. Mit dem Link zum Beitrag wird daraus von selbst „gemeldet“. Bitte alle Stellen prüfen, die heute auf „Entwurf“ abfragen, z. B. Vorsortieren und mehrere Entwürfe analysieren. Bestehende Fälle bleiben, wie sie sind.
4. **G78 Später angehängte Bilder:** Antwort auf deine Frage zu G74: Ja. Bilder, die nach dem ersten Öffnen von „Bugreport“ in der Fehlersuche dazukommen, sollen auch von selbst in den Bericht, solange der Tester die Liste dort
   nicht selbst geändert hat. Entferntes kommt weiter nicht zurück, gemeldete Fälle bleiben, wie sie sind.
5. **G81 Testplan nach dem Zusammenlegen:** Antwort auf deine Frage zu G72: Ja, die Verweise im Testplan sollen auf den Hauptfall zeigen.
6. **G80 Sprachübersicht ohne KI:** siehe unten.
7. **G79 Große Fälle in mehreren Schritten:** siehe unten.
8. **G82 Nach mehreren Spalten sortieren:** In „Meldungen“ möchte Spock z. B. nach „Analyse“ und darin nach „Status“ sortieren. Umschalt + Klick auf eine weitere Überschrift soll die zweite Ordnung dazunehmen, ein normaler
   Klick sortiert wie bisher nur nach dieser Spalte. Die Überschriften zeigen Reihenfolge und Richtung, z. B. „▲1“ und „▼2“. Bitte in allen Tabellen, die sich sortieren lassen, und mit Hinweis beim Draufzeigen.

### Zu G80: Sprachübersicht ohne KI

**Anlass:** Die Vorprüfung zeigt vier Schlüssel in allen Sprachen. Bei `sth_start.1001` sind es aber 106 Texte, und auf Französisch, Polnisch, Spanisch und Portugiesisch sind alle noch englisch. Das fiel erst beim Nachzählen auf.

- Zu den Events und Schlüsseln des Falls alle Texte in allen sieben Sprachen zählen: vorhanden, noch englisch, fehlt. Das Ergebnis steht als kleine Tabelle in den Fundstellen und geht als gesicherter Befund an die KI.
- Dazu sagen, wie viele der Texte im Skript wirklich benutzt werden (dort 72 von 106). Einzelne Wörter und Eigennamen, die überall gleich heißen dürfen, zählen wie bisher nicht mit.
- Auf Knopfdruck eine Datei mit den Lücken, je Sprache ein Block im Format der Lokalisierung, als Anhang für den Bugreport.
- Auf einen zweiten Knopfdruck übersetzt die lokale KI die Lücken in kleinen Portionen. Vorher zeigen, wie viele Texte es sind. Farben, Symbole, `$…$`, `[…]` und Zeilenumbrüche müssen danach mit dem Original übereinstimmen, sonst
  bleibt der Eintrag leer. In der Datei steht, dass die Übersetzungen mit KI erstellt und nicht geprüft sind.

### Zu G79: Große Fälle in mehreren Schritten

**Wunsch von Spock:** Die lokale KI soll auch größere Fälle schaffen. G75 verhindert nur, dass sie gar nichts sieht.

- Enthält ein Auftrag mehrere Fragen oder Punkte, wird jeder einzeln bearbeitet, mit nur den passenden Fundstellen. Am Ende fasst eine letzte Anfrage die Ergebnisse zu einer Analyse zusammen.
- Vorher zeigt das Werkzeug die Schritte an, man kann sie ändern, weglassen oder doch alles in einer Anfrage schicken. Kleine Fälle laufen wie bisher.
- Jedes Zwischenergebnis wird sofort gespeichert. Nach Abbrechen, Absturz oder Neustart geht es beim nächsten Schritt weiter.
- Ist ein Schritt unklar, steht das in der Zusammenfassung, die übrigen Ergebnisse bleiben gültig. An Claude geht dabei nichts ohne Rückfrage.
- Prüffälle: `STH_policy.999` (sechs Punkte, u. a. zu breiter Knopf, Fragezeichen, fehlende Texte) und `sth_start.1001`.

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste.

## 2026-12-25 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.81.1) auf.

**1. G75 Zu lange Fundstellen, Version 1.82.0** (an der Beta 7e555e79 gemessen, ohne Spielstand):

- `sth_start.1001`: Die Anfrage schrumpft bei 32.768 Token Kontext von geschätzt 33.000 auf 12.000 Token, `STH_policy.999` von 21.000 auf 13.000. Frei bleiben 3.500 Token für die Antwort, 9.000 zum Nachdenken und
  6.000 zum Nachsehen.
- Reihenfolge: Auslöser, hintere Fundstellen, nur ähnlich klingende Texte, Texte, die das Event selbst nicht nennt (dann nur noch ihr Schlüssel), Abhängigkeiten, zuletzt lange Texte. Regeln, Beschreibung, Auftrag, gesicherte
  Befunde und Vorprüfung bleiben ganz.
- Bei mehr als vier Auslösern stehen in den Fundstellen Anzahl, Dateien und zwei Beispiele, auch für Claude.
- Es gilt für jede Anfrage an die lokale KI, auch für Gegenprüfung und Überarbeitung. Die Statuszeile zeigt es zu Beginn und am Ende, das Debug-Protokoll auch.
- Meldet Ollama so wenige Token, dass der Text nicht angekommen sein kann, bricht die Analyse mit genau dieser Meldung ab. Das abschneidende Verhalten habe ich mit `mistral` nachgestellt.
- Nebenbei: Selten schlug irgendein Test mit „Der Prozess kann nicht auf die Datei zugreifen“ fehl. Das lag am Aufräumen des Testordners, nicht am Werkzeug, und ist in `tests/appcase.py` behoben.
- **Grenze:** Unter etwa 25.000 Token Kontext reicht auch das Kürzen nicht, allein die Regeln brauchen rund 5.000 und das Nachdenken 9.000.
**2. G76 Beide Titel behalten, Version 1.83.0:**

- Im Bugreport gibt es ein zweites Feld „Titel im Forum (englisch)“. „🌐 Felder ins Englische“ und „Σ Aus dem ganzen Fall …“ füllen dieses Feld, dein Titel darüber bleibt. Ist es leer, gilt überall dein Titel.
- „Meldungen“, Fallauswahl und alle anderen Listen zeigen deinen Titel, auch nach dem Melden. Der englische steht in „Meldungen“ ganz rechts in der Spalte „Titel im Forum“. Suche und „Schon gemeldet?“ kennen beide.
- Vorschau, F8, Paket und Forum nehmen den englischen.
- Bei älteren, schon übersetzten Fällen kommt der deutsche Titel aus `bugreport.german` zurück. Die Datei ändert sich erst, wenn der Fall das nächste Mal gespeichert wird.
**3. G77 Status „bereit“, Version 1.84.0:**

- Steht im Filter, beim Sortieren und unter „Markierte auf:“ zwischen „Entwurf“ und „gemeldet“, auch im Bugreport und bei Vorschlägen. Mit dem Link wird daraus „gemeldet“.
- Alle Stellen mit „Entwurf“ sind geprüft: Vorsortieren, mehrere analysieren, Zusammenlegen und „Alle automatisch gefundenen Entwürfe löschen“ lassen fertige Berichte in Ruhe und sagen, warum. „Schon gemeldet?“, die Warnung beim
  Löschen und der Link statt des Spielstands zählen sie als noch nicht gemeldet. Einen einzelnen kannst du weiter von Hand analysieren.
**4. G78 Später angehängte Bilder, Version 1.84.1:**

- Beim Öffnen von „Bugreport“ kommt alles dazu, was in der Fehlersuche neu ist. Entfernst du dort ein Bild, wählst selbst eine Datei oder klickst auf „Leeren“, bleibt die Liste ab dann, wie sie ist.
- „Aus Fehlersuche“ zählt nicht als eigene Änderung. Gemeldete Fälle bleiben, „bereit“ nimmt neue Bilder noch an.
- Bei Fällen aus 1.76.1 bis 1.84.0 ist nicht gespeichert, ob du die Liste geändert hast. Fehlt dort ein Bild, holt das Werkzeug es nicht von selbst, es könnte entfernt worden sein.
**5. G81 Testplan nach dem Zusammenlegen, Version 1.84.2:**

- Punkte, deren Entwurf in einem anderen aufgegangen ist, zeigen danach auf den Hauptfall, auch bei geschlossenem Testplan. Stand und Notizen bleiben. Unten steht, wie viele es waren.
- Spätere Notizen am Punkt schreiben die Beschreibung des Hauptfalls nicht um. Früher Zusammengelegtes und gesicherte alte Durchgänge ändern sich nicht.
**6. G80 Sprachübersicht ohne KI, Version 1.85.0** (an der Beta 7e555e79 geprüft):

- `sth_start.1001`: 106 Texte, 72 nennt das Skript. Französisch, Polnisch, Spanisch und Portugiesisch je 106 noch englisch, Deutsch 11, Russisch vollständig. `STH_policy.999`: 25 Texte, dieselben vier Sprachen ganz englisch, Deutsch 4.
- Die Tabelle steht in der Vorprüfung, das Ergebnis als Satz bei den gesicherten Befunden. Beides nur bei Textfehlern und ab fünf Texten, bis vier stehen sie ohnehin einzeln da. Das kostet bei der ersten Suche rund 2,5 Sekunden.
- „🌐 Sprachlücken …“ über den Fundstellen: Sprachen an- und abwählen, auf Wunsch nur Texte, die das Skript nennt. „📄 Datei mit den Lücken“ hängt die Datei an den Bugreport, der andere Knopf zeigt die Anzahl und übersetzt.
- Übersetzt wird höchstens zu acht in einer Anfrage, was nicht stimmt, wird einmal einzeln nachgefragt und bleibt sonst leer. Nach jeder Portion ist die Datei gespeichert, auch beim Abbrechen.
- Mit `mistral` ausprobiert: 29 von 30 Texten kamen mit allen Farben und Umbrüchen zurück, in 25 Sekunden. Die Sprache selbst hat niemand geprüft.
- Leere Einträge zeigen im Spiel nichts an. Darum steht oben in der Datei, dass man sie nicht ausliefern soll, und über jedem Eintrag der englische Text.
**7. G79 Große Fälle in mehreren Schritten, Version 1.86.0:**

- „Lokal analysieren“ zeigt vorher die Schritte, wenn der Auftrag eine Aufzählung, mehrere Fragen oder mindestens drei Zeilen hat, sonst, wenn die Beschreibung eine Aufzählung enthält. Ändern, abwählen, ergänzen, „Alles in einer
  Anfrage“. Kleine Fälle, Claude und „Prompt kopieren“ laufen wie bisher.
- Je Schritt gehen Befunde, Vorprüfung, das Event, nur die zum Punkt passenden Texte und eine eigene Suche nach diesem Punkt mit. Jede Antwort wird wie sonst ohne KI auf Belege geprüft.
- Gespeichert wird nach jedem Schritt im Fall. Nach Abbrechen, Absturz oder Neustart steht beim nächsten Klick „▶ Weiter bei Schritt 3 von 6“. Geänderte Punkte werden neu bearbeitet.
- Die letzte Anfrage schreibt Ursache, Lösung und den englischen Text. Textänderungen, Dateien und die Liste „Unklar geblieben“ trägt das Werkzeug selbst zusammen, damit nichts verloren geht. Ist die Zusammenfassung unbrauchbar, stehen
  die Ergebnisse nummeriert untereinander.
- Die Gegenprüfung prüft einmal die Zusammenfassung. An Claude geht nur etwas, wenn du ihn als Prüfer gewählt hast und zustimmst.
- Bei mehreren Entwürfen nacheinander gibt es keine Schritte, weil dort niemand auf das Fenster antwortet.
- Eine Analyse der lokalen KI hat jetzt eine großzügige Höchstlänge (7.000 Token, beim Nachdenken 16.000). `mistral` schrieb sich im Test einmal fest und hätte alles Weitere aufgehalten.
- **Geprüft:** `STH_policy.999` mit drei Punkten lief mit `mistral` durch, 47 Sekunden, alle drei „unklar“: Das kleine Modell kann nicht nachsehen. Ob `qwen3.8:27b` so bessere Antworten gibt, kann ich hier nicht messen.
**8. G82 Nach mehreren Spalten sortieren, Version 1.87.0:**

- Umschalt + Klick nimmt eine Spalte dazu, beim zweiten Mal dreht sie sich um, beim dritten fällt sie weg. Höchstens drei, eine vierte ersetzt die letzte. Ein normaler Klick sortiert wie bisher nur nach dieser Spalte.
- Die Überschriften zeigen „▲1“ und „▼2“, bei nur einer Spalte weiter „▲“. Nach kurzem Warten über einer Überschrift erscheint der Hinweis dazu.
- Gilt in allen Tabellen, die sich sortieren lassen, auch in „Meldungen“, „Lokalisierung“ und beim Aufräumen der Debug-Ordner. Leeres steht weiter am Ende.

**Alle acht Aufträge sind fertig**, übersprungen wurde nichts. Jetzt halte ich an.

**Bitte testen:**

1. **Lange Fälle (93):** Den Entwurf zu `sth_start.1001` lokal analysieren. Unten links steht, was gekürzt wurde, und „Token ein“ liegt im Tausenderbereich.
2. **Zwei Titel (94):** „🌐 Felder ins Englische“ klicken: Dein Titel bleibt, der englische steht darunter und in „Meldungen“ ganz rechts. Einen schon übersetzten älteren Fall ansehen: Der deutsche Titel ist wieder da.
3. **bereit (95):** Einen fertigen Bericht auf „bereit“ stellen, danach den Link eintragen: Er wird „gemeldet“.
4. **Spätere Bilder (96):** Nach dem Öffnen von „Bugreport“ noch ein Bild in der Fehlersuche anhängen und zurückwechseln.
5. **Testplan (97):** Zwei Entwürfe aus dem Testplan zusammenlegen, dann am Punkt „↗ Entwurf öffnen“.
6. **Sprachübersicht (98):** `sth_start.1001` mit einem Textfehler suchen: 106 Texte, 72 davon im Skript. Dann „🌐 Sprachlücken …“, eine Sprache mit wenigen Lücken (Deutsch) übersetzen lassen und die Datei lesen.
7. **Schritte (99):** `STH_policy.999` mit den sechs Punkten als Aufzählung im Auftrag. Nach Schritt 2 abbrechen, das Werkzeug neu starten, weitermachen.
8. **Der eigentliche Test (93, 99):** Sind die Antworten von `qwen3.8:27b` zu beiden Fällen jetzt brauchbar?
9. **Sortieren (100):** In „Meldungen“ auf „Analyse“ klicken, dann mit Umschalt auf „Status“.

**Fragen:**

- Bei mehreren Entwürfen nacheinander gibt es keine Schritte. Soll das Werkzeug dort die gefundenen Punkte ohne Rückfrage einzeln bearbeiten? Das dauert je Entwurf mehrfach so lange, wäre aber etwas für die Nacht.
- Die Sprachübersicht erscheint nur bei Textfehlern. Soll sie auch bei anderen Fehlern dastehen?
