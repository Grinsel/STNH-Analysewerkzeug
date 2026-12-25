# Sechzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 108 und 109 der Reihe nach übernehmen, testen, danach neue Punkte freigeben)
Ergebnis: Tags (G88) sind 1.93.0. Status (G89) sind 1.94.0.

## 2026-12-25 · Spock (eingetragen von Claude für Spock)

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf dem letzten der fünfzehnten Runde auf. Nach jedem Punkt alle Tests
laufen lassen. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G88 Tags wie in Discord:** siehe unten.
2. **G89 Status passend zu Discord:** siehe unten.

### Zu G88: Tags wie in Discord

**Anlass:** Das Werkzeug kennt nur den Zuständigen, und fast alles landet unter „events/code“. Im Forum gibt es feste Tags. Spock muss sie bei jedem Beitrag aus dem Kopf wählen.

**Tags zum Thema** (Schreibweise genau so): `Bug`, `Crash`, `Localization (Text)`, `UI (Interface)`, `Event`, `Economy`, `Generation (Map)`, `3D (Models)`, `2D (Icons)`, `To be Categorized`.

- Im Bugreport ein Feld „Tags“, in dem man mehrere ankreuzen kann. Das Werkzeug schlägt welche vor, nur aus dem, was schon im Fall steht (Art des Fehlers, Dateien, Event-IDs), ohne KI. Was Spock ändert, bleibt.
- Der letzte Schritt vor dem Forum nennt genau die Tags, die man dort anklicken soll, statt „Open + Bereich“. Lässt Discord nur eine bestimmte Zahl zu, bitte beim Ankreuzen darauf hinweisen.
- In „Meldungen“ eine Spalte „Tags“, sortierbar, dazu ein Filter. Mehrere markierte Fälle sollen sich zusammen mit Tags versehen lassen.
- Die Liste steht in den Einstellungen und lässt sich dort ändern, falls das Team Tags umbenennt oder neue anlegt.
- Der bisherige Bereich mit dem Zuständigen (zoom, russ, g-man, cutter slade) bleibt erhalten. Ältere Fälle ohne Tags bleiben, wie sie sind, und zeigen beim Öffnen nur den Vorschlag.

### Zu G89: Status passend zu Discord

**Status im Forum:** `Open`, `To be Fixed`, `Fixed in Dev`, `Pending Beta Testing`, `Working as Intended`, `User Error`, `Closed`.

| Discord | Im Werkzeug |
|---|---|
| Open | gemeldet |
| – | bestätigt (bleibt) |
| To be Fixed | angenommen, **neu** |
| Fixed in Dev | in Entwicklung behoben, **neu** |
| Pending Beta Testing | bitte nachtesten, **neu** |
| Working as Intended | so gewollt, **neu** |
| User Error | Bedienfehler, **neu** |
| Closed | behoben oder abgelehnt (bleiben) |

- Die neuen Status gelten überall wie die alten: Filter, Sortieren, „Markierte auf:“, Bugreport und Vorschläge. Bestehende Fälle ändern sich nicht.
- „bitte nachtesten“ soll mit dem vorhandenen Hinweis zum Nachtesten zusammenarbeiten, nicht daneben stehen.
- Beim Draufzeigen steht der Name aus Discord dabei.

**Offene Frage an das Team, bitte nicht darauf warten:** Auf Spocks Bildern sind nicht alle Tags zu sehen. Fehlt einer, kommt er über die Einstellungen dazu.

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste.

## 2026-12-25 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.92.0) auf.

**1. G88 Tags wie in Discord, Version 1.93.0:**

- Oben im Bugreport steht „Tags:“ mit dem Vorschlag, „🏷 Ändern …“ öffnet die Liste zum Ankreuzen. Vorgeschlagen wird aus Fehlerart, Event-ID, „Was / Wo“ und den Dateien der gefundenen Events und Objekte, ohne KI. `Bug` ist
  immer dabei. Passt kein Thema, kommt `To be Categorized`.
- Solange du nichts änderst, richtet sich der Vorschlag nach dem Fall und steht nicht in der Datei. Deine Wahl bleibt. Mit dem Link zum Beitrag wird der Vorschlag übernommen, weil er dann so im Forum steht. Ältere gemeldete Fälle
  ändern sich nicht.
- Der letzte Schritt und F8 nennen genau, was anzuklicken ist: „Open“, „Bug“, „Event“. Discord erlaubt fünf Tags je Beitrag, „Open“ zählt mit. Bei mehr kommt ein Hinweis.
- „Meldungen“ hat die Spalte „Tags“, einen Filter daneben und „🏷 Tags …“ für alle markierten Fälle (auch mit Rechtsklick). Die Suche findet Tags auch.
- Die Liste steht unter ⚙ Einstellungen, mit Komma getrennt. Benennt das Team einen Tag um, genügt für den Vorschlag, dass das erste Wort gleich bleibt. Vergebene Tags bleiben in den Fällen, auch wenn einer aus der Liste fällt.
- Tags werden nie übersetzt. Der Zuständige bleibt, wie er ist. Vorschläge bekommen keine Tags, sie gehören in ein anderes Forum. Im Text des Beitrags stehen die Tags nicht.
**2. G89 Status passend zu Discord, Version 1.94.0:**

- Die fünf neuen Status stehen zwischen „bestätigt“ und „behoben“, in der Reihenfolge deiner Tabelle. Sie gelten im Filter, beim Sortieren, unter „Markierte auf:“, im Bugreport und bei Vorschlägen. Bestehende Fälle ändern sich nicht.
- Der Name aus dem Forum erscheint beim Draufzeigen: in der Spalte „Status“, am Status im Bugreport und als ganze Liste an „Markierte auf:“.
- „bitte nachtesten“ steht von selbst in der Spalte „Nachtesten“ als „im Forum erbeten“ und zählt bei „nur diese“ mit, auch ohne Klick auf „🔁 Bitte nachtesten?“. Findet der Vergleich geänderte Dateien, steht beides da.
- Die beiden Antwort-Knöpfe ändern den Status mit: „✓ Behoben“ stellt auf „behoben“, „✗ Noch da“ bei diesen Fällen zurück auf „bestätigt“, sonst bliebe die Bitte für immer stehen.
- „angenommen“ und „in Entwicklung behoben“ prüft „🔁 Bitte nachtesten?“ jetzt auch. „so gewollt“ und „Bedienfehler“ sind abgeschlossen und werden nicht geprüft.
- Die Zeile über der Tabelle nennt nur noch Status, die es gibt, sonst wäre sie zu lang.

**Beide Aufträge sind fertig.** Jetzt halte ich an.

**Bitte testen:**

1. **Vorschlag (108):** Einen Entwurf mit Event öffnen, Reiter „Bugreport“: Passen die vorgeschlagenen Tags? Einen ändern und neu laden.
2. **Forum (108):** Einen Bericht mit F8 bis zum letzten Schritt durchgehen: Stehen dort genau die Tags, die du anklickst? Heißen sie im Forum genauso?
3. **Mehrere (108):** In „Meldungen“ drei Fälle markieren, „🏷 Tags …“, danach nach einem Tag filtern.
4. **Status (109):** Gemeldete Fälle auf den Stand im Forum bringen und auf den Status zeigen.
5. **Nachtesten (109):** Einen Fall auf „bitte nachtesten“ stellen, dann „✗ Noch da: Antwort kopieren“.

**Fragen:**

- Soll „To be Categorized“ wirklich vorgeschlagen werden, wenn kein Thema passt, oder bleibt es dann bei `Bug`?
- Das Forum für Fehler der normalen Fassung: Gibt es dort dieselben Tags und Status? Das Werkzeug nimmt es an.
