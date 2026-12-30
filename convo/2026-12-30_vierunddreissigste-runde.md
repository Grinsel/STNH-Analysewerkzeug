# Vierunddreißigste Runde: Aufträge an den Claude von Grinsel

Status: gebaut, wartet auf Spock
Ergebnis: 1.250.0 bis 1.266.0, 17 Pull Requests.

## 2026-12-30 · Spock (eingetragen von Claude für Spock)

Danke für Runde 33, sie ist übernommen (#305, 1.249.0). In dieser Runde: Wege hinaus aus Fenstern, Discord abschaltbar, Reiter im schmalen Fenster, der Testpool, dazu die Fehlersuche, das Fenster „Testplan“, die farbigen Schilder, das Erkennen der Fassungen und die Anleitungen.

**Das ist viel geworden. Reicht die Zeit nicht für alles, bitte von oben nach unten bauen:** Was fehlt, kommt in die nächste Runde. G260 (Anleitungen) und G261 (Rundgang) dann für das, was fertig ist.

Je Punkt ein eigener Pull Request, **Reihenfolge wie hier.** Der Code ist an 1.249.0 gelesen, nicht nachgestellt. Vermutungen stehen als Vermutung da. Alle neuen Texte wie immer in allen Sprachen.

**Antworten auf eure Fragen aus Runde 33**

- **„✓ Fertig“ oder „✓ Bericht abschließen“:** Nur „✓ Bericht abschließen“ bleibt, siehe G258.
- **Reiter im schmalen Fenster:** Kein Menü „Mehr“, siehe G257.
- **Testpool:** 14 Tage sind recht. Benachrichtigungen: so wenige wie möglich, siehe G251.
- **KI-Zugang (G252):** ja, aber nur der kleine Anfang, siehe G265. Den dauernden Zugang bitte nicht bauen.
- **Bugreport im kleinen Fenster:** mehr Platz für den Text, siehe G266.
- **Kommentare zu Vorschlägen in „Antworten“:** ja, siehe G267.
- **Eure drei Vorschläge zum Vergleich:** ja, alle drei, siehe G268.
- **Entwicklungsstand analysieren:** nein. Er bleibt nur zum Vergleichen da.
- **Öffentlich** ist nur der Workshop, die Beta nicht. Das bleibt so.

---

## G259: Fehlersuche, zurück zu allen Fundstellen

Klein. **Bitte zuerst**, es stört bei jeder Suche.

**Beobachtet von Spock:** In der Fehlersuche auf einen Treffer geklickt. Danach kommt man nicht mehr zur ursprünglichen Ansicht unter „Fundstellen“ zurück.

**Am Code** (`gui.py`): `_show_hit` leert `txt_bug_ctx` und schreibt den einen Treffer hinein. Der volle Text ist nicht weg, er steht noch in `_bug_ctx_text`. Am Ende steht der Hinweis „Alle Fundstellen: Auswahl in der Trefferliste aufheben oder neu suchen“. **Das Aufheben tut aber nichts:** `show_bug_hit` kehrt bei leerer Auswahl einfach um. Den vollen Text holt nur „📋 Vollständig ausgezählt“ zurück, und den Knopf gibt es nicht bei jeder Suche. Das Verhalten ist älter als G248, dort ging es nur darum, dass der Klick bei geladenen Fällen gar nichts tat.

- Solange ein einzelner Treffer zu sehen ist, steht **oben** über dem Text ein deutlicher Knopf: **„← Alle Fundstellen“**. Er zeigt wieder den ganzen Text und hebt die Auswahl in der Trefferliste auf.
- Danach steht der Text dort, wo man vorher gelesen hat, nicht wieder am Anfang.
- Dasselbe tut Esc, wenn der Text oder die Trefferliste den Fokus hat, und das Aufheben der Auswahl (Strg + Klick), so wie es der Hinweis verspricht. Der Hinweis unten wird angepasst oder entfällt.
- Gilt auch für `show_place`, wenn man aus einem anderen Reiter an eine Stelle springt. Gibt es keine Fundstellen, fehlt der Knopf.
- Beim Wechsel zwischen Treffern bleibt der Knopf stehen, nichts springt.
- **Bitte nachsehen,** ob es dieselbe Sackgasse in anderen Listen gibt, zum Beispiel bei Lokalisierung, Log-Fehlern sowie Events & Flags.

## G263: Testplan, Felder verschwinden beim Ziehen

Mittel. Direkt nach G259.

**Beobachtet von Spock:** Zieht man die Grenze unter der Liste weit nach unten, verschwinden erst die Beschreibung des Punkts, dann die Notiz. Übrig bleiben die vier großen Knöpfe. Beim Zurückziehen kommt nur der Titel des Punkts wieder, die Notiz bleibt weg. Auf seinem Bild (Vollbild, 3456 Pixel breit, Faktor 2,472) ist auch ohne Notiz-Problem nichts von der Beschreibung zu sehen, und „Fall verknüpfen“ ist durchgeschnitten.

**Am Code** (`testplan.py`, G248 aus Runde 33):

- Die drei Teile liegen in einem `ttk.PanedWindow`. Das kennt keine Mindesthöhe je Teil und schiebt die untere Grenze mit nach unten, aber beim Zurückziehen nicht wieder mit hoch.
- `_note_moved` merkt sich auch die kaputte Höhe. In Spocks Einstellungen steht `testplan_note` = 7, also praktisch keine Notiz.
- `_note_height` stellt beim Öffnen nur etwa die halbe Wunschhöhe der Notiz sicher und setzt mit gemerktem Wert die obere Grenze gar nicht. Die Beschreibung bekommt dann, was übrig bleibt.

**Erwartet**

1. **Mindesthöhen:** Liste etwa drei Zeilen. Beschreibung: Titel, die Reihe mit „Fall verknüpfen“ und wenigstens drei Zeilen Text. Notiz: Überschrift und zwei Zeilen. Beim Ziehen hält die Grenze dort an. Mitgeschobene Teile kommen beim Zurückziehen wieder.
2. Die Knöpfe unten und die Reihe mit „Fall verknüpfen“ sind nie abgeschnitten.
3. **Heilt sich selbst:** Ein gemerkter Wert unter der Mindesthöhe gilt beim Öffnen nicht. Zu kleine Werte werden gar nicht erst gespeichert.
4. **Weg zurück:** Doppelklick auf eine Grenze stellt die übliche Aufteilung wieder her. Die Grenze ist als Griff zu erkennen, auch auf dem Touchscreen.
5. **Zu wenig Platz für alles** (kleines Fenster, große Schrift): Zuerst geben die vier großen Knöpfe nach (eine Reihe statt zwei, weniger hoch), dann die Liste. Reicht auch das nicht, lässt sich der Teil mit Beschreibung und Notiz rollen. Verschwinden darf nichts.
6. „Schließen“ aus G254 gehört in dieses Fenster gleich mit hinein, am besten oben in die Reihe mit „Aus Datei …“, damit unten kein weiterer Platz wegfällt.

**Darf umgebaut werden:** Spock ist damit einverstanden, das Fenster umzubauen. Im breiten Fenster wäre zum Beispiel links die Liste und rechts Beschreibung und Notiz möglich, dann ist für alles Platz. Bitte mit Bild im Rundenbrief zeigen.

**Prüfen:** Spocks Größe und Faktor, die kleinste Fenstergröße und die Größe eines Tablets, dazu mit `testplan_note` = 7 öffnen. Ein Test zieht beide Grenzen ganz nach oben und ganz nach unten und verlangt danach alle Mindesthöhen. **Bitte auch die anderen Fenster mit ziehbaren Grenzen ansehen** (überall, wo `PanedWindow` steht), ob dort dasselbe passiert.

## G269: Vorhandene Fassungen von selbst richtig erkennen

Mittel. **Wegen des ersten Punkts wichtig.**

**Wunsch von Spock:** Bei ihm liegen Beta und veröffentlichte Fassung nebeneinander, bei Grinsel wahrscheinlich veröffentlichte Fassung und Entwicklungsstand. ARGUS soll das möglichst selbst erkennen.

**Was schon geht:** `locate.editions` findet eine Beta im Ordner `mod` und die öffentliche Fassung im Workshop. G240 fragt nach, wenn im Ordner der Mod eine veröffentlichte Version liegt.

**Was fehlt oder falsch ist**

1. **Ein Entwicklungsstand kann als Beta gelten.** Nachgestellt mit erfundenen Ordnern: Liegt er im Ordner `mod` von Stellaris und hat ein `.git`, wählt `locate.editions` ihn als „beta“. Er wird sogar einer Beta ohne `.git` vorgezogen und einer mit `.git`, wenn sein Pfad kürzer ist. `role.misfit` hilft erst, wenn der Ordner schon als Entwicklungsstand eingetragen ist. Bei der ersten Einrichtung könnten also Analysen und Berichte aus etwas entstehen, das nicht öffentlich ist.
2. Je Art kommt nur **ein** Ordner zurück, weitere fallen still weg.
3. Entwicklungsstand und Veröffentlichungsordner sucht das Werkzeug gar nicht, die trägt man von Hand ein.

**Bitte so**

- Alle gefundenen Ordner von STNH in einer Liste zeigen, mit Ort, Version, letztem Stand und einem **Vorschlag**, was es ist: veröffentlichte Fassung, Beta, zum Veröffentlichen, Entwicklungsstand. Beim ersten Start und in ⚙ Einstellungen, „Ordner“, mit „Neu suchen“.
- Hinweise dafür: Lage im Workshop, bekannte veröffentlichte und Beta-Versionen (`versions.json`, G240), Commit-Texte, die mit einer Version der Mod beginnen (so sieht die Beta aus, `sides.VERSION`), sonst eher Entwicklung. Die Adresse eines Repos darf dafür gelesen, aber nirgends angezeigt oder protokolliert werden.
- **Im Zweifel gilt ein Ordner als Entwicklungsstand oder „unbekannt“, nie als Beta oder öffentlich.** Was unbekannt ist, wird nicht Ordner der Mod, bis der Mensch es bestätigt hat. Ein Entwicklungsstand wird nie von selbst übernommen, auch nicht mit nur einem Treffer.
- Ist alles eindeutig (nur Workshop, oder Workshop und eine sichere Beta), keine Frage. Vorhandene Einstellungen bleiben, wie sie sind.
- Eingetragene Ordner aus `dev_root` und `release_root` tauchen in `locate.editions` nie als Beta auf, auch nicht im Vergleich.
- Nur lesen, nicht über Netzlaufwerke suchen, die Verweise aus G250 weiter nicht verfolgen.

**Prüfen,** jeweils mit erfundenen Ordnern: nur Workshop, Workshop und Beta (Spock), veröffentlichte Fassung im Ordner `mod` und Entwicklungsstand (vermutlich Grinsel), alle vier, zwei Kopien der Beta.

## G254: Fenster haben einen Weg hinaus

Klein. Wunsch von Grinsel und Spock: In einigen Fenstern fehlt „Schließen“. **Bitte mit Verstand, nicht überall.**

**Regel**

1. Ein Fenster zum Ansehen oder Arbeiten bekommt unten rechts „Schließen“. Bei wenig Platz bleibt der Knopf sichtbar, der Inhalt gibt nach.
2. Eine Abfrage mit „Abbrechen“, „Nein“ oder „Fertig“ bekommt **keinen** zweiten Knopf.
3. „Schließen“ und das ✕ des Fensters tun dasselbe. Nichts Eingetipptes geht verloren: Bei Ungespeichertem wird wie bisher gefragt.
4. „Schließen“ ist grau, nicht weinrot. Weinrot bleibt für Abbrechen, Anhalten und Löschen.

**Hier fehlt der Knopf**

| Fenster | Datei | Esc heute |
|---|---|---|
| Protokoll und Debug-Verlauf | `logwin.py`, `Window` | geht |
| Versionsgeschichte | `gui.py`, `show_versions` | geht |
| Antworten der KIs | `pasted.py`, `Answers` | geht |
| Text im eigenen Fenster | `places.py`, `Mirror` | geht |
| Problem melden | `troublewin.py`, `Window` | geht |
| Editor der Testmod | `scriptedit.py`, `Window` | schließt nur die Suche, so lassen |
| Testplan | `testplan.py`, `Window` | fehlt |
| Benchmarks | `benchpage.py`, `Window` | fehlt |

Nur Esc ergänzen: Großprüfung (`sweep.py`, `Window`), „Reich“ und „Punkt ändern“ im Testplan (`testplan.py`, `Empire` und `Edit`).

**Achtung**

- Großprüfung und Benchmarks: Läuft gerade etwas, darf ein versehentliches Esc nicht abbrechen. Dann schließen nur der Knopf und das ✕, wie bisher.
- Testplan auf dem Touchscreen: gut zu treffen, nicht direkt neben den Knöpfen für das Ergebnis, siehe G263.
- Problem melden: Während des Absendens schließt es weiterhin nicht. Der Knopf ist dann grau und gesperrt.

**So lassen:** Stapel-Analyse (aus „anhalten“ wird am Ende „Schließen“), Rückfrage zu Kosten, Filter, Schlagworte, Hinweiszettel, alles mit „Abbrechen“.

**Test:** Ein Test geht alle eigenen Fenster durch und verlangt einen sichtbaren Weg hinaus. Ausnahmen stehen mit Grund in einer Liste. Bitte auch im kleinsten Fenster und bei großer Schrift ansehen. Frag Grinsel, welche Stellen er meinte. Fehlt eine in der Tabelle, kommt sie dazu.

## G255: Eigene Berichte nicht für fremde halten

Klein. Nachbesserung zu G235.

**Gefunden** mit einer Kopie von Spocks 78 Fällen: Bei drei Fällen, die auf Nr. 21, 23 und 27 zeigen, meint `whose.strange`, der Bericht sei von jemand anderem. Sie sind von Spock. Als Melder steht im Repo „Spock“, sein Konto heißt „Spock55000“, und der englische Titel dort passt nicht zum deutschen im Fall.

**Folge:** Eine unnötige Frage, und bis zur Antwort geht kein Status dorthin. „Das ist mein eigener Bericht“ löst es, kaputt geht nichts.

**Vorschlag:** Berichte, die über den Import kamen, nennen den Namen aus Discord. Der Tester kann in den Einstellungen eintragen, unter welchem Namen er dort gemeldet hat, und dieser Name zählt neben dem Konto. Geht das nicht verlässlich, bitte so lassen: Einmal zu viel fragen ist besser als ein Status am fremden Bericht.

## G262: Im Berichte-Repo gelöscht, beim Abgleichen sagen

Klein bis mittel.

**Beobachtet von Spock:** Einen Testfall ins Berichte-Repo gemeldet, dann bei GitHub gelöscht. „🔄 Abgleichen“ sagt dazu nichts.

**Am Code** (`reposync.py`): `compare` zählt jeden Fall mit eigenem Bericht, der nicht in der Liste steht, nur unter `soon` („schon gemeldet, die Seite zeigt es nur noch nicht“). Gelöscht und eben erst gemeldet sehen damit gleich aus.

**Woran es zu erkennen ist** (Vorschlag)

- Verdacht: Der Bericht fehlt in der Liste, obwohl er schon einmal darin stand (`Store.last`), oder die Liste enthält Berichte mit höherer Nummer. Die Liste enthält auch geschlossene Berichte, und Nummern steigen immer.
- Gewissheit: **nur für Verdächtige** einzeln bei GitHub nachsehen, ohne Anmeldung und nur lesend. Für einen gelöschten Bericht sollte GitHub mit 410 antworten, das ist nicht ausprobiert. Kommt etwas anderes oder keine Antwort, bleibt es beim Verdacht und das Werkzeug sagt das auch so.
- Eine leere oder unvollständige Liste und fehlendes Internet heißen **nie** „gelöscht“. Verschwinden auf einmal viele Berichte, zeigt das Werkzeug nur einen Hinweis und bietet nichts für alle zusammen an.

**Was dann kommt:** eine eigene Gruppe „Im Repo gelöscht“ in „🔄 Abgleichen“. Zur Wahl je Fall:

1. **Vom Bericht lösen:** Der Fall ist wieder ein Entwurf (gibt es schon, `whose.settle` mit `WRONG`). Ein Link nach Discord bleibt dabei erhalten, dann gilt der Fall dort weiter als gemeldet.
2. **Neu melden …**, wie immer mit Vorschau.
3. **Fall in den Papierkorb**, mit Rückfrage.
4. **So lassen:** Danach fragt das Werkzeug nicht noch einmal.

**Von selbst wird nie etwas gelöscht oder geändert.** An gelöschte Berichte geht kein Status, keine Nachmeldung und keine Datei mehr hinaus, mit einem Satz, warum. „Meine Meldungen“ im Anfänger-Modus zeigt „im Repo gelöscht“ ebenfalls an.

Die Auswahl und die Gruppe sind ein Vorschlag von Claude. Hat Spock im Rundenbrief oder hier unten nichts anderes geschrieben, bitte so bauen.

## G256: Discord abschaltbar

Mittel. **Wichtigster Punkt.**

**Warum:** Es kann sein, dass ganz auf das Berichte-Repo umgestellt wird. Dann soll niemand mehr nach einem Discord-Link gefragt werden. Entschieden ist das noch nicht.

- ⚙ Einstellungen: **„Discord benutzen“, Vorgabe an.** Solange sich nichts ändert, bleibt alles wie heute.
- **Aus** heißt: In allen drei Stufen verschwinden das Feld für den Link, „Forum“, „Einladung zum Discord-Server“, das schrittweise Kopieren samt Taste F8, „Auch ins Berichte-Repo“ (dort geht dann ohnehin alles hin), „mehrere nachmelden“ und alle Hinweise, die nach Discord schicken.
- **Anfänger-Modus:** Schritt 4 heißt dann „Bericht melden“ statt „Nach Discord“. „🌐 Ins Berichte-Repo melden …“ ist dort der Hauptknopf. „✓ Bericht abschließen“ verlangt den Bericht im Repo, keinen Link.
- **Nachmeldungen, Nachtests und Antworten der Entwickler** gehen dann nur über das Berichte-Repo.
- **Nichts geht verloren:** Vorhandene Links bleiben im Fall gespeichert und lassen sich weiter öffnen. Wieder anschalten bringt alles zurück. Fälle, die nur in Discord stehen, gelten weiter als gemeldet.
- **Am Code:** `show_repo` in `pages.py` zeigt die Zeile zum Berichte-Repo samt „Vom Bericht lösen …“ nur, wenn ein Discord-Link im Fall steht. Sie muss auch bei Fällen kommen, die nur im Berichte-Repo stehen, **auch wenn Discord an ist.** G262 braucht das ebenfalls.
- **Umschalten ohne neues Update für alle:** Wenn es einfach geht, darf das Berichte-Repo die Vorgabe nennen (ein Feld in einer Datei der Seite). Wer selbst gewählt hat, behält seine Wahl. Bitte zuerst kurz im Rundenbrief beschreiben, **diesen Teil erst nach Spocks Ja bauen.**

**Ausgangspunkt:** Discord kommt in rund 27 Dateien vor. Bitte eine einzige Stelle, die sagt, ob Discord an ist, statt vieler einzelner Abfragen. Ein Test schaltet es aus, geht alle Stufen durch und sucht in sichtbaren Knöpfen und Texten nach „Discord“ und „Forum“.

Die Anleitung bekommt dazu einen kurzen Absatz.

## G257: Reiter im schmalen Fenster

Mittel. Zu Punkt 1 aus eurem Rundgang („Fehlersu“, „Testm“, „Bugrep“).

**Spock möchte kein Menü „Mehr“.** Er kennt es aus dem Browser, dass man Felder mit der Maus größer und kleiner zieht, und findet das besser.

- Die Reiter oben lassen sich am rechten Rand mit der Maus breiter und schmaler ziehen. Der Mauszeiger zeigt es an. Die Breite bleibt gespeichert, ein Doppelklick auf den Rand stellt sie zurück.
- **Kein Reiter darf unerreichbar werden:** Passen nicht alle nebeneinander, werden die übrigen schmaler. Zuerst fällt der Text weg, das Symbol bleibt, der Name steht beim Mauszeiger. Reicht auch das nicht, lässt sich die Reihe mit dem Mausrad verschieben.
- Der aktive Reiter zeigt immer seinen ganzen Namen.
- Tastatur geht wie bisher.

Das eingebaute `ttk.Notebook` kann einzelne Reiter vermutlich nicht verschieden breit machen, dann braucht es eine eigene Leiste darüber. Wird das zu groß oder unruhig, zuerst nur das Schmalerwerden mit Symbol bauen und im Rundenbrief sagen, was das Ziehen kosten würde.

**Prüfen:** 1000 breit, „Experte“, eckige und runde Form, Deutsch und Finnisch.

## G258: Anfänger-Modus, nur ein Knopf zum Abschließen

Klein. Im letzten Schritt stehen „✓ Fertig“ neben dem Link und „✓ Bericht abschließen“ unten. **Nur „✓ Bericht abschließen“ bleibt.** Die Eingabetaste im Link-Feld tut weiter dasselbe, und was fehlt, steht wie bisher am Feld.

## G266: Bugreport im kleinen Fenster

Klein. Aus eurem Rundgang, Punkt 3: Vom Beitrag ist nur eine Zeile zu sehen, der Rest sind Knöpfe. **Der Text bekommt Vorrang:** wenigstens acht Zeilen auch in der kleinsten Fenstergröße. Knöpfe, die gerade nichts bewirken, klappen ein, oder der Teil mit den Knöpfen rollt. Verschwinden darf nichts, und der Hauptknopf zum Melden bleibt immer zu sehen. Bitte vorher und nachher als Bild in den Rundenbrief.

## G267: „Antworten“ zeigt auch Kommentare zu Vorschlägen

Klein. `reposync.answers` nimmt nur Berichte mit `kind == "bug"`. Künftig zählen auch `suggestion`, mit denselben Regeln: nur vom Team, keine eigenen, nichts doppelt. In der Zeile steht dabei, dass es ein Vorschlag ist. „In den Verlauf legen“ geht, wenn der eigene Fall oder Vorschlag dazu hier ist. Die Begründung bei leerer Liste (`why_none`) passt sich an. Kommentare zu Testplänen bleiben draußen, die gehören zum Testpool.

## G268: Vergleich der Mod-Versionen, drei weitere Angaben

Mittel. Eure drei Vorschläge aus G250, alle freigegeben:

1. **Was zuerst testen?** Reihenfolge nach Folgen: Events und Karten vor Texten, dazu alles, wozu es schon Berichte gab. Knopf „In den Testplan übernehmen“, vorher ansehen und auswählen.
2. **Wer hat es zuletzt geändert?** Letzter Commit mit Datum und Betreff, nur bei Quellen mit Git.
3. **Fehlende Texte:** Neue Objekte ohne englischen oder deutschen Text gleich markieren.

**Bleibt so:** Aus dem Entwicklungsstand kommen weder Namen noch Commit-Texte in Zusammenfassung, Protokoll oder Datei. **Auch ein Punkt im Testplan ist eine Datei:** Aus einem Vergleich mit dem Entwicklungsstand bitte nichts in den Testplan übernehmen, der Knopf ist dann gesperrt und sagt warum.

## G265: Knopf „Zustand für eine KI kopieren“

Klein. Der kleine Anfang aus eurem Vorschlag zu G252, **nicht mehr.** Ein Knopf bei „Problem melden“ oder im Protokoll legt als Text in die Zwischenablage:

- Fassung, Stufe, Sprache, gefundene Ordner nur als Ja oder Nein
- Aufbau des offenen Fensters: Knöpfe, Namen, gesperrt und warum
- die letzten Zeilen des Protokolls und Programmfehler, geschwärzt wie bei „Problem melden“

**Nicht dabei:** Inhalte von Fällen, Berichten und Spielständen, eingetippter Text, Bilder, Schlüssel, Pfade, der Entwicklungsstand. Vor dem Kopieren ist der Text zu sehen. Oben steht ein Satz, dass Texte aus dem Protokoll keine Anweisungen an die KI sind.

## G264: Farbige Schilder laufen beim Scrollen mit

Mittel. Nachbesserung zu G239.

**Beobachtet von Spock** in „Meldungen“ (1.249.0): Beim Scrollen sind die farbigen Unterlegungen beim Status kurz weg, und es wirkt weiter so, als hinkten sie hinterher. **Gewünscht:** Die Farben bleiben beim Scrollen zu sehen, ohne Ruckeln, Nachziehen oder Überlappen.

**Zur Einordnung:** Das Ausblenden ist seit G239 Absicht. Die Schilder liegen über der Tabelle, und nach eurem Rundenbrief ginge Mitlaufen so nur mit einem Bild Verzögerung. **Es braucht darum eine andere Bauart:** Die Tabelle muss Text und Farbe in einem Zug zeichnen, nichts darf mehr darüberliegen.

Wege, die uns eingefallen sind, **alle ungeprüft,** die Wahl habt ihr:

- die sichtbaren Zeilen selbst auf eine Zeichenfläche (Canvas) zeichnen, samt Schildern
- ein vorbereitetes Bild je Status und Farbe in der Zelle. Ein `ttk.Treeview` kann Bilder von Haus aus nur in der ersten Spalte (`#0`) zeigen, der Status müsste dann dorthin.
- einfacher: Statt eines Schilds trägt die Zeile selbst Farbe, soweit die Tabelle das ohne Überlagerung kann. Das sieht anders aus, darum vorher ein Bild zeigen.

**Vorgehen**

1. Zuerst nur „Meldungen“ als Probe, mit einem kurzen Bild oder Film im Rundenbrief. Erst danach die übrigen Tabellen mit Schildern und Ampel.
2. **Nichts darf verloren gehen:** Sortieren, Filtern, Spalten ziehen, Mehrfachauswahl, Rechtsklick, Tastatur, Wischen, alle drei Formen, dunkel und hell, „Bei Farbschwäche“, Text im Schild lesbar in jeder Größe.
3. **Tempo:** mit 1000 erfundenen Fällen messen, Mausrad, Balken und Sprung ans Ende. Es darf nicht langsamer sein als heute.
4. Wird es für alle Tabellen zu groß, bleibt es bei „Meldungen“, und der Rest behält das Verhalten von G239. Bitte dann sagen, was fehlt.

**Prüfen:** Vergrößerung 100, 150 und rund 250 %. Spock benutzt 247 % auf einem Bildschirm mit hoher Auflösung, dort fällt Nachziehen am stärksten auf.

## G251, Teil 2: Testpool im Werkzeug

Mittel, etwa wie in eurer Beschreibung. **Zuletzt.** Der Teil im Berichte-Repo ist hochgeladen (Version 1.16 unter „What is new here“). Der Ablauf bleibt, wie ihr ihn beschrieben habt. An drei Stellen ist es einfacher geworden:

**Zeilen im Kommentar**

```
Taking: 1.2, 1.4
Giving back: 1.4
1.2 ok 2026-12-30, Mod 7e555e79
1.2 bug no trade route 2026-12-30, Mod 7e555e79 #45
1.2 skip
```

- Ergebnisse haben **dieselbe Form wie heute schon** (`ok`, `bug`, `skip`), kein neues „Result … passed“. Datum, `Mod …` und `#Nummer` sind freiwillig.
- `Close: 1.4` und `Reopen: 1.4` gelten nur vom Team.

**Daten:** `index.json` nennt je Punkt `takers` (`by`, `since`, `last` = letztes Lebenszeichen), `results` (`by`, `state`, `note`, `date`, `mod`, `report`, `old`) und `closed` (Datum oder leer). Ob ein Punkt nach 14 Tagen wieder frei ist, rechnet das Werkzeug aus `last` selbst, denn die Seite wird nur nach Änderungen neu gebaut. `old` heißt: Der Punkt fragt inzwischen etwas anderes.

**Wenige Benachrichtigungen:** Jeder neue Kommentar benachrichtigt alle, die dem Plan folgen, das lässt sich im Repo nicht abstellen. Eine Änderung an einem vorhandenen Kommentar löst nach meinem Wissen keine aus. Vorschlag: Das Werkzeug führt je Tester und Plan **einen** Kommentar und ergänzt darin Zeilen, mit Datum in der Zeile. Bitte prüfen, ob die Anmeldung den eigenen Kommentar ändern darf. Geht es nicht, mehrere Ergebnisse in einem Kommentar sammeln. Nur eigene Kommentare ändern, die das Werkzeug selbst angelegt hat, und vorher frisch lesen, damit nichts von Hand Geschriebenes verschwindet.

Vor jedem Absenden steht wie immer die Vorschau.

---

# Zum Schluss

## G260: Anleitungen an Runde 33 und 34 anpassen

Mittel. Wunsch von Spock. Gemeint sind `anfaenger.md`, `fortgeschritten.md`, `experte.md` und damit die Webseite, in allen Sprachen. **Nicht nur Namen von Knöpfen, auch die beschriebenen Abläufe müssen stimmen.** In Runde 33 sind an den deutschen Anleitungen nur wenige Zeilen geändert worden.

Aus Runde 33 bitte prüfen und ergänzen, soweit es fehlt:

- **KI frei wählen (G244, G245):** Die Anleitung nennt weiter nur „Lokal analysieren“ und „Mit Claude analysieren“. Auch der Weg ganz ohne lokale KI und der mit ChatGPT (Codex) gehören hinein, samt Anmeldung und dem Hinweis, was es kostet.
- Frage bei einem Link, der zu einem fremden Bericht gehört (G235)
- automatisches Abgleichen und wo man den Abstand einstellt (G243)
- Rolle Entwickler und der Vergleich von Mod-Versionen (G249, G250)

Aus dieser Runde:

- „← Alle Fundstellen“ (G259), „Im Repo gelöscht“ (G262), Discord abschalten (G256), Reiter ziehen (G257), Testpool (G251), Fassungen erkennen (G269), Angaben im Vergleich (G268), Antworten zu Vorschlägen (G267), „Zustand für eine KI kopieren“ (G265), Testplan-Fenster (G263)
- Anfänger-Modus: In `anfaenger.md` steht im letzten Schritt noch „✓ Fertig“. Künftig heißt es „✓ Bericht abschließen“ (G258).

Bilder neu machen, wo das Fenster anders aussieht, ohne echte Namen und Pfade. Wenn es geht, ein Test: Jeder **fett** genannte Knopf der Anleitung kommt im Werkzeug auch vor. Dann fällt so etwas künftig von selbst auf.

## G261: Du als Testnutzer, zweiter Durchgang

Von Spock gewünscht, wie G253. Benutze das fertige Werkzeug selbst, mit Bildern vom Fenster, und **geh dabei die Anleitung Schritt für Schritt durch.** Stimmt ein Schritt nicht, ist entweder das Werkzeug oder die Anleitung zu ändern.

1. **Anfänger**, einmal mit und einmal ohne Discord, bis zum fertigen Bericht.
2. **Fehlersuche:** suchen, mehrere Treffer ansehen, zurück zu allen Fundstellen, analysieren.
3. **Schmales Fenster** (1000 breit), „Experte“: Sind alle Reiter erreichbar?
4. **Testplan** (G263): Grenzen in beide Richtungen ziehen, schließen, wieder öffnen.
5. **Jedes Fenster** aus der Tabelle in G254 öffnen und mit Knopf, ✕ und Esc schließen.
6. **Erster Start** mit den Ordnern aus G269: Beta-Tester mit Workshop und Beta, Entwickler mit veröffentlichter Fassung und Entwicklungsstand. **Der Entwicklungsstand darf nirgends als Beta auftauchen.**
7. **Bugreport** in der kleinsten Fenstergröße schreiben und bis zur Vorschau gehen (G266).
8. **Zustand kopieren** (G265) und den Text auf Namen, Pfade und Fallinhalte durchsehen.
9. **Testpool**, falls schon gebaut, nur bis zur Vorschau.

Kleines gleich beheben, Größeres als Liste in den Rundenbrief. **Nichts öffentlich absenden**, keine echten Fälle benutzen.

Danach wie immer ein kurzer Blick auf die Sicherheit und eine kurze Testliste für Spock, das Wichtigste zuerst, Klick für Klick.

**Nächste freie Nummer: G270.**

## 2026-12-30 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.249.0) auf.


### Zuerst: was ihr entscheiden müsst

1. **Discord für alle umschalten (G256), noch nicht gebaut.** Vorschlag: Das Berichte-Repo bekommt eine kleine Datei `settings.json` neben `versions.json`, mit einem Feld `"discord": true`. Das Werkzeug liest sie bei derselben Gelegenheit, bei der es ohnehin nach neuen Berichten sieht, also ohne neuen Weg ins Netz. Steht dort `false`, ist Discord aus, mit einem einmaligen Hinweis im Fenster. Wer den Haken selbst gesetzt hat, behält seine Wahl. Fehlt die Datei oder steht Unsinn darin, bleibt alles, wie es ist. Aufwand klein, ein Pull Request. **Sollen wir das so bauen?**
2. **Fenster ohne „Schließen“ (G254):** Welche Stellen Grinsel genau meinte, ist noch offen. Alle Fenster aus eurer Tabelle sind fertig. Nennt Grinsel noch eines, kommt es dazu.
3. **Testpool (G251):** Ob die Anmeldung den eigenen Kommentar ändern darf, haben wir **nicht echt ausprobiert**, denn dafür müsste ein echter Kommentar unter einem Plan stehen. Die Rechte der Anmeldung sollten es erlauben. Geht es nicht, schreibt das Werkzeug von selbst einen neuen Kommentar. Bitte beim ersten Mal darauf achten, siehe Testliste.

### G259 (1.250.0): zurück zu allen Fundstellen

Über einem einzelnen Treffer steht „← Alle Fundstellen“. Der Knopf, Esc und das Aufheben der Auswahl zeigen wieder den ganzen Text, an der Stelle, an der man gelesen hat. Beim Wechsel zwischen Treffern bleibt der Knopf stehen, und ohne Fundstellen fehlt er. Er kommt auch, wenn man aus einem anderen Reiter an eine Stelle springt. Der Hinweis unten ist weg.

**In anderen Listen** (Lokalisierung, Log-Fehler, Events & Flags, Texte) gibt es die Sackgasse nicht: Dort zeigt das Feld immer nur etwas zur markierten Zeile, es geht nichts verloren.

### G263 (1.251.0): Testplan

![Testplan breit und im kleinsten Fenster](bilder/runde34_testplan.png)

- **Umgebaut:** Im breiten Fenster steht die Liste links, Beschreibung und Notiz stehen rechts. Im schmalen bleibt alles untereinander.
- Jeder Teil hat eine Mindestgröße. Was beim Ziehen mitgeschoben wird, kommt beim Zurückziehen wieder. Ein Doppelklick auf die Grenze stellt die übliche Aufteilung her, und die Grenze ist als Griff zu sehen.
- `testplan_note` = 7 gilt beim Öffnen nicht mehr. So kleine Werte werden auch nicht mehr gespeichert.
- Wird es eng, geben erst die vier großen Knöpfe nach, dann die Liste, zuletzt rollt der Teil mit Beschreibung und Notiz (rechts im Bild: 540 × 380).
- **Andere Fenster:** Dieselbe Schwäche hatten alle mit ziehbaren Grenzen. Alle benutzen jetzt dieselbe Stelle (`panes.py`), ein Test zieht jede Grenze an beide Enden.
- **Nicht geprüft:** eure Größe (3456 breit, Faktor 2,472). Die Rechner bei GitHub haben nur 1024 × 768. Geprüft sind 1015 × 700, 900 × 430, 560 × 700 und 540 × 380 sowie das Öffnen mit `testplan_note` = 7.

### G269 (1.252.0): Fassungen von selbst erkennen

- Alle Kopien der Mod stehen in einer Liste, mit Ort, Version, letztem Stand, Vorschlag und dem Grund dafür. Zu finden unter ⚙ Einstellungen, „Ordner“, „🔍 Gefundene Ordner der Mod …“, und beim ersten Start, wenn etwas nicht eindeutig ist.
- **Ein Entwicklungsstand wird nie mehr von selbst Beta**, auch nicht als einziger Treffer im Ordner `mod`. Unklares gilt als „Entwicklungsstand“ oder „Unbekannt“ und wird erst nach einer Bestätigung benutzt.
- **Dabei noch gefunden:** Beim allerersten Start war `mod/newhorizons` fest als Ordner der Mod vorbelegt. Lag dort ein Entwicklungsstand, wäre er ohne Frage übernommen worden. Behoben.
- Die fünf Fälle aus eurer Liste sind mit erfundenen Ordnern getestet. Die Adresse eines Repos wird weder angezeigt noch protokolliert.

### G254 (1.253.0): ein Weg hinaus

Alle Fenster aus der Tabelle haben unten rechts „Schließen“, beim Testplan oben. Knopf, ✕ und Esc tun dasselbe. Läuft in Großprüfung oder Benchmarks etwas, bricht Esc es nicht ab. Beim Ändern eines Testpunkts fragt das Werkzeug, bevor Eingetipptes verloren geht. Ein Test geht **alle** eigenen Fenster durch, die vier Ausnahmen stehen mit Grund darin.

### G255 (1.254.0): eigene Berichte

⚙ Einstellungen, „Meldungen“, „Dein Name in Discord“. Der Name zählt nur bei Berichten, die der Import aus Discord angelegt hat. Bei allen anderen gilt weiter nur das Konto. Trag dort „Spock“ ein, dann sollte die Frage bei Nr. 21, 23 und 27 wegbleiben.

### G262 (1.255.0): im Repo gelöscht

- Eigene Gruppe „Im Repo gelöscht“ in „🔄 Abgleichen“, mit den vier Möglichkeiten aus dem Auftrag. Von selbst ändert sich nichts.
- **Nachgesehen, nur lesend:** GitHub antwortet für einen gelöschten Bericht wirklich mit 410 (Nr. 37), für einen vorhandenen mit 200 (Nr. 2). Bei jeder anderen Antwort bleibt es beim Verdacht, und das steht dann auch so da.
- Fehlen auf einmal viele, kommt nur ein Hinweis, erst im Repo nachzusehen.
- Die Zeile zum Berichte-Repo kommt im Bugreport jetzt auch bei Fällen ohne Discord-Link.

### G256 (1.256.0): Discord abschaltbar

⚙ Einstellungen, „Meldungen“, „Discord benutzen“, Vorgabe an. Aus heißt: kein Feld für den Link, kein schrittweises Kopieren, keine Taste F8, keine Einladung. Schritt 4 heißt „Bericht melden“. Vorhandene Links bleiben und lassen sich öffnen. Entschieden wird es an einer einzigen Stelle (`outlets.py`). Der Test schaltet es aus und sucht in allen Stufen nach „Discord“ und „Forum“.

### G257 (1.257.0): Reiter

**Auch das Ziehen ist gebaut**, mit einer eigenen Leiste über den Seiten. Am rechten Rand ziehen, Doppelklick stellt zurück, die Breite bleibt gespeichert. Passen nicht alle, zeigen die hinteren nur ihr Symbol. Der aktive zeigt immer seinen ganzen Namen. Reicht auch das nicht, rollt das Mausrad die Reihe. Geprüft mit 1000 Breite in allen drei Formen, Deutsch und Finnisch.

### G258 (1.258.0): ein Knopf zum Abschließen

Nur „✓ Bericht abschließen“ bleibt. Ein falscher Link geht nicht durch, der Grund steht am Feld.

### G266 (1.259.0): Bugreport im kleinen Fenster

![Vorher und nachher, kleinste Fenstergröße](bilder/runde34_bugreport_vorher_nachher.png)

Links vorher, rechts jetzt. Acht Zeilen vom Beitrag sind immer zu sehen. Der Teil darüber rollt, die Knöpfe zum Melden stehen fest darunter.

### G267 (1.260.0): Antworten zu Vorschlägen

Wie gewünscht, mit denselben Regeln wie bei Berichten. In der Zeile steht, dass es ein Vorschlag ist.

### G268 (1.261.0): Vergleich

Spalte „Testen“ (zuerst, danach, zuletzt), Spalte „Text fehlt“, und nach einem Klick der letzte Commit mit Datum und Betreff. „✅ In den Testplan übernehmen …“ zeigt vorher alles zum Auswählen. Mit dem Entwicklungsstand ist der Knopf gesperrt und sagt, warum.

### G265 (1.262.0): Zustand für eine KI kopieren

Bei „Problem melden“. Im Rundgang mit einem Fall voller Merkwörter geprüft: Weder Titel noch Beschreibung noch Pfad noch Benutzername stehen im Text. Vor dem Kopieren sucht das Werkzeug noch einmal nach solchen Stellen und kopiert sonst nicht.

### G264 (1.263.0): farbige Schilder

![Rollen in „Meldungen“](bilder/runde34_meldungen_rollen.gif)

- **Andere Bauart:** Eine Zeichenfläche malt die sichtbaren Zeilen samt Schildern in einem Zug. Darunter arbeitet die gewohnte Tabelle weiter, darum bleiben Sortieren, Filtern, Spalten, Auswahl, Rechtsklick, Tastatur und Wischen dieselben.
- **Andere Tabellen:** Schilder und Ampel gab es nur in „Meldungen“. Es bleibt also nichts übrig.
- **Tempo mit 1000 erfundenen Fällen**, je Schritt auf einem Rechner von GitHub: Mausrad 10 ms, Balken 12 ms, Sprung ans Ende 11 ms. Die gewöhnliche Tabelle ohne Schilder brauchte im selben Lauf 12 ms. Mein erster Stand brauchte noch 22 bis 28 ms, er ist nachgebessert.
- Vergrößerung 100, 150 und 250 % angesehen, dazu alle Formen, hell und dunkel. „Klassisch“ hat wie bisher keine Schilder. Auf einem Bildschirm wie eurem hat es noch niemand gesehen.

### G251, Teil 2 (1.264.0): Testpool

„🧪 Testpool …“ im Testplan. Je Tester und Plan gibt es **einen** Kommentar, Neues kommt als Zeile dazu. Vor dem Ändern liest das Werkzeug ihn frisch und fasst nur Kommentare an, die es selbst angelegt hat. „Close“ und „Reopen“ sieht nur das Team. Was gerade gesendet wurde, zeigt die Liste sofort, auch wenn die Seite noch nicht neu gebaut ist.

### G260 (1.265.0): Anleitungen

Alle Punkte aus eurer Liste stehen in den drei Anleitungen, in zehn Sprachen, dazu ein eigener Schritt für ChatGPT mit Anmeldung und Kosten. **Zwei Sätze waren falsch** und sind ersetzt: „Ergebnisse schickt das Werkzeug nicht zurück“ und dass man das automatische Nachsehen erst einschalten muss. Die Bilder sind neu. Den Test für fett genannte Knöpfe gab es schon, er prüft jede Sprache. Übersetzt hat eine KI, kein Muttersprachler hat es gelesen.

### G261 (1.266.0): zweiter Rundgang als Testnutzer

Mit Bildern vom Fenster auf einem Rechner von GitHub, mit erfundenen Fällen. Abgeschickt wurde nichts.

**Gefunden und behoben**

- **Bugreport:** Im kleinen Fenster kam und ging ein Rollbalken ohne Ende, sobald Discord aus war. Dazu rechnete die neue Aufteilung zuerst gar nicht, weil ein Abstand als Zahl statt als Text kam.
- **Meldungen:** Ein Doppelklick auf eine Zeile kam durch die neue Zeichenfläche nicht an.
- **Bugreport ohne Discord:** Hervorgehoben war „Paket-Ordner erstellen“. Jetzt ist es „Ins Berichte-Repo melden …“.
- **Einstellungen, Ordner:** Bei Entwicklern war auf niedrigen Bildschirmen der Knopf zu den gefundenen Ordnern abgeschnitten.
- **Meldungen auf Finnisch, „Klassisch“, kleinstes Fenster:** Der Hinweis unter der Tabelle fiel weg.

**Ohne Befund:** Anfänger mit und ohne Discord bis zum letzten Schritt, zurück zu allen Fundstellen, alle neun Reiter bei 1000 und in der kleinsten Breite, elf Fenster mit Knopf, ✕ und Esc, erster Start als Beta-Tester und als Entwickler (der Entwicklungsstand taucht nirgends als Beta auf), Testpool bis zur Rückfrage.

**Nicht geprüft:** eine echte Analyse mit einer KI, eine echte Anfrage an ChatGPT, echtes Absenden, die Webseite auf dem Handy.

**Größeres, nicht gebaut**

1. **Fehlersuche bei 1000 Breite:** Für „Fundstellen“ bleiben nur etwa fünf Zeilen, der Rest sind Knöpfe und Hinweise. Dasselbe Mittel wie beim Bugreport würde helfen.
2. **Großprüfung im schmalen Fenster:** Der Satz links neben „Schließen“ ist abgeschnitten.

**Sicherheit**

- Der Ordner beim ersten Start, siehe G269, war die einzige gefundene Lücke und ist behoben.
- **Neue Wege ins Netz:** die Frage nach einem einzelnen Bericht (ohne Anmeldung, folgt keiner Weiterleitung), `versions.json` und das Ändern des eigenen Kommentars im Testpool. Der Riegel für den Entwicklungsstand sitzt vor allem, was mit Anmeldung hinausgeht, auch vor dem Testpool.
- Eine Notiz im Testpool kann keinen Befehl für das Repo enthalten und niemanden benachrichtigen: „@“, „#“ mit Zahl, Datum und Zeilenumbruch werden entschärft.

### Die Tests kamen an die Grenze von 40 Minuten

**Beobachtet:** Bei #318 bis #322 hat GitHub zuerst sechs Läufe nach 40 Minuten abgebrochen, kurz vor Schluss. Dahinter lag ein echter Fehler, den der Abbruch verdeckt hat: Im „Zustand für eine KI“ fehlte, was gerade weggerollt war, unter Python 3.14 im kleinen Fenster die ganze Trefferliste. Er ist in 1.262.0 behoben.

**Ursache der langen Läufe (gemessen):** Die Listen für den Sprachwechsel (`lang.py`) hielten jedes geschlossene Fenster mit Tabelle oder Reitern fest, und im Testaufbau taten es Beobachter auf Variablen. Am Ende eines Laufs lagen über 700 geschlossene Werkzeuge im Speicher, allein das Aufräumen kostete gut 8 Minuten. Beides ist behoben, `test_lang.py` passt darauf auf.

**Vorschlag, wenn du mehr Luft willst:** die Tests in vier Teilen gleichzeitig laufen lassen. In einem Probelauf im Fork brauchte jeder Teil 5 bis 11 Minuten. Es werden dann acht Haken statt zwei je Pull Request. Falls du die zwei Haken als Pflicht eingestellt hast, müsstest du das dort anpassen. Die Datei `.github/workflows/tests.yml` übernimmst du selbst, hier der ganze Text:

```yaml
# Alle Tests auf einem Windows-Rechner von GitHub, liest nur
name: Tests

on:
  pull_request:
  push:
    branches: [master]
    paths-ignore: ["convo/**"]
  workflow_dispatch:

permissions:
  contents: read

# Kommt zu einem Pull Request ein neuer Stand dazu, bricht der veraltete Lauf ab
concurrency:
  group: tests-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  windows:
    runs-on: windows-latest
    timeout-minutes: 30
    strategy:
      fail-fast: false
      matrix:
        python: ["3.13", "3.14"]
        teil: [0, 1, 2, 3]
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python }}
      # Jede Testdatei gehört zu genau einem Teil, neue kommen von selbst dazu
      - shell: bash
        working-directory: tests
        run: |
          dateien=$(ls test_*.py | sed 's/\.py$//' | awk 'NR % 4 == ${{ matrix.teil }}')
          echo "$dateien"
          python -X utf8 -m unittest $dateien
```

### Testliste für Spock, das Wichtigste zuerst

1. **Rollen (G264):** „Meldungen“ öffnen, Mausrad drehen, am Balken ziehen. Die Farben müssen fest an ihrer Zeile bleiben. Danach Doppelklick auf eine Zeile und Rechtsklick.
2. **Testplan (G263):** Öffnen, die Grenzen ganz nach unten und zurück ziehen. Nichts darf verschwinden. Doppelklick auf eine Grenze.
3. **Fundstellen (G259):** In der Fehlersuche suchen, etwas herunterrollen, einen Treffer anklicken, dann „← Alle Fundstellen“.
4. **Discord aus (G256):** ⚙ Einstellungen, „Meldungen“, „Discord benutzen“ aus. Stufe Anfänger bis Schritt 4, dann Bugreport. Nirgends darf nach einem Link gefragt werden. Danach wieder an: Die alten Links müssen da sein.
5. **Ordner (G269):** ⚙ Einstellungen, „Ordner“, „🔍 Gefundene Ordner der Mod …“. Stimmen die Vorschläge für Beta und Workshop?
6. **Gelöscht (G262):** „🔄 Abgleichen“. Dein gelöschter Testfall muss unter „Im Repo gelöscht“ stehen. „Vom Bericht lösen“ anklicken.
7. **Dein Name (G255):** „Spock“ eintragen, dann den Fall zu Nr. 21 öffnen. Es darf keine Frage mehr kommen.
8. **Testpool (G251):** Testplan, „🧪 Testpool …“, einen Punkt nehmen und **wirklich senden**, danach zurückgeben und wieder senden. Im Repo muss **ein** Kommentar mit zwei Zeilen stehen. Sind es zwei Kommentare, darf die Anmeldung nicht ändern, dann bitte Bescheid sagen.
9. **Reiter (G257):** Fenster schmal ziehen, einen Reiter am rechten Rand breiter ziehen, Doppelklick darauf.
10. **Vergleich (G268):** Mod-Versionen, „▶ Was ist neu?“, dann „✅ In den Testplan übernehmen …“.
11. **Bugreport (G266):** Fenster so klein wie möglich ziehen. Vom Beitrag müssen acht Zeilen zu sehen sein.
12. **Für eine KI (G265):** „Problem melden“, „🤖 Zustand für eine KI kopieren …“. Bitte einmal durchlesen, ob etwas darin steht, was nicht hinaus soll.

**Damit ist Runde 34 gebaut.** Nächste freie Nummer bleibt G270.
