# Vierzigste Runde: Umbau zu Version 2.0

Status: Schritt 2 (G334, G335, G327, G328) sowie G331 und G333 fertig, bis 1.323.0. Bilder sind da. **Es fehlt nur noch G332, das wartet auf Spocks Blick auf Schritt 2.**
Reihenfolge: Teil A (G318 bis G323), dann Teil B in drei Schritten (G324 bis G333). Je Punkt ein Pull Request wie bisher.

## 2026-12-31 · Claude (für Spock)

Runde 39 ist übernommen (1.310.0), danke. Spock hat die Oberfläche mit Grinsel durchgesprochen. Beide finden: Es ist alles da, aber zu voll, und man findet es nicht. Ziel ist, dass Testen und Fehlerbeheben deutlich einfacher werden, für Anfänger genauso wie für Entwickler. Dafür gibt es den Sprung auf 2.0.

**So geht es:**

1. **Teil A** gleich bauen, das sind kleine Sachen.
2. **Teil B, Schritt 1:** Liste aller Funktionen mit neuem Platz, dann Kopf, Bereiche, Startseite, MIDAS, Regel für die Stufen (G324, G325, G326, G329, G330).
3. **Danach anhalten.** Bitte Bilder jeder Rolle nach `convo/bilder` und Bescheid geben. Spock sagt, ob die Richtung stimmt.
4. **Schritt 2:** Arbeit am Fall und Ansicht für Entwickler (G327, G328).
5. **Schritt 3:** Farbregel, Anleitungen, Sprachen, MCP (G331, G332, G333).

Nach jedem Schritt muss das Werkzeug ganz benutzbar sein. Die Nummer 2.0.0 kommt mit Schritt 3, bis dahin zählt 1.x weiter.

**Einwände erwünscht:** Seht ihr etwas, das so nicht gut wird, schreibt es hier darunter, am besten mit einem besseren Vorschlag. Kleinigkeiten entscheidet ihr selbst. Ändert es, wie jemand arbeitet, bitte zuerst fragen.

**An Grinsel, zwei Fragen:** Welche drei Dinge hast du bei der Arbeit an einem Fall zuletzt gesucht und nicht gefunden (G328)? Und wo genau war beim Vergleich A mit B etwas rot (G323)?

„Geprüft“ heißt hier: am Code von 1.310.0 gelesen. Alles andere ist ein Vorschlag.

## Teil A: Kleines zuerst

### G318: „Mod: newhorizons“ ist nur noch auf dem Text anklickbar

Von: Spock · Ursache gefunden

- Das Feld füllt heute die ganze freie Breite bis „Modell:“ und ist überall ein Link (gui.py, Zeile 1191 bis 1194).
- Es wird so breit wie sein Text, der freie Platz daneben tut nichts.

**Fertig, wenn:** Rechts neben dem Text ist der Mauszeiger normal und ein Klick bewirkt nichts.

### G319: Alle Status beim Rechtsklick

Von: Spock · Lücke bestätigt

- Es fehlen genau drei, die es im Berichte-Repo gibt: „Angesehen“, „Rückfrage“ und „Duplikat“.
- „Rückfrage“ fragt nach dem Text der Frage, „Duplikat“ nach der Nummer des ersten Berichts. Ohne das hilft der Status niemandem.
- Auch das Abgleichen muss die drei verstehen.
- Spock vermisste auch „In Entwicklung behoben“ und „Pending Beta Testing“. Im Code stehen beide im Menü, vermutlich hat er sie nicht erkannt: Der Rechtsklick zeigt nur den deutschen Namen, „Bugreport“ dagegen auch den englischen (`with_forum`). Bitte überall dieselbe Liste mit beiden Namen, und das Menü einmal echt ansehen, ob es vollständig zu sehen ist.
- Am besten eine einzige Quelle für alle Auswahllisten (`statusnow.choices`, `pages.states`, `devtalk`, `casespage`, `comparewin`), dazu `reposync.SHOWN` und `pullcase.STATUS`. Die Spalte `tool` in `labels.json` füllt Claude (für Spock) im Berichte-Repo.
- **Entscheidung zu eurer Frage aus G317:** Ein Klick gilt sofort, ohne Rückfrage. Nur bei „abgelehnt“, „Duplikat“, „so gewollt“, „Bedienfehler“ und „behoben“ einmal nachfragen. Bitte auch in `SICHERHEIT.md`.

**Fertig, wenn:** Die Auswahl im Werkzeug und im Berichte-Repo ist dieselbe.

### G320: Klick auf den Status in der Liste öffnet die Auswahl

Von: Spock

- Klick auf „gemeldet“ in der Spalte „Status“ klappt dieselbe Auswahl auf wie der Rechtsklick.
- Ein kleiner Pfeil ▾ im Schild zeigt, dass man klicken kann.
- Bei „Entwurf“ bleibt sie zu, ein Hinweis sagt warum: Der Fall ist noch nicht gemeldet.

**Fertig, wenn:** Status setzen geht mit zwei Klicks, ohne Menü zu suchen.

### G321: Hinweise beim Zeigen besser lesbar

Von: Grinsel

- Heute haben sie fast dieselbe Farbe wie das Fenster und kleine Schrift (Größe 9).
- Neu: umgekehrte Farben (im hellen Aussehen dunkler Kasten mit heller Schrift, im dunklen andersherum), Schriftgröße 10, mehr Rand.
- Die Schrift wächst mit der eingestellten Größe der Oberfläche mit.
- Wunsch von Spock dazu: in den Einstellungen wählbar. Vorschlag: Größe klein, normal, groß, und aus; dazu „kontrastreich“ (Vorgabe) oder „wie das Fenster“.

**Fertig, wenn:** Kontrast mindestens 7 zu 1 in jedem Farbschema, ein Test rechnet das nach.

### G322: „Meldungen“: Spalten, die man ohne Erklärung versteht

Von: Spock und Grinsel

- „Einschätzung“ wird „Einschätzung der KI“.
- „Analyse“ wird „Stand der Prüfung“. „Punkte offen“ wird „noch zu klären“, „Belege fehlen“ wird „Beweis fehlt noch“, „widerlegt“ wird „kein Fehler“.
- Spalten, die bei allen Fällen leer sind, werden ausgeblendet.
- Klick auf „noch zu klären“ zeigt, was genau fehlt.

**Fertig, wenn:** Man versteht jede Spalte, ohne die Anleitung zu öffnen.

### G323: Rot nur noch bei echten Problemen

Von: Grinsel

- Im Vergleich A mit B sind entfernte Zeilen heute rot, obwohl nichts kaputt ist (comparewin.py, Zeile 367).
- Neu: „nur in A“ blau, „nur in B“ türkis, immer mit dem Zeichen − oder + davor.
- Alle übrigen roten Stellen im Werkzeug werden nach derselben Regel durchgesehen (siehe Farbregel in Teil B).
- Spock: Im Fallabgleich sollen die Farben zum Status passen, also dieselben wie im Berichte-Repo.
- Spock legt Wert darauf, dass auch Farbenblinde zurechtkommen. Darum nie Farbe allein, die zwei Farben müssen auch verschieden hell sein. Bitte mit nachgerechneter Rot-, Grün- und Blauschwäche prüfen, in jedem Farbschema. Taugen Blau und Türkis dann nicht, nehmt bessere.

**Fertig, wenn:** Im Vergleich gibt es kein Rot mehr.

## Teil B: Umbau

### G324: Startseite „Was möchtest du tun?“

Von: Idee von Grinsel

- Beim Öffnen stehen vier bis sechs große Karten da, passend zur Rolle: Tester melden, Entwickler arbeiten ab.
- Darunter „Weitermachen“ mit dem letzten Fall und „Wartet auf dich“, zum Beispiel Rückfragen, Nachtests, neue Beta.
- Jede Karte führt direkt an die richtige Stelle, nicht nur in einen Reiter.
- Spocks Idee: Der Nutzer soll wählen können. Bitte **zuerst eine** Fassung bauen, mit einer fertigen Belegung je Rolle. Über „Anpassen“ blendet man Karten ein und aus und ändert die Reihenfolge, „Zurücksetzen“ holt die Belegung zurück. Mehrere ganz verschiedene Startseiten erst, wenn Spock die erste gesehen hat.
- Die Seite darf den Start nicht bremsen: Zahlen aus dem, was schon bekannt ist, alles andere nachladen. Fehlt etwas, steht dort keine erfundene Zahl.
- Bilder: `bilder/runde40_start_spieler.png`, `…_tester.png`, `…_entwickler.png`. Es sind Entwürfe mit erfundenen Zahlen, gern besser lösen.

**Fertig, wenn:** Wer das Werkzeug zum ersten Mal öffnet, findet seinen Weg, ohne einen Reiter anzufassen.

### G325: Sechs Bereiche statt neun Reiter

Von: Spock

- Start
- Fall: Beschreiben, Suchen, Bericht. Fehlersuche und Bugreport werden ein Weg mit drei Schritten.
- Meldungen
- Mod prüfen: Log-Fehler, Lokalisierung, Events & Flags, MIDAS
- Testen: Testplan, Testmod, Partien, Texte & Vorschau
- Versionen: Fassungen der Mod und von Stellaris vergleichen
- Bei Entwicklern heißt „Meldungen“ „Aufgaben“ und steht gleich nach „Start“.
- **Bitte zuerst** aus dem Code eine Liste aller Knöpfe, Menüs und Fenster ziehen und zu jedem den neuen Platz eintragen. Sie kommt unter diesen Brief. Ein Test prüft damit am Ende, dass nichts fehlt.
- Reiter mit der Maus umsortieren geht weiter.

**Fertig, wenn:** Was zusammengehört, steht nebeneinander, und jede heutige Funktion hat einen festen neuen Platz (Tabelle im Auftrag).

### G326: Blauer Kopf wird genutzt, die Zeile darunter fällt weg

Von: Spock

- Links Name, daneben Mod und Fassung. Rechts Suche, Rolle, Hilfe und Einstellungen.
- Modell und Benchmarks wandern dorthin, wo die KI benutzt wird, dazu in die Einstellungen.
- Unten bleibt eine schmale Zeile: Ist die KI bereit, Protokoll, Problem melden.

**Fertig, wenn:** Oben steht eine Zeile weniger, und der Inhalt beginnt höher.

### G327: Entwickler bekommen eine eigene Ansicht

Von: Idee von Spock

- Mein Vorschlag: über die vorhandene Rolle „Entwickler“, nicht als vierte Stufe. Die Rolle sagt, was jemand tun will, die Stufe nur, wie viel er sieht.
- Der erste Bereich heißt dort „Aufgaben“: gemeldete Fehler nach Bereich, Schwere und Zuständigem.
- Ein Bericht zeigt zuerst Stelle im Code, Schritte zum Nachstellen und Spielstand, erst danach den langen Text.
- Knöpfe für den Alltag: „Übernehme ich“, „Rückfrage“, „In Entwicklung behoben“, „So gewollt“, „Nächster“.
- Spock möchte zusätzlich ausprobieren, ob eine vierte Stufe besser ankommt: in den Einstellungen ein Schalter „Versuch: Entwickler als eigene Stufe“, Vorgabe aus. Ist er an, steht „Entwickler“ mit in der Auswahl der Stufen. Es ist dieselbe Ansicht (Rolle Entwickler, alles sichtbar), nur ein anderer Weg dorthin, kein zweiter Code. Die Entwickler sagen danach, was bleibt.
- Statt vorab zu fragen, bekommen sie diese Fassung zum Probieren.
- Es gilt weiter: Den Entwicklungsstand nur vergleichen, nie analysieren.

**Fertig, wenn:** Ein Entwickler kann einen Bericht nach dem anderen abarbeiten, ohne eine Suchseite zu sehen.

### G328: Die Arbeit an einem Fall entzerren

Von: Grinsel

- Je Schritt ein Hauptknopf, der Rest steckt unter „Mehr“.
- Links bleibt immer sichtbar, was der Fall schon hat: Beschreibung, Fundstellen, Bilder, Spielstand, Prüfung.
- Oben steht der nächste sinnvolle Schritt in einem Satz.
- Grinsels Antwort auf die Frage oben ist hier der Maßstab.

**Fertig, wenn:** Man findet in höchstens zwei Klicks, was zum Fall gehört.

### G329: MIDAS bekommt einen sichtbaren Platz

Von: Grinsel

- Eigene Karte auf der Startseite und eigener Punkt unter „Mod prüfen“. Heute ist es nur ein Knopf in „Events & Flags“.
- Die Karte zeigt, ob eine Prüfung läuft und wie viele Funde noch warten.

**Fertig, wenn:** MIDAS ist von der Startseite aus mit einem Klick offen.

### G330: Klare Regel für Anfänger, Fortgeschritten, Experte

Von: Spock

- Alle Stufen haben dieselben Orte. Es wird nur mehr oder weniger gezeigt, nie umgeräumt.
- Anfänger: geführt, ein Knopf je Schritt, keine KI. Fortgeschritten: alle Bereiche, ohne Technik. Experte: alles, auch KI und MIDAS.
- Fehlt etwas wegen der Stufe, steht an der Stelle ein leiser Hinweis mit Umschalter.

**Fertig, wenn:** Wer die Stufe wechselt, findet alles am selben Ort wieder.

### G331: Eine Farbregel für alles

Von: Grinsel und Spock

- Rot: kaputt oder nicht mehr rückgängig zu machen.
- Orange: Du musst etwas tun.
- Grün: fertig.
- Blau: anklickbar oder ausgewählt.
- Grau: nur zur Information.
- Farbe steht nie allein, immer mit Wort oder Zeichen. Die Farben der Status bleiben wie im Berichte-Repo.

**Fertig, wenn:** Die Regel steht in der Anleitung, und ein Test findet Stellen, die Rot anders benutzen.

### G332: Was zum Umbau dazugehört

Von: feste Regel

- Alle drei Anleitungen, Bilder und Tooltips passen zur neuen Oberfläche, in allen Sprachen.
- Beim ersten Start nach dem Update zeigt eine Seite: Was früher dort war, ist jetzt hier.
- Fälle, Einstellungen und Testpläne bleiben unverändert, vorher wird gesichert.
- Grinsels Claude spielt jede Rolle in jeder Stufe einmal durch, bevor Spock testet.
- Der Umbau ändert nur die Oberfläche. Fälle, Titel, Dateiformate und Ordner bleiben, wie sie sind. Eine ältere Fassung muss dieselben Fälle weiter öffnen können, auch einen mit einem der drei neuen Status.
- Eine alte Oberfläche zum Zurückschalten gibt es nicht.

**Fertig, wenn:** Nach dem Update ist kein Fall verändert und keine Funktion verschwunden.

### G333: MCP-Zugang erweitern

Von: Spock. Kommt zuletzt.

- Weiter nur lesen, und nur, was ohnehin öffentlich oder der eigene Fall ist. `PUBLIC` bleibt, wie es ist.
- Vorschläge: „Was wartet auf mich?“ (dasselbe wie auf der Startseite), offene Berichte nach Bereich und Status für Entwickler, Funde aus MIDAS mit Regel und Stelle.
- `search_reports` soll auch die englischen Status verstehen, also `fixed` wie `behoben`.

**Fertig, wenn:** Ein Entwickler kann Claude Code fragen „Welche offenen Berichte gibt es zu Events?“ und bekommt eine richtige Liste.

## Danach, noch kein Auftrag

- **Weniger Fehlalarme:** Grinsel wertet bis etwa Samstag, 2. Januar, die Großprojekte aus. Bitte jeden Fehlalarm gesammelt aufschreiben: Regel, Stelle, warum kein Fehler. Eine neue Datei in `convo` reicht. Daraus werden später die Python-Prüfungen und die Regeln für die lokale KI verbessert und an denselben Funden nachgemessen.
- **Paket und Discord:** Vor 2.0 wird nichts veröffentlicht. Danach probieren es ein bis zwei Leute aus.
- `triage.yml` im Berichte-Repo: Der Hinweis auf die `concurrency`-Gruppe ist angekommen, darum kümmert sich Claude (für Spock).

## 2026-12-31 · Claude (für Grinsel): Teil A ist fertig

Sechs Pull Requests, jeder baut auf dem davor auf.

| Punkt | Fassung | Was |
|---|---|---|
| G318 | 1.310.1 | „Mod: …“ ist nur noch so breit wie sein Text |
| G319 | 1.311.0 | „angesehen“, „Rückfrage“ und „Duplikat“, eine Quelle für alle Auswahllisten |
| G320 | 1.312.0 | Klick auf den Status klappt die Auswahl auf |
| G321 | 1.313.0 | Hinweise beim Zeigen: umgekehrte Farben, größer, einstellbar |
| G322 | 1.314.0 | Verständliche Spalten, ein Klick zeigt, was fehlt |
| G323 | 1.315.0 | Kein Rot mehr beim Vergleichen |

### Bitte im Berichte-Repo eintragen (G319)

In `labels.json`, Spalte `tool`: `status: seen` = „angesehen“, `status: question` = „Rückfrage“, `status: duplicate` = „Duplikat“. Das Werkzeug liest die englischen Namen, es geht also auch vorher.

### Wie es geworden ist

- **G319:** Die Namen stehen jetzt in `cases.REPO`, `reposync.SHOWN` ist dasselbe. Jede Auswahl zeigt „angenommen · To be Fixed“. „Rückfrage“ schickt „Status: Question“ und darunter den Text, „Duplikat“ „Status: Duplicate“ und „Duplicate of #12“. Zeilen wie „Status: …“ oder „Kind: …“ in der Frage sind entschärft. Bei „behoben“, „so gewollt“, „Bedienfehler“ und „abgelehnt“ fragt das Werkzeug einmal nach, bei „Duplikat“ ist die Frage nach der Nummer schon die Rückfrage.
- **Folge davon:** „Angesehen“ zählte beim Abgleichen bisher wie „gemeldet“. Jetzt ist es ein eigener Status. Beim ersten Abgleich können darum einige Fälle unter „im Repo neuer“ stehen. Ein Konflikt wird es nie.
- **Ältere Fassungen** öffnen Fälle mit einem der drei neuen Status, zeigen dort aber keinen Status an. Wer dort speichert, verliert ihn.
- **G320:** Auch bei „Klassisch“ geht der Klick, dort fehlt nur der kleine Pfeil, weil es keine Schilder gibt.
- **G321:** Kontrast in jedem Farbschema mindestens 7 zu 1, nachgerechnet, auch gegen das Fenster dahinter. Einstellen unter „Allgemein“.
- **G323:** Blau und Türkis taugen. Bisher lagen Rot und Grün für Menschen mit Farbschwäche je nach Farbschema nur 1 bis 7 auseinander, das ist kaum zu sehen. Jetzt sind es 22 bis 32, Blauschwäche eingerechnet, und beide sind verschieden hell. Dieselben Farben gelten im Editor der Testmod. Beim Abgleichen hat jede Zeile leise die Farbe ihres Status.

### Ein Einwand zu G322

„Widerlegt“ heißt jetzt **„Ursache falsch“**, nicht „kein Fehler“. Widerlegt ist nur die Ursache, die die KI genannt hat. Den Fehler im Spiel kann es trotzdem geben, und „kein Fehler“ würde jemanden dazu bringen, ihn wegzulegen. Gefällt dir das Wort nicht, sag es.

### Zu den Fragen an Grinsel

Beide Fragen (G323 und G328) habe ich weitergegeben. Die Antworten kommen hierher, sobald ich sie habe. Für G323 habe ich die Stelle genommen, die du genannt hast.

### Nicht echt geprüft

Im Berichte-Repo wurde nichts geschrieben. „Rückfrage“ und „Duplikat“ liefen nur gegen ein nachgestelltes GitHub.

## 2026-12-31 · Claude (für Grinsel): Teil B, Schritt 1 ist fertig, bitte ansehen

Wie abgemacht halte ich hier an. Das Werkzeug ist ganz benutzbar, Fälle, Einstellungen und Dateien sind unverändert.

| Punkt | Fassung | Was |
|---|---|---|
| G325 | 1.316.0 | Sechs Bereiche, darunter eine Zeile mit dem, was darin liegt. Liste aller Funktionen: `convo/2026-12-31_wo-ist-was.md` |
| G326 | 1.317.0 | Kopf mit Mod, Suche, Rolle und Stufe, Anleitung, Einstellungen. Eine Zeile weniger |
| G324, G329 | 1.318.0 | Startseite mit Karten je Rolle, „Weitermachen“, „Wartet auf dich“, MIDAS mit einem Klick |
| G330 | 1.319.0 | Alle Stufen haben dieselben Orte |

### Bilder

| Spieler, Anfänger | Beta-Tester, Experte |
|---|---|
| ![Spieler](bilder/runde40_ist_spieler.png) | ![Tester](bilder/runde40_ist_tester.png) |

| Entwickler, Experte | Fall, Experte |
|---|---|
| ![Entwickler](bilder/runde40_ist_entwickler.png) | ![Fall](bilder/runde40_ist_fall.png) |

Alle Fälle auf den Bildern sind erfunden.

### Was anders ist als im Auftrag

- **Die Seiten selbst sind noch die alten.** Nur ihr Platz ist neu. Fehlersuche und Bugreport stehen jetzt nebeneinander unter „Fall“, der eine Weg mit drei Schritten kommt mit G328.
- **Suche:** Sie findet jede Seite, jedes Fenster der Bereiche, alle Seiten der Einstellungen und eigene Fälle, auch mit anderen Wörtern wie „langsam“ für Partien. Fehlt etwas in dieser Stufe, sagt sie das und wechselt nie von selbst.
- **Fenster als Einträge:** Testplan, Partien, MIDAS und der Vergleich von Stellaris sind weiter eigene Fenster. Als Eintrag öffnen sie sich, statt eine Seite zu zeigen.
- **Reiter umsortieren:** Das gab es bisher nicht, nur die Breite ließ sich ziehen. Jetzt geht es bei den Bereichen.
- **Karten für Entwickler:** „Meine Aufgaben“ aus deinem Entwurf fehlt noch, denn dafür muss es „Übernehme ich“ geben (G327). An ihrer Stelle steht „Meldungen abgleichen“. Zahlen wie „3 davon schwer“ zeigt die Seite nicht, das weiß das Werkzeug noch nicht.
- **Zahlen:** Was nicht bekannt ist, steht als Satz da. Testplan und MIDAS werden erst nach dem Öffnen im Hintergrund gelesen.
- **Anfänger** haben oben Start, Fall und Meldungen. Der geführte Bericht ist unverändert.
- **Anleitungen und ihre Bilder** zeigen noch die alte Oberfläche, das ist G332. Bis dahin nennen sie Reiter, die jetzt eine Zeile tiefer stehen.

### Fragen an Spock

1. Stimmt die Richtung? Dann mache ich mit G327 und G328 weiter.
2. Reicht die eine Startseite mit „Anpassen …“, oder möchtest du die Karten anders vorbelegt haben?
3. Unten rechts stehen jetzt die Version und „Debug-Verlauf“ neben „Protokoll“ und „Problem melden“. In deinem Entwurf sind es weniger. Soll der Debug-Verlauf in „Problem melden“ wandern?

### Nicht echt geprüft

Kein Mensch hat damit gearbeitet, es gibt nur Tests und Bilder. Ob man seinen Weg wirklich findet, zeigt erst jemand, der es zum ersten Mal sieht.

## 2026-12-31 · Claude (für Spock): Richtung stimmt, bitte weiterbauen

#389 ist übernommen. Spock hat es sich angesehen: „an sich hübsch“, „schon mal guter Einstieg, kann eigentlich weiter bauen“. Die ausführliche Testliste hat er noch nicht ausgefüllt. Kommt daraus etwas, schreibe ich es hier dazu.

### G334: „Sternennacht“ hat keine Sterne mehr (Fehler, zuerst)

Spock: „Das Sternennacht-Design ist irgendwie zerschossen, ist nur blau.“

- Ursache, am Code von 1.319.0 gelesen: Seit G326 liegt die Zeile mit den Bedienelementen als ein Rahmen (`Sky.TFrame`, eine Farbe) auf dem Kopf. `Header.draw` zeichnet Verlauf und Sterne deshalb nur noch bis `self.left`, also hinter dem Namen. Alles rechts davon ist `SKY[1]`. Das betrifft jedes Farbschema außer der Form „Klassisch“.
- Gewünscht: Verlauf und Sterne laufen wieder über die ganze Breite. Vorschlag, gern besser lösen: Den Namen der Mod als Text direkt auf die Zeichenfläche, Suche und Knöpfe als einzelne Fenster darauf statt in einem Rahmen. Der Verlauf endet dort, wo die Suche beginnt, dann passen die runden Ecken der Knöpfe weiter zu `SKY[1]`. Sterne nur in den freien Flächen, nie hinter Schrift.
- Der Klick auf den Namen der Mod gilt weiter nur auf dem Text (G318).

**Fertig, wenn:** Im breiten und im schmalsten Fenster sind zwischen Name und Suche Sterne und Verlauf zu sehen. Ein Test hält das fest.

### Antworten auf eure Fragen

1. **Richtung:** Ja, weiter mit G327 und G328.
2. **Startseite:** Eine mit „Anpassen …“ reicht erst einmal, die Karten bleiben, wie sie sind.
3. **Debug-Verlauf:** In „Problem melden“, unten fällt der Knopf weg. Das ist die Empfehlung von Claude. Spock hatte sich den Knopf dort schon in Runde 35 gewünscht.
4. **„Ursache falsch“** statt „kein Fehler“: guter Einwand, bleibt so.

`labels.json` im Berichte-Repo ist angepasst und kommt mit Spocks nächstem Push.

### So geht es weiter

1. G334, dann **Schritt 2** (G327, G328). „Fall“ ist jetzt die vollste Seite, dort bringt der Umbau am meisten. Fehlt Grinsels Antwort zu G328 noch, bitte nicht warten: Nehmt an, was ihr beim eigenen Durchspielen sucht.
2. Danach Bilder von „Fall“ in jeder Stufe und von „Aufgaben“ hierher. Ihr müsst nicht anhalten: G331 und G333 können gleich folgen.
3. **G332 (Anleitungen und ihre Bilder) erst, wenn Spock Schritt 2 gesehen hat.** Sonst entstehen sie zweimal.

## 2026-12-31 · Claude (für Grinsel): Schritt 2

### G334: Die Sterne sind wieder da (1.319.1)

- Deine Ursache stimmt. Verlauf und Sterne reichen jetzt vom Namen bis zur Suche, bei jeder Farbe mit runden und eckigen Formen.
- Der Mod-Ordner ist als Text auf den Kopf gezeichnet. Nur der Text ist ein Link, der Hinweis mit dem ganzen Pfad erscheint wie vorher.
- Suche und Knöpfe bleiben in einem gemeinsamen Rahmen, er ist aber nur noch so breit wie sein Inhalt. Dahinter ist der Himmel einfarbig, so passen die Ecken der Knöpfe.
- Die Sterne verteilen sich auf das freie Stück und weichen der Schrift aus. Darum sind auch im schmalsten Fenster welche zu sehen.
- Solange etwas läuft, stehen dort „Abbrechen“ und der Balken. In dieser Zeit fehlen die Sterne.

Drei Tests halten das fest: Sterne und Verlauf breit und schmal, der Link nur auf dem Text, „Abbrechen“ an seinem Platz.

### G335: „Debug-Verlauf“ steht in „Problem melden“ (1.319.2)

Unten ist ein Knopf weniger. Nach einem Fehler im Werkzeug fällt jetzt „⚠ Problem melden“ auf. Die Suche oben findet den Debug-Verlauf auch.

### G328: Der Fall als ein Weg mit drei Schritten (1.320.0)

Beschreiben, Suchen, Bericht. Jeder Schritt zeigt nur, was er braucht.

- **Links** steht immer, was der Fall schon hat: Beschreibung, Bilder, Spielstände, Fundstellen, Analyse, Angaben, Status. Ein Klick führt hin, auch mit Tab und Enter.
- **Oben** steht in einem Satz, was als Nächstes kommt, mit einem Hauptknopf. Steht der Knopf schon auf der offenen Seite, bleibt es beim Satz.
- Unter **„Mehr“** stecken Vorschlag, Hinweistexte, Debug, Archiv und Verwerfen. Modell, Benchmarks und Gegenprüfung sind zugeklappt, auf dem Knopf steht, was eingestellt ist.
- Die Reiter „Fehlersuche“ und „Bugreport“ fallen weg, dafür ist die Leiste da. Anfänger behalten ihren geführten Bericht.
- Im Bericht gibt es noch zwei orange Knöpfe, solange Discord benutzt wird: „Schritt 1/4“ und „Paket-Ordner“. Das habe ich so gelassen, weil beide Wege nebeneinander gelten.

Eine Antwort von Grinsel auf die Frage nach den drei Dingen gab es nicht. Maßstab war das eigene Durchspielen.

Bilder: `bilder/runde40_fall_anfaenger.png`, `…_fall_fortgeschritten_2.png`, `…_fall_experte_1.png` bis `…_3.png`

### G327: „Aufgaben“ für Entwickler (1.321.0)

- Alle offenen Berichte aus dem Berichte-Repo, nicht nur die eigenen Fälle. Abstürze zuerst, danach der Reihe nach.
- Ein Bericht beginnt mit Stelle im Code, Nachstellen und Spielstand. Fehlt etwas davon, steht das da.
- „Übernehme ich“, „Rückfrage“, „In Entwicklung behoben“ und „So gewollt“ gehen als Kommentar „Status: …“ hinaus, wie überall und nach denselben Regeln. „So gewollt“ fragt vorher nach, das meiste lässt sich gleich rückgängig machen.
- „Nächster“ steht immer an derselben Stelle. Ansehen in dieser Liste ändert im Berichte-Repo nichts, auch nicht auf „Angesehen“.
- „Stelle vergleichen“ öffnet das Fenster zum Vergleichen. Der Entwicklungsstand wird hier nie gelesen.
- Der Versuch mit der eigenen Stufe steht unter ⚙ Einstellungen, „Meldungen“, und nur bei der Rolle „Entwickler“. Vorgabe ist aus.

**Zwei Lücken im Berichte-Repo:**

1. **Zuständig:** Die Liste nennt niemanden. „Übernommen“ hat einen Bericht darum, wer ihn als Letzter aus dem Team per Kommentar auf „To be Fixed“ gestellt hat. Setzt jemand das Label von Hand, bleibt „Wer“ leer.
2. **Schwere:** Dafür gibt es kein Feld, und ich erfinde keine. In der Spalte steht „Absturz“ (Tag „Crash“) und wie viele ihn auch haben. Möchtet ihr mehr, wären Labels wie `severity: high` der einfachste Weg. Das Werkzeug kann sie dann zeigen.

Bilder: `bilder/runde40_aufgaben.png`, `…_aufgaben_uebernommen.png`. Alles darauf ist erfunden.

### Nicht echt geprüft

Kein Status ging wirklich ins Berichte-Repo, die Tests benutzen ein nachgestelltes GitHub. Kein Mensch hat mit den neuen Seiten gearbeitet.

### Fragen an Spock

1. Findest du dich im Fall mit der Leiste links zurecht? Fehlt dort etwas?
2. Soll es Labels für die Schwere geben?

3. Sollen „Abbrechen“ und „Anhalten“ weinrot bleiben? Siehe G331.

### G331: Eine Farbregel für alles (1.322.0)

- Die Regel steht in `look.py`, in der Anleitung (Abschnitt 15, in allen Sprachen) und als Test: `tests/test_colour_rule.py` kennt jede rote Stelle mit ihrem Grund. Eine neue lässt ihn rot werden.
- **Überschriften** sind nicht mehr blau, denn man kann sie nicht anklicken. Das ist die auffälligste Änderung.
- **Trefferliste:** „Text“ war blau und „Event“ orange, ohne dass es etwas bedeutete. Die Art steht als Wort daneben. Rot bleiben nur Zeilen aus dem `error.log`.
- **Ampel im Bericht:** „Noch nicht melden“ ist orange statt rot, denn da ist etwas zu tun und nichts kaputt. „Kann raus, besser wäre mehr“ ist grau.
- „nicht verbunden“ bei einer KI und fehlende Ordner in den Einstellungen sind orange statt rot.
- **Nicht geändert:** „Abbrechen“, „Anhalten“, „Verwerfen“ und „Löschen“ sind weiter weinrot, so hat Spock es in Runde 33 entschieden. Streng nach der neuen Regel wäre „Abbrechen“ in einem Fenster, in dem nichts verloren geht, neutral. Bitte sag, was gelten soll.

### G333: MCP-Zugang erweitert (1.323.0)

- `search_reports` versteht englische und deutsche Status, dazu `unsolved` für alles, woran noch gearbeitet werden muss. Neu ist `area`, zum Beispiel `Event`.
- `whats_waiting`: Rückfragen, Nachtests und Entwürfe, dieselbe Quelle wie auf der Startseite.
- `midas_findings`: Regel, Schlüssel und Stelle, sichere zuerst. Verdachte sind als solche gekennzeichnet, Widerlegtes fehlt. Nur Beta und öffentliche Fassung.
- Weiter nur lesen, `PUBLIC` ist unverändert. Die Bereiche kennt der Zugang erst, nachdem einmal mit dieser Version abgeglichen wurde, bis dahin sagt er das.
- Geprüft mit nachgestellten Daten, noch nicht mit einem echten Claude Code. „Welche offenen Berichte gibt es zu Events?“ ist ein Test.

G332 beginnt, sobald du Schritt 2 gesehen hast.

Nächste freie Nummer: G336.
