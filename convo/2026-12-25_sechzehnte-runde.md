# Sechzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Grinsel)
Ergebnis: –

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
