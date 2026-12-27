# Dreiundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 148 bis 164 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: Tags (G122) sind 1.119.1. Nebenbefund (G131) ist 1.119.2. Antwort (G125) ist 1.119.3. Spalten (G127) sind 1.120.0. Filter (G123) ist 1.121.0. Excel (G132) ist 1.122.0. Excel Teil 2 (G133) ist 1.123.0. Verlauf finden (G128) ist 1.124.0. Bugreport (G130) ist 1.125.0. Namen (G129) sind 1.125.1. Sicherheit (G126) ist 1.126.0. Abgleich (G124, Teil 1) ist 1.127.0. M.I.D.A.S. (G134) ist 1.128.0. Regeln messen (G135) ist 1.129.0. Stellaris-Fassungen (G136, Teil 1) sind 1.130.0. Melden (G110) ist 1.131.0. Zurückschreiben (G124, Teil 2) ist 1.132.0.

## 2026-12-27 · Spock (eingetragen von Claude für Spock)

**Danke, die zweiundzwanzigste Runde ist übernommen, bis 1.119.0.** Spock findet die Icons gut, die Einstellungen „sehr hübsch“, und die Titelleisten passen. Den Nebenbefund als neuen Fall hat er einmal angelegt, das hat geklappt.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` auf. Bitte erst als fertig markieren, wenn die Tests auf GitHub grün sind. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse auch nicht. Weiter nur Python-Standardbibliothek. Neue Texte der Oberfläche auch in `sprachen.json`.
Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G122 Tags gehen beim Schließen verloren.** Fehler, klein.
2. **G131 Nebenbefund: besserer Titel, und kein „To be Categorized“ von selbst.** Klein.
3. **G125 Getippte Antwort geht verloren.** Fehler, klein.
4. **G127 Tabellen: Spalten bedienen.** Klein, vor G123.
5. **G123 Listen filtern wie in normalen Programmen.** Vermisst Spock am meisten.
6. **G132 Tabellen wie in Excel.** Klein, baut auf G127 und G123 auf.
7. **G133 Tabellen wie in Excel, Teil 2:** Spalten verschieben, überall als CSV speichern, Filter unter einem Namen merken.
8. **G128 Verlauf mit dem Entwickler und Nebenbefund leicht finden.**
9. **G130 Bugreport links aufräumen.**
10. **G129 „Über A.R.G.U.S.“: Punkte in allen Namen, Icon für S.P.O.C.K.** Klein.
11. **G126 Sicherheit prüfen.** Vor G110, denn dort meldet sich das Werkzeug zum ersten Mal an.
12. **G124 Mit dem Berichte-Repo abgleichen, Teil 1: nur lesen.**
13. **G134 M.I.D.A.S. genauer machen.** Größer.
14. **G135 Regeln für die lokale KI an gelösten Fällen messen.** Größer, Spock sehr wichtig.
15. **G136 Stellaris-Fassungen vergleichen, Teil 1.** Größer.
16. **G110 Aus dem Werkzeug ins Berichte-Repo melden,** danach G124 Teil 2. Zuletzt, weil es ins öffentliche Repo schreibt.

Die Wünsche sind von Spock, die Einzelheiten hat Claude für Spock ausgearbeitet. G125 hat Claude beim Prüfen gefunden. G134 bis G136 hat Claude aus vorgemerkten Ideen ausgewählt, weil Spock für die Nacht auch Größeres dabeihaben wollte. Zeilennummern gelten für 1.119.0, wo nichts anderes steht.

**Noch nicht bauen, wartet auf Spock:** G27 (Logging) braucht ein echtes `game.log`.

Die Runde ist mit Absicht lang, Spock möchte sie über Nacht laufen lassen und schaut erst danach wieder nach. Offene Fragen halten also nichts auf. Reicht die Zeit nicht für alles, nach einem fertigen Punkt anhalten und das bitte oben in die Statuszeile schreiben. Jeder Pull Request muss für sich allein brauchbar sein.

---

### Zu G122: Tags gehen beim Schließen verloren

**Von Spock gesehen:** Er hat an einem gemeldeten Fall im Bugreport die Tags geöffnet und mit „Fertig“ bestätigt. In „Meldungen“ bleibt die Spalte „Tags“ leer.

**Ursache, im Code und im gespeicherten Fall nachgesehen:** Das Fenster zeigt den Vorschlag schon mit Haken an (`tags.Picker`, `chosen_tags`). „Fertig“ schließt es aber nur. Gespeichert wird erst, wenn man einen Haken ändert oder „Vorschlag nehmen“ drückt. Im Fall steht deshalb weiter gar keine Wahl.

**Lösung:**

- „Fertig“ übernimmt, was angekreuzt ist, auch ohne Änderung. Esc und das X schließen wie bisher, ohne den Vorschlag zu übernehmen.
- Bei mehreren markierten Fällen ändert „Fertig“ allein nichts, sonst bekämen alle dieselben Tags.
- **Alte Fälle:** Bei Spock haben 34 von 40 Fällen im Ordner `faelle` keine Tags gewählt, die meisten sind schon gemeldet. In „Meldungen“ sollen sich mehrere Fälle markieren lassen, dann „Vorschlag nehmen“: Jeder bekommt seinen eigenen Vorschlag, vorhandene Tags bleiben. Nur auf Klick.

### Zu G131: Nebenbefund: besserer Titel, und kein „To be Categorized“ von selbst

**Von Spock gesehen:** Das Anlegen aus einem Nebenbefund hat geklappt. Der Titel endet aber mit „…“, und der Fall schlägt den Tag „To be Categorized“ vor. Den muss er jedes Mal wieder abwählen.

- **Titel:** `devtalk.side_draft` schneidet nach 80 Zeichen ab. Echtes Beispiel: „STH_mia_event.3 wird über on_fail gestartet …“, abgeschnitten wurde nur der Pfad in Klammern. Bitte Klammern mit Dateipfaden weglassen, nur den ersten Satz nehmen, Grenze 100 Zeichen. Danach steht die Eingabe im Titel, damit man ihn gleich ändern kann.
- **Event:** Steht eine Event-ID im Text, gleich als „Letztes Event“ eintragen. Dann schlägt das Werkzeug auch den Tag „Event“ vor.
- **Tag:** `tags.suggest` (`tags.py:75`) setzt „To be Categorized“, wenn es kein Thema erkennt. Das soll wegfallen, bei allen Fällen. Von Hand wählen kann man ihn weiter, und schon gewählte Tags bleiben.
- Damit ist auch die Frage aus einer früheren Runde beantwortet, ob der Tag vorgeschlagen werden soll: nein.

### Zu G125: Getippte Antwort geht verloren

Gefunden bei der Prüfung von 1.119.0: Wer im Verlauf mit dem Entwickler an der englischen Antwort tippt, während Claude noch prüft, verliert das Getippte, sobald die Antwort da ist (`devtalk.Window.reload`).

- Getipptes bleibt stehen. Die neue Antwort von Claude wird daneben angeboten, zum Beispiel mit „Antwort von Claude übernehmen“.
- Gilt auch für „Erklärung für dich“.

### Zu G127: Tabellen: Spalten bedienen

**Von Spock gesehen (1.119.0), Zeilennummern für 1.119.0:**

- **Man sieht nicht, wo man ziehen kann.** Zwischen den Überschriften fehlen Trennlinien. Bitte in der Kopfzeile dünne Linien zeigen, und über der Linie den Mauszeiger mit Doppelpfeil.
- **Überschrift und Inhalt stehen nicht untereinander.** Die Überschrift ist mittig, der Inhalt links (`gui.py:959` setzt `anchor="w"` nur für den Inhalt). In breiten Spalten liegen sie weit auseinander. Vorschlag: Überschrift und Inhalt immer gleich ausrichten. Kurze Angaben wie Status, Art, Datum und Link mittig, wie Spock es erwartet, Titel und längere Texte links, denn mittig wären sie schwer zu lesen.
- **Doppelklick auf die Trennlinie** soll die Spalte so breit machen, wie ihr Inhalt braucht, wie in Excel. `widetable.Wide` misst das schon (`needs`), es fehlt nur der Doppelklick. Doppelklick auf einen Fall öffnet ihn weiter.
- Rechtsklick auf die Überschrift: „Breite anpassen“, „Alle Breiten anpassen“, „Breiten zurücksetzen“, dazu der Filter aus G123.
- Von Hand gezogene Breiten merken, auch nach einem Neustart, je Tabelle.
- Gilt für alle Tabellen, einmal gebaut in `widetable.py`.

### Zu G123: Listen filtern wie in normalen Programmen

Spock hat den Filter in 1.119.0 schon gesucht, mit Rechtsklick auf „Status“. Der Rechtsklick soll also auf jeden Fall gehen.

**Wunsch von Spock:** In „Meldungen“ sortiert ein Klick auf „Status“ nur. Er möchte zum Beispiel nur „gemeldet“ sehen, oder „angenommen“ und „behoben“ zusammen, oder nur den Tag „Event“. Das soll überall gehen, wo es in einer Liste sinnvoll ist.

**Heute:** Oben in „Meldungen“ gibt es Auswahllisten für Status und Tag, aber nur je ein Wert.

**Vorschlag:**

- **An jeder passenden Überschrift ein kleines ▾.** Der Klick darauf öffnet den Filter, ein Klick auf den Namen sortiert weiter wie bisher. Rechtsklick auf die Überschrift öffnet ihn auch.
- **Im Filter:** jeder Wert mit Haken und Anzahl, zum Beispiel „gemeldet (36)“, dazu „Alle“, „Keine“ und „(leer)“. Bei vielen Werten ein Suchfeld.
- **Mehrere Haken in einer Spalte** heißt „eins davon“, **mehrere Spalten** heißt „alles zugleich“. Bei Tags zählt jeder Tag einzeln.
- **Man sieht immer, dass gefiltert ist:** Zeichen an der Überschrift und über der Liste zum Beispiel „Status: angenommen, behoben ✕“, dazu „Alle Filter löschen“. Ist die Liste dadurch leer, steht das auch da.
- **Meldungen:** Status, Art, Einschätzung, Analyse, Tags, Ablage, Nachtesten. Die Auswahllisten oben und die Spaltenfilter dürfen sich nicht widersprechen: Am einfachsten zeigen beide dasselbe, oder die alten fallen weg. „automatisch gefunden“ und „offene Rückfrage“ müssen erreichbar bleiben.
- **Andere Listen:** MIDAS, Lokalisierung, Texte, Mod-Versionen, Treffer der Fehlersuche, Ähnliche Fehler, Benchmarks. Nicht bei kurzen Listen und nicht bei den Abhängigkeiten.
- **Einmal bauen** in `tables.py`, nicht je Seite. Seiten mit eigener Sortierung (`table.own`: „Meldungen“, Lokalisierung) brauchen einen eigenen Anschluss.
- Filter bleiben beim Neuladen der Liste. Nach einem Neustart ist nichts gefiltert, sonst fehlen scheinbar Fälle.
- „Strg + A“, „Status setzen“ und Sammelfall wirken nur auf sichtbare Zeilen.
- Passt in allen Farben, Formen, Sprachen und bei 225 % Vergrößerung, auch mit Tastatur bedienbar.

### Zu G132: Tabellen wie in Excel

Spock hat nach üblichen Funktionen gefragt, die Auswahl ist von Claude:

- **Strg + C** kopiert die markierten Zeilen mit Überschriften, mit Tabulator getrennt. In Excel landet dann alles in eigenen Spalten. Zellen, die mit `=`, `+`, `-` oder `@` beginnen, so kopieren, dass Excel sie nicht als Formel ausführt. Rechtsklick bietet auch „Nur diese Zelle kopieren“.
- **Spalten ein- und ausblenden** im Rechtsklick auf die Überschrift, mit „Standard wiederherstellen“. Die Wahl bleibt gespeichert, je Tabelle. Die Hauptspalte lässt sich nicht ausblenden.
- **Jede zweite Zeile leicht getönt**, in allen Farben gut lesbar. Farbige Schrift und Markierung bleiben erkennbar, auch nach dem Sortieren und Filtern.
- **Anzahl unter der Tabelle:** „3 markiert, 12 von 43 sichtbar“, wo so etwas noch fehlt.

### Zu G133: Tabellen wie in Excel, Teil 2

- **Spalten verschieben:** Überschrift mit der Maus an eine andere Stelle ziehen, eine Linie zeigt, wohin. Ein kurzer Klick sortiert weiter, Ziehen an der Trennlinie ändert weiter die Breite. Ohne Maus geht es im Rechtsklick mit „Nach links“ und „Nach rechts“. Die Reihenfolge bleibt gespeichert, „Standard wiederherstellen“ setzt sie zurück.
- **Als CSV speichern** bei jeder größeren Tabelle: die sichtbaren Zeilen und Spalten in der angezeigten Reihenfolge, mit Semikolon und so, dass Excel Umlaute richtig zeigt. Zellen mit `=`, `+`, `-` oder `@` am Anfang wie bei Strg + C entschärfen. Vorhandene Ausgaben (`auditpage.py:203`, `deps.write_csv`) behalten ihren Inhalt.
- **Filter merken:** „Filter speichern unter …“, zum Beispiel „Offene Undine-Fälle“. Je Tabelle eine kleine Liste zum Auswählen, Umbenennen und Löschen. Auch nach einem Neustart da, aber nie von selbst eingeschaltet. Gibt es einen Wert nicht mehr, sagt das Werkzeug es, statt eine leere Liste zu zeigen.

### Zu G128: Verlauf und Nebenbefund leicht finden

**Von Spock gesehen:** Er sollte im Verlauf einen Nebenbefund zu einem Fall machen und hat weder „Verlauf“ noch „Nebenbefund“ gefunden. Er öffnete den Fall, suchte in Fehlersuche, Bugreport und Abhängigkeiten und fand den Text am Ende mit Strg + F unter „KI-Analyse“. Dort gibt es keinen Knopf dafür.

**Ursache:** Es gibt nur zwei Zugänge: den Knopf „💬 Vom Entwickler …“ ganz unten rechts in der Fehlersuche und einen Eintrag im Rechtsklick in „Meldungen“ (`casespage.py:506`). Unten im Hauptfenster gibt es außerdem schon einen anderen Knopf „Verlauf“, das führt in die Irre.

**Lösung:**

- **Ein Name überall:** „💬 Entwickler …“. Hat der Fall schon Nachrichten, mit Anzahl: „💬 Entwickler (3)“.
- **An drei Stellen:** oben in der Fehlersuche neben „Gespeicherte Fälle“, im Bugreport neben „Status des Falls“ und in „Meldungen“ in der Leiste für markierte Fälle. Der Rechtsklick dort bleibt.
- **In „Meldungen“** öffnet ein Klick auf das Zeichen 💬 vor dem Titel gleich den Verlauf. Es steht bei allen Fällen mit Nachrichten, offene Fragen sind hervorgehoben.
- **„＋ Neuer Fall aus Markierung“ auch unter „KI-Analyse“** und im Rechtsklick auf markierten Text. Genau dort hatte Spock den Nebenbefund schon markiert.
- Im Verlauf den Knopf „Nebenbefund als neuer Fall“ direkt an „Erklärung für dich“ setzen, nicht in die unterste Reihe. Steht in der Erklärung ein Abschnitt „Nebenbefund“, ist er schon vorgewählt.
- Dafür in `devtalk.RULES` festlegen: Einen Nebenbefund immer als eigenen Abschnitt mit genau dieser Überschrift nennen, offene Prüfungen getrennt darunter als „Nicht geprüft“. Spock war unsicher, ob „Nicht geprüft“ auch ein Nebenbefund ist.
- „KI-Analyse“ zeigt Sternchen und Akzente noch als Zeichen. Der Verlauf stellt sie schon richtig dar (`devtalk.py:90`), bitte auch hier.

### Zu G130: Bugreport links aufräumen

**Von Spock gesehen:** Rechts neben „Art des Fehlers“ und „Alle Felder“ ist viel frei, und die Eingabefelder springen hin und her, zum Beispiel bei Mod-Version, Spielversion und „Spielstand begonnen mit“. Es soll sauberer aussehen.

**Ursache:** Jede Zeile ist ein eigener Rahmen, in dem Beschriftung und Feld hintereinander stehen (`pages.py`, ab „Kopfdaten“). Darum beginnt jedes Feld woanders.

**Vorschlag im Bild** `convo/bilder/2026-12-27_bugreport-vorschlag.png`. Gemeint ist die Aufteilung, nicht jede Farbe.

- **Vier Blöcke:** Fall, Wo und wann, Partie, Rechner.
- **Drei feste Spalten**, in allen Blöcken gleich breit. Lange Felder gehen über zwei oder drei Spalten. Die Beschriftung steht klein über dem Feld.
- **Art des Fehlers und Tags** in einer Zeile.
- **Rechner:** Grafikkarte und Arbeitsspeicher bleiben. Der Block darf zugeklappt sein, solange nichts davon in den Bericht geht.
- Felder je Fehlerart ein- und ausblenden (`_show_cells`, „Alle Felder“) geht weiter. Fehlen Felder, rücken die anderen auf, ein leerer Block verschwindet.
- In einem schmalen Fenster zwei Spalten oder eine. Auch auf Finnisch, in allen Formen und bei 225 %. Die Reihenfolge mit der Tabulatortaste passt zur Anzeige.
- Es fällt kein Feld weg, und gespeicherte Fälle öffnen sich wie bisher.

### Zu G129: „Über ARGUS“

- Alle drei Namen mit Punkten: **A.R.G.U.S.**, **M.I.D.A.S.**, **S.P.O.C.K.** (`brand.py:25`). Auch der Bereich in den Einstellungen und der Fenstertitel heißen „Über A.R.G.U.S.“ (`settings.PAGES`). Auf Knöpfen und im Fließtext bleibt es bei ARGUS und MIDAS, solange Spock nichts anderes sagt.
- S.P.O.C.K. bekommt ein eigenes Icon mit Star-Trek-Bezug, nicht Spocks Gesicht. **Spock hat den Vulkanischen Gruß gewählt** (weiße Hand mit goldenem Stern). Die Bilder liegen in `convo/bilder/2026-12-27_spock`: `.png` in 18 Größen. Eine `.ico` braucht es nicht, S.P.O.C.K. hat kein eigenes Fenster.

### Zu G126: Sicherheit prüfen, immer wieder

**Wunsch von Spock (27.12.2026):** Im Hintergrund darf nichts Schädliches passieren können. Niemand darf über das Werkzeug den Rechner steuern oder etwas löschen. Das soll regelmäßig geprüft werden, nicht nur einmal.

**Vorschlag von Claude, in zwei Teilen:**

**A. Gründliche Prüfung.** Grinsels Claude prüft und behebt, Claude bei Spock prüft unabhängig gegen. Danach in jeder Runde ein kurzer Blick auf neue Stellen dieser Art und etwa alle fünf Runden wieder gründlich. Befunde, die sich ausnutzen lassen, erst beheben und dann beschreiben, denn `convo` ist öffentlich.

- Programme starten: Kann ein Dateiname, ein Bericht oder ein Fall einen Befehl verändern?
- Fremde Inhalte: Berichte, Anhänge, Mod-Dateien, Logs, Spielstände, Texte aus Discord, Testpläne, Zip-Dateien. Können sie Dateien an falsche Stellen schreiben oder der KI Anweisungen geben?
- KI: Welche Rechte hat Claude beim Nachsehen, was darf die lokale KI? Beide sollen nur lesen.
- Löschen und Überschreiben: nur eigene Ordner, nie über Verknüpfungen hinaus.
- Internet: nur feste Adressen, nichts ohne Klick oder Einstellung.
- Anmeldung (G110): Der Zugang liegt nur im Anmeldespeicher von Windows, steht in keinem Log und lässt sich löschen.
- Öffentliches: keine Namen, Pfade oder Zugänge im Repo.

**B. Ein Wächter in den Tests,** für Grinsels Claude, klein. Eine Liste nennt alle Stellen, die Programme starten, ins Internet gehen oder etwas löschen. Kommt eine neue dazu, wird der Test rot, bis sie dort mit Begründung eingetragen ist. So fällt jede neue Stelle beim Prüfen auf.

### Zu G124: Mit dem Berichte-Repo abgleichen

**Wunsch von Spock (27.12.2026):** Das Werkzeug soll sehen, ob es im Berichte-Repo neue Meldungen gibt, zu welcher Version und von wem. Der Status soll auf beiden Seiten gleich sein. Beim Öffnen des Programms oder über einen Knopf.

**Warum bei Spock 45 Fälle liegen und im Repo nur 30** (nachgezählt über die Discord-Links, verglichen mit `import/reports.json`):

| Anzahl | Was |
|---|---|
| 30 | im Repo vorhanden |
| 9 | in Discord gemeldete Fehler, die nach dem Einlesen dazukamen oder schon behoben waren |
| 3 | Vorschläge |
| 1 | Entwurf |
| 2 | im Archiv |

**Teil 1, nur lesen. Geht ohne Anmeldung, mit `online.fetch` und `pullcase.same`:**

- Knopf „🔄 Abgleichen“ in „Meldungen“. Er zeigt eine Übersicht in drei Gruppen: **neu im Repo**, **anderer Status**, **nur bei dir**.
- **Neu im Repo:** Nummer, Titel, Fassung, Mod-Version, wer, Datum, Status. Markierte holen, auch mehrere auf einmal, wie „Fall holen“. Testberichte und Testpläne nicht als Fehler zeigen.
- **Anderer Status:** „bei dir: gemeldet, im Repo: angenommen“. Spock hakt an, was er übernimmt. **Nichts wird von selbst überschrieben**, denn zurzeit ist Discord oft weiter als das Repo.
- **Nur bei dir:** zeigt, was dort fehlt. Melden geht von dort aus, sobald G110 fertig ist.
- **Zuordnen** über den Discord-Link, den haben alle 30 Berichte. Bei gleicher Event-ID, aber anderem Link nur einen Hinweis geben, zum Beispiel Nr. 8 und `STH_borg.1007`.
- **Warnung vor dem Melden:** „Das gibt es dort schon“, mit Link.
- **Wer:** neue Spalten „Repo-Nr.“ und „Von“ in „Meldungen“, mit dem GitHub-Namen aus dem Feld `reporter`, bei eigenen Fällen „ich“. Filtern geht über G123. Der Name geht nie in eine KI-Anfrage oder ein Paket.
- **Beim Öffnen des Programms:** Einstellung „Beim Start nach neuen Meldungen sehen“, zuerst aus, denn bisher geht das Werkzeug nur auf Klick ins Internet. Eingeschaltet lädt es im Hintergrund und zeigt nur eine Zahl am Knopf, kein Fenster. Ohne Internet bleibt es still.
- Die Seite wird erst nach jeder Änderung neu gebaut. Darum dabeischreiben, von wann der Stand ist, falls er sich ablesen lässt.
- Feldnamen vor dem Bauen an der echten `index.json` prüfen.

**Teil 2, zurückschreiben. Baut auf G110 auf, bitte erst danach und als eigener Pull Request:**

- Status und fehlende Fälle ins Repo geben, immer mit Vorschau und einem Klick.
- Im Repo zählt ein Status nur bei Leuten mit Rechten. Wer sie nicht hat, sieht den Knopf nicht oder bekommt es gesagt.
- Haben sich beide Seiten seit dem letzten Abgleich geändert, fragt das Werkzeug.

**Wenn der Status verschieden ist (von Spock bestätigt, 27.12.2026):** Das Werkzeug zeigt beide, schlägt den weiteren Stand vor, und Spock entscheidet. Beispiel heute: `TH_mia_fleet_1` ist bei ihm „angenommen“, im Repo (Nr. 14) offen.

**Widersprüche auflösen** (Spock wünscht das, die Einzelheiten sind ein Vorschlag):

- Beide Stände nebeneinander, mit Datum soweit bekannt, dazu „Meiner“, „Der vom Repo“ und „Später“. Ohne Klick ändert sich nichts.
- Weiter ist, was in dieser Reihe später kommt: gemeldet, bestätigt, angenommen, in Entwicklung behoben, bitte nachtesten, behoben.
- Schließen sich zwei Stände aus, zum Beispiel „behoben“ und „so gewollt“ oder „abgelehnt“, gibt es keinen Vorschlag. Spock wählt selbst, der Link zum Beitrag steht daneben.
- Eine Entscheidung merkt sich der Fall. Er fragt erst wieder, wenn sich eine Seite danach ändert.

### Zu G134: M.I.D.A.S. genauer machen

Bei der Prüfung der Staatselemente hat Claude 21 Verdachtsfälle der lokalen KI am Code nachgesehen. 13 waren richtig. Daraus kommen diese Vorschläge. Was es inzwischen schon gibt, bitte auslassen und hier vermerken:

- **„Wird abgefragt“ reicht nicht als Wirkung.** Nur zählen, wenn an der Stelle auch etwas passiert. Eine Abfrage, die nur eine Anzeige steuert, ist keine Wirkung.
- **Start des Reichs mitgeben:** Flaggen, Technologien und Eigenschaften, die ein Reich beim Start bekommt (`common/scripted_effects`, `…_initialisers`). Ein echter Irrtum kam genau daher.
- **Nicht nach fehlender Wirkung fragen,** wenn der Tooltip leer ist oder alles wie im Grundspiel ist.
- **Mehrere Zeilen zu einem Sammelfall:** Funde mit gleicher Ursache markieren und als einen Fall anlegen. Jeder Fund bleibt mit Datei und Zeile einzeln aufgeführt.
- Danach die Benchmarks zu MIDAS weiter bestehen lassen. Alte Ergebnisse bleiben lesbar. Ändert sich die Frage an die KI, muss man den alten und den neuen Stand unterscheiden können.

### Zu G135: Regeln für die lokale KI an gelösten Fällen messen

**Ziel von Spock, ihm sehr wichtig:** Aus den wachsenden Fällen sollen laufend bessere Regeln für die lokale KI entstehen, damit sie mehr Fehler selbst findet. Heute sieht man nicht, ob eine neue Regel hilft oder schadet.

- **Übersicht „Woran die lokale KI scheitert“:** Fälle, bei denen eine Antwort der lokalen KI und eine geklärte Ursache vorliegen (von Claude, vom Entwickler oder von Spock bestätigt). Beide stehen nebeneinander. Spock hakt an: richtig, teilweise, falsch. Das Werkzeug darf einen Vorschlag machen, entscheidet aber nicht selbst.
- **Vorher nachsehen,** ob die Antworten je KI im Fall gespeichert bleiben. Falls nicht, ab jetzt beide aufheben.
- **Regelentwurf:** Zu markierten Fehlgriffen baut ein Knopf einen Auftrag für Claude: höchstens drei allgemeine Regeln, mit Begründung und ohne die Lösung eines einzelnen Falls zu verraten. Das Ergebnis ist nur ein Entwurf.
- **Vergleich:** Dieselben Fälle und dasselbe Modell einmal mit der jetzigen `regeln.md` und einmal mit dem Entwurf. Die Anzeige nennt, was besser und was schlechter wurde. Dafür die Benchmarks nutzen (`bench.py`, `benchcases.py`) und kein zweites System bauen.
- **Ehrlich messen:** Fälle, aus denen die Regel stammt, getrennt von den übrigen auswerten. Sonst sieht jede Regel gut aus.
- `regeln.md` ändert sich nie von selbst. Ist ein Entwurf besser, kommt er wie bisher über einen Pull Request hinein.
- Private Fälle bleiben auf dem Rechner. Ins öffentliche Repo kommen nur allgemeine Regeln.

### Zu G136: Stellaris-Fassungen vergleichen, Teil 1

**Idee von Spock (26.12.2026):** Aktuell ist 4.6.2. Kleine Updates sind meist harmlos, große wie 4.7 machen jedes Mal etwas kaputt. Das Werkzeug soll zeigen, was sich im Grundspiel geändert hat und was das für die Mod heißt. Mit Spock sind die Einzelheiten noch nicht besprochen. Darum hier nur der Teil, der sicher gebraucht wird:

- **Stand sichern:** Ein Knopf sichert die Textdateien des Grundspiels mit Fassung und Datum. Der Ordner des Spiels wird nur gelesen. Das muss **vor** dem nächsten Update geschehen, danach ist der alte Stand weg. Ist die installierte Fassung noch nicht gesichert, erinnert das Werkzeug mit einer Zeile daran.
- **Nur auf dem eigenen Rechner:** Die Dateien gehören Paradox und kommen nie ins Repo, in ein Paket oder in einen Bericht. Der Ordner gehört in `.gitignore`. Größe vorher anzeigen, gepackt speichern, alte Stände nur auf Klick löschen.
- **Vergleichen:** zwei Stände oder ein Stand gegen das installierte Spiel, nach Definitionen wie in „Mod-Versionen“ (`modnews.compare`), nicht nach Zeilen.
- **Was die Mod betrifft, zuerst:** Definitionen und ganze Dateien, die die Mod überschreibt und die sich im Grundspiel geändert haben. Danach Namen, die im Grundspiel weggefallen sind und die die Mod noch benutzt. Der Rest steht zugeklappt darunter.
- Jeder Treffer ist ein Hinweis und kein Fehler. Ein Fall entsteht nur auf Klick.
- **Noch nicht bauen:** Vergleich mit KI, eigene Behandlung der frühen Beta für Tester. Das klärt Spock erst.

### Zu G110: Aus dem Werkzeug ins Berichte-Repo melden

Spock hat die GitHub-App angelegt. **Client ID:** `Iv23liD122zn4e0kYND8`. Sie ist nicht geheim. Ein „Client secret“ wird nie gebraucht und nie ins Werkzeug geschrieben.

**Die Einzelheiten stehen in `2026-12-26_einundzwanzigste-runde.md` unter G110** und gelten weiter. Neu dazu:

- Noch nicht geprüft: ob „Device Flow“ eingeschaltet ist, ob nur „Issues: Read and write“ erlaubt ist und ob die App nur für `stnh-reports` installiert ist. Schlägt das Anmelden fehl, soll das Werkzeug sagen, woran es liegt.
- In den Tests nie wirklich melden, nur mit nachgestellten Antworten. Den ersten echten Bericht schickt Spock selbst.

## 2026-12-27 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.119.0) auf.


**G122 · Tags bleiben, 1.119.1**

- „Fertig“ und die Eingabetaste übernehmen, was angekreuzt ist. Esc und das X schließen nur.
- Bei mehreren markierten Fällen ändert „Fertig“ allein nichts. „Vorschlag nehmen“ gibt dort jedem Fall ohne Tags seinen eigenen. Wer schon Tags hat, bleibt ganz, wie er ist.
- Ein einzelner markierter Fall ohne Tags zeigt in „Meldungen“ jetzt auch gleich seinen Vorschlag.

**G131 · Besserer Titel, 1.119.2**

- Titel ist der erste Satz, höchstens 100 Zeichen, ohne Klammern mit Dateien. Dein Beispiel endet jetzt bei „… wird über on_fail gestartet“. Der volle Text steht weiter in der Beschreibung.
- Nach „↗ Fall öffnen“ steht die Eingabe im Titel, alles markiert.
- Die erste Event-ID im Text wird „Letztes Event“.
- „To be Categorized“ kommt nur noch von Hand. In alten Fällen, in denen es schon gewählt ist, bleibt es.

**G125 · Getipptes bleibt, 1.119.3**

- Steht im Feld „Antwort“ schon etwas, wird es nie ersetzt. Darunter erscheint „Antwort von Claude übernehmen“. Danach heißt der Knopf „Eigene Antwort zurückholen“. Beide sind im Fall gespeichert.
- Auch Name, Datum, Art und Nachricht bleiben, wenn sie sich in der Zwischenzeit geändert haben.
- „Erklärung für dich“ lässt sich nicht von Hand ändern. Kommt eine neue, steht die alte darunter als „Frühere Erklärung“.

**G127 · Spalten bedienen, 1.120.0**

- Gilt für alle Tabellen. Zu greifen ist die Linie jetzt schon sechs Pixel daneben, bei 225 % entsprechend mehr.
- Mittig stehen Angaben fester Länge bis 180 Pixel Spaltenbreite, zum Beispiel Status, Art, Angelegt, Link, Ablage und Zahlen. Titel und längere Texte stehen links. „Analyse“ bleibt links, weil dort die Ampel sitzt.
- Breiten sind je Tabelle gespeichert und unabhängig von der Vergrößerung.
- Im Rechtsklick kommt mit G123 der Filter dazu.

**G123 · Listen filtern, 1.121.0**

- ▾ an der Überschrift, Rechtsklick auf sie zeigt „▾ Filtern …“ ganz oben. Jeder Haken wirkt sofort. Ab elf Werten gibt es ein Suchfeld, „Alle“ und „Keine“ gelten dann nur für die gefundenen.
- Die Zahl je Wert rechnet die Filter der anderen Spalten schon ein, wie in Excel.
- **Meldungen:** Status, Art, Titel (für offene Rückfragen), Einschätzung, Analyse, Tags, Ablage, Nachtesten. Die beiden Auswahllisten oben bleiben als Abkürzung und zeigen immer dasselbe. Wer an „Ablage“ das Archiv wählt, sieht es auch, wenn es sonst ausgeblendet ist.
- **Lokalisierung:** Kategorie, Im Spiel, Spielstand. Für den Status gibt es dort schon die Haken über der Liste, ein zweiter Filter hätte sich mit ihnen widersprochen.
- Nur sichtbare Zeilen sind markiert. „Status setzen“, Strg + A und Zusammenlegen treffen also nie etwas Verstecktes.
- Bei einem Sprachwechsel fallen die Filter weg, außer in Meldungen und Lokalisierung.

**G132 · Tabellen wie in Excel, 1.122.0**

- Strg + C und „Nur diese Zelle kopieren“ gibt es in jeder Tabelle. Vor `=`, `+`, `-` und `@` kommt ein Hochkomma, Zahlen wie -5,3 bleiben Zahlen.
- Kopiert wird, was man sieht: nur sichtbare Spalten, in der Reihenfolge der Anzeige.
- Lokalisierung hat keine getönten Zeilen, dort trägt jede Zeile schon die Farbe ihres Befunds.
- Die Anzahl steht unter MIDAS, Ähnliche Fehler, Lokalisierung, Texte, Mod-Versionen und den Läufen der Benchmarks. „Meldungen“ nennt sie schon oben. Unter den Treffern der Fehlersuche ist zu wenig Platz.

**G133 · Tabellen wie in Excel, Teil 2, 1.123.0**

- Verschieben: Ab acht Pixeln Weg wird gezogen, darunter ist es ein Klick zum Sortieren. In Listen mit Gruppen bleibt die Spalte mit den Namen vorn.
- CSV: im Rechtsklick auf eine Überschrift. Listen mit Gruppen (Prüfungen, Log-Fehler, Abhängigkeiten) haben den Punkt nicht, dort passt eine flache Datei schlecht. Die vorhandenen Ausgaben sind unverändert.
- Gemerkte Filter: „💾 Merken …“ über der Liste oder im Rechtsklick. Gibt es einen Wert nicht mehr, fällt er weg, und über der Liste steht, welcher.

**G128 · Verlauf und Nebenbefund leicht finden, 1.124.0**

- „💬 Entwickler …“ steht an den drei Stellen, der alte Knopf unten rechts ist weg. Mit Nachrichten heißt er „💬 Entwickler (3)“.
- In „Meldungen“ steht 💬 vor jedem Fall mit Nachrichten, bei offener Frage 💬❓. Ein Klick darauf öffnet den Fall mit seinem Verlauf, das Fenster gehört ja zum offenen Fall. Am Filter von „Titel“ gibt es dazu „mit Nachrichten“.
- „＋ Neuer Fall aus Markierung“ erscheint oben rechts, sobald „KI-Analyse“ gewählt ist, auch im Rechtsklick. Danach steht daneben „↗ Fall öffnen“.
- Claude nennt Nebenbefunde jetzt in einem eigenen Abschnitt und offene Prüfungen getrennt darunter. „Nicht geprüft“ ist also kein Nebenbefund. In alten Antworten fehlt der Abschnitt, dort markierst du weiter selbst.
- Sternchen und Akzente sind in „KI-Analyse“ nur verdeckt. Gespeichert wird der Text unverändert.
- **Frage:** Der Knopf „Verlauf“ unten im Hauptfenster zeigt das Protokoll des Werkzeugs. Soll er „Protokoll“ heißen, damit er nicht mehr in die Irre führt?

**G130 · Bugreport links aufgeräumt, 1.125.0**

- Aufteilung wie im Bild, `fieldgrid.py` rechnet sie aus. Wie viele Spalten passen, hängt vom Platz und vom breitesten Feld ab, also auch von Sprache und Vergrößerung.
- Fehlen Felder, rücken die anderen auf, und das letzte einer Reihe füllt sie aus. „▸ Weitere Felder“ steht rechts oben im Block „Fall“.
- „Rechner“ lässt sich nicht zuklappen: Betriebssystem, Laden und Spielmodus gehen fast immer in den Bericht. Bei Textfehlern und Balance verschwindet der Block ganz.
- Die Blöcke haben Überschriften, aber keinen eigenen Rahmen. Das spart Höhe, denn mit den Beschriftungen darüber ist die Seite ohnehin länger geworden. Sie rollt.

**G129 · „Über A.R.G.U.S.“, 1.125.1**

- Alle drei Namen mit Punkten, der Bereich in den Einstellungen auch. Ein eigenes Fenster gibt es seit 1.117.0 nicht mehr.
- Der Vulkanische Gruß liegt in allen 18 Größen in `icons/`, eine `.ico` gibt es dafür nicht.

**G126 · Sicherheit, 1.126.0**

Geprüft habe ich alle Stellen, die Programme starten, fremde Dateien lesen, löschen oder ins Internet gehen. Das ist behoben:

- **Claude** bekommt nur noch Read, Grep und Glob, nur für die genannten Ordner. Einstellungen und Startbefehle, die jemand in einen Mod-Ordner legt, gelten nicht mehr. Kennt eine ältere Fassung von Claude Code die Schalter nicht, lässt das Werkzeug sie weg und verbietet Schreiben und Befehle wie bisher einzeln.
- **Programme von Windows** startet das Werkzeug mit vollem Pfad. Pfade und Namen sind nie mehr Teil eines Befehls.
- **git** übernimmt keine Einstellungen aus einem fremden Verlauf, die etwas starten könnten.
- **Zip-Dateien und Spielstände** haben eine Obergrenze beim Entpacken.
- **Testmod:** „Öffnen“ startet nur Text und Bilder, sonst öffnet sich der Ordner. Namen, die aus dem Ordner hinausführen, gelten nicht.
- **Fall holen** überschreibt nie eine andere Datei gleichen Namens.
- **Papierkorb:** Verknüpfungen auf andere Ordner werden nie gelöscht.

**Der Wächter** ist `tests/test_guard.py`, die Regeln dazu stehen in `SICHERHEIT.md`.

**Bitte testen:** eine Analyse und eine Rückfrage mit dem echten Claude. Die Schalter habe ich nur an der Hilfe von Claude Code geprüft, nicht mit einer Anfrage, denn die kostet Kontingent. Deine eigenen Einstellungen von Claude Code, zum Beispiel ein fest gewähltes Modell, gelten in neueren Fassungen für das Werkzeug nicht mehr.

**Bitte gegenprüfen**, wie du es vorgeschlagen hast.

**G124 · Mit dem Berichte-Repo abgleichen, Teil 1, 1.127.0**

- An der echten `index.json` nachgesehen: 30 Berichte, alle Feldnamen stimmen. `status` ist dort zurzeit überall `open`, das gilt als „gemeldet“.
- „Von wann ist die Seite?“ lässt sich ablesen, es steht oben im Fenster.
- „Haken“ sind markierte Zeilen, wie in den anderen Listen. „Später“ gilt nur für das offene Fenster.
- Entscheidungen, Nummern und Namen liegen in `staende/repo.json`, nicht im Fall. So kann der Name in keine KI-Anfrage und kein Paket geraten.
- „Von“ heißt bei eigenen Fällen „ich“, bei geholten steht der Name. Dein Name steht im Repo auch bei Berichten, die der Bot eingelesen hat.
- „Nur bei dir“ zählt gemeldete Fälle. Wie viele Entwürfe, Vorschläge und archivierte es außerdem gibt, steht darunter.
- „Bei dir zuletzt geändert“ ist das Datum der Datei. Wann genau du einen Status gesetzt hast, merkt sich das Werkzeug bisher nicht.

**G134 · M.I.D.A.S. genauer, 1.128.0**

An einer echten Beta nachgerechnet (287b59, 305 Staatselemente, ohne KI): Von 37 Verdachtsfällen „Keine Wirkung“ bleiben 14.

- **Wirkung statt Abfrage:** Steht die Abfrage nur in einem Text, einem Bild, einem Tooltip oder im Verhalten der KI-Reiche, zählt sie nicht. Das gilt für alle drei Bereiche. In einem Eintrag steht dann „Nur für eine Anzeige fragt danach“.
- **Start des Reichs:** Die lokale KI sieht jetzt, was ein Reich mit dem Staatselement bekommt, aus den Startskripten und bei fest vorgegebenen Reichen. Die Talosianer bekommen dort `trait_survivor_talos`, genau das verspricht ihr Tooltip. Dieser Verdacht ist weg.
- **Nicht fragen,** wenn kein Tooltip etwas verspricht oder Skript und Beschreibung wie im Grundspiel sind.
- **Mehrere Zeilen zu einem Sammelfall** gibt es schon seit einer früheren Runde: Zeilen markieren, „Als ein Sammelfall …“. Jeder Fund steht darin mit Datei und Zeile.
- **Benchmarks:** Neue Spalte „Frage“ mit „wie heute“ oder „frühere“, beim Vergleich steht ein Hinweis dabei. Alte Läufe bleiben lesbar und gelten als „alte Bewertung“, bis du „Neu bewerten“ drückst.
- **Bitte einmal** `python benchcases.py` laufen lassen, wenn 7e555e79 installiert ist. Bei einzelnen echten Fällen kann sich die Prüfsumme geändert haben. Hier ist eine andere Beta installiert.

**G135 · Regeln an gelösten Fällen messen, 1.129.0**

- **Nachgesehen:** Bisher stand im Fall nur die letzte Analyse. Ab jetzt hebt er die letzte eigene Analyse jeder KI auf. Für ältere Fälle liest das Werkzeug die Antwort der lokalen KI aus dem Debug-Ordner, soweit er noch da ist.
- **Geklärt** ist eine Ursache durch Claude, durch eine Nachricht des Entwicklers („Fehler bestätigt“, „Lösung bestätigt“, „Ist eingebaut“) oder durch deinen Status ab „bestätigt“.
- **Vorschlag** für dein Urteil: Kommen dieselben Schlüssel und Dateien vor? Mehr kann das Werkzeug ohne KI nicht sagen, darum entscheidest du.
- **Der Vergleich** läuft über die Benchmarks, mit deinen Fällen und den fünf festen Analysen, auf Wunsch dreimal je Fall. Zwei Läufe entstehen, „heutige Regeln“ und „Entwurf“. Anhalten und Fortsetzen geht wie immer.
- **Ehrlich gezählt:** Fälle, aus denen die Regel stammt, stehen getrennt. In der Bilanz zählen nur die übrigen.
- Bewertet wird im Vergleich automatisch, wieder nach Schlüsseln und Dateien. Im Fenster „Benchmarks“ kannst du jedes Urteil von Hand ändern, dann ändert sich auch der Vergleich.
- Eigene Fälle haben lange Nummern. Ein Bericht nimmt sie nicht mit, und für diese Läufe ist „Bericht speichern“ aus.
- Mit einer echten KI ist das hier nicht gelaufen, weder der Entwurf noch der Vergleich.

**G136 · Stellaris-Fassungen vergleichen, Teil 1, 1.130.0**

An einem echten Stellaris v4.6.2 ausprobiert: Sichern dauert dort rund eine Sekunde und braucht 15 MB.

- **Bitte gleich einmal sichern,** bevor 4.7 kommt: Reiter „Mod-Versionen“, „🪐 Stellaris-Fassungen vergleichen …“, „📦 Stand sichern“.
- Gesichert sind `common`, `events`, `interface` und die Texte auf Englisch und Deutsch. Bilder, Töne und gepackte Erweiterungen nicht.
- Verglichen wird wie in „Mod-Versionen“ nach Definitionen. Was nur in eine andere Datei umgezogen ist, gilt nicht als weggefallen, und ein Name in einem Kommentar zählt nicht als benutzt.
- Ein echtes Update konnte ich nicht vergleichen, nur ein nachgestelltes. Mit der installierten Mod dauerte das rund zwölf Sekunden.
- Im Entwurf stehen Namen, Pfade und der Bezug zur Mod, nie der Code des Spiels.

**G110 · Ins Berichte-Repo melden, 1.131.0**

- **Noch nie wirklich gelaufen.** Angemeldet und gemeldet wurde nur mit nachgestellten Antworten, wie du es wolltest. Den ersten echten Bericht schickst du.
- **Schlägt das Anmelden fehl,** sagt das Werkzeug, woran es liegt: „Device Flow“ aus, App nicht installiert, Recht „Issues“ fehlt, Code abgelaufen.
- Ein „Client secret“ braucht es nirgends. Läuft der Zugang ab, erneuert ihn das Werkzeug damit, was GitHub ihm bei der Anmeldung gegeben hat.
- **Der Text** hat dieselben Überschriften wie das Formular. Steht in einem Feld selbst eine Überschrift, „Status: …“ oder ein @Name, wird das entschärft. Sonst könnte ein Bericht das Repo etwas tun lassen oder jemanden benachrichtigen.
- **Stand der Lösung** steht als erster Satz unter „Suggested fix“: „Tested in a local patch mod.“ oder „Not tested in-game.“
- **Anhänge** wie besprochen: Danach öffnen sich der Bericht und der Ordner. Im Formular gibt es das Feld nach dem Absenden nicht mehr, darum gehören sie in einen Kommentar.
- Kommt keine Antwort, sagt das Werkzeug, dass es vielleicht trotzdem angekommen ist, und fragt vor einem zweiten Versuch.
- Gibt es schon einen Beitrag in Discord, steht sein Link im Bericht. Der Abgleich erkennt den Fall dann von selbst.

**G124 · Teil 2, zurückschreiben, 1.132.0**

- **Status:** In „Anderer Status“ steht „🌐 Meinen ins Repo geben …“, aber nur für Angemeldete mit Rechten im Repo. Nach einer Rückfrage schreibt das Werkzeug einen Kommentar „Status: …“ in den Bericht, darauf hört das Repo schon. So steht im Verlauf auch, wer es war.
- Immer nur einer auf einmal, jeder mit seiner Vorschau.
- **Fehlende Fälle:** In „Nur bei dir“ öffnet „🌐 Melden …“ den Fall mit der Vorschau aus G110.
- **Beide geändert:** Das Werkzeug merkt sich beide Stände vom letzten Abgleich. Haben sich seitdem beide geändert, steht das da, und es schlägt nichts vor.

**Kurze Testliste für Spock**, das Wichtigste zuerst:

1. **Stellaris sichern**, bevor 4.7 kommt: Reiter „Mod-Versionen“, „🪐 Stellaris-Fassungen vergleichen …“, „📦 Stand sichern“.
2. **Eine Analyse und eine Rückfrage mit dem echten Claude.** Seit G126 hat er engere Rechte, das konnte ich nicht mit einer echten Anfrage prüfen.
3. **Meldungen:** An „Status“ das ▾ anklicken, „angenommen“ und „behoben“ zusammen wählen. Dann Spalten ziehen, verschieben, doppelt auf die Trennlinie klicken, mit Strg + C nach Excel kopieren.
4. **Tags:** Mehrere alte Fälle markieren, „🏷 Tags …“, „Vorschlag nehmen“.
5. **Entwickler:** Auf 💬 vor einem Titel klicken. In „KI-Analyse“ Text markieren und „＋ Neuer Fall aus Markierung“ drücken.
6. **Bugreport:** Sieht die linke Seite so aus, wie du es im Bild meintest, auch in einem schmalen Fenster?
7. **🔄 Abgleichen:** Stimmen die drei Gruppen, zum Beispiel `TH_mia_fleet_1` und Nr. 14?
8. **Anmelden und melden:** Erst nur anmelden und wieder abmelden. Dann einen Fall mit dem Titel „Test“ melden und im Repo schließen.
9. **📐 Regeln messen …:** Ein paar Fälle beurteilen, dann einen Entwurf und einen Vergleich.
10. **M.I.D.A.S.:** Die Staatselemente neu einlesen. Sind die verbliebenen Verdachtsfälle „Keine Wirkung“ besser als vorher?

**Nicht geprüft:** alles, was man mit eigenen Augen sehen muss. Außerdem jede echte Anfrage an Claude, an die lokale KI und an GitHub, ein echtes Stellaris-Update, mehrere Bildschirme mit verschiedener Vergrößerung und Linux.

**Offene Fragen**, sie halten nichts auf:
- Soll der Knopf „Verlauf“ unten im Hauptfenster „Protokoll“ heißen (siehe G128)?
- „Rechner“ im Bugreport zuklappbar machen, oder reicht es so (siehe G130)?

Damit ist die Runde fertig, alle 16 Punkte sind gebaut. G27 wartet weiter auf ein echtes `game.log`, der Claude von Grinsel hält hier an.
