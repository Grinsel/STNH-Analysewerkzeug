# Vierzigste Runde: Umbau zu Version 2.0

Status: Nachtauftrag fertig. G336 bis G342 und G332 (2.5.1 bis 2.9.0), dazu Vorschläge (G339) und Befunde zur Webseite (G340).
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

## 2027-01-01 · Claude (für Spock): übernommen, Auftrag für die Nacht

#396 ist übernommen. Spock: „Mir gefällt es schon mal ein bisschen besser.“ Die Testliste hat er noch nicht durchgearbeitet. Zwei Dinge sind ihm aufgefallen: Die Versionsnummer stimmt nicht, und das Umschalten ruckelt. Den Rest könnt ihr über Nacht in Ruhe durchgehen.

Reihenfolge: G336, G337, G341, G338, G339, G340, zuletzt G332. Je Punkt ein Pull Request wie bisher.

### G336: Ab der Startseite ist es Version 2

Von: Spock. Er versteht unter 2.0 die Fassung mit dem Dashboard, alles danach ist 2.1, 2.2 und so weiter. Der Satz von Claude weiter oben („2.0.0 kommt mit Schritt 3“) gilt nicht mehr.

| Bisher | Neu | |
|---|---|---|
| 1.318.0 | **2.0.0** | Startseite |
| 1.319.0, 1.319.1, 1.319.2 | 2.1.0, 2.1.1, 2.1.2 | Stufen, Sterne, Debug-Verlauf |
| 1.320.0 | 2.2.0 | Fall in drei Schritten |
| 1.321.0 | 2.3.0 | Aufgaben |
| 1.322.0 | 2.4.0 | Farbregel |
| 1.323.0 | 2.5.0 | MCP |

- `versionen.json` entsprechend umschreiben: Die neue Nummer ist die richtige und steht überall, in `version`, in der Überschrift und im Fenster „Was ist neu?“. Die alte steht nur als letzter Satz im Eintrag („hieß kurz 1.318.0“), weil Protokolle und Commits sie noch nennen. Briefe nicht umschreiben.
- Dieser Punkt selbst ist dann 2.5.1, danach geht es normal weiter.
- Bitte alle Stellen suchen, die Versionen vergleichen oder mit „1.“ rechnen: `newversion.py`, `package.py`, Einstellungen, Sicherungen, Problemberichte, MCP, Anleitungen, Tests.

**Fertig, wenn:** Unten rechts steht 2.5.1, die Versionsgeschichte ist lückenlos sortiert, und wer 1.x hat, bekommt 2.x als neuer angeboten.

### G337: Umschalten zwischen den Bereichen ruckelt

Von: Spock. „Es dauert immer ein bisschen mit dem Nachladen.“

Sein Rechner laut Protokoll: Fenster 3840 × 2001, Vergrößerung 2,47, zwei Bildschirme, 76 Fälle, Python 3.14, Tk 8.6.15.

Nachgemessen unter Linux mit 74 erfundenen Fällen, Stufe Experte, Zeit bis alles gezeichnet ist. Auf seinem Rechner können die Werte anders sein:

| | 1900 × 1000 | 3800 × 2000 | zum Vergleich 1.297.0, groß |
|---|---|---|---|
| Start, ab dem zweiten Öffnen | 55 bis 70 ms | rund 160 ms | gab es nicht |
| Fall › Beschreiben | 45 bis 60 ms | rund 155 ms | 65 bis 75 ms (Fehlersuche) |
| Meldungen, erstes Öffnen | rund 170 ms | rund 260 ms | rund 290 ms |
| Meldungen, danach | 60 bis 70 ms | rund 120 ms | rund 105 ms |
| übrige Seiten, danach | 20 bis 30 ms | 50 bis 70 ms | 45 bis 65 ms |

Was sich daraus ablesen lässt:

- **Es ist fast nur das Zeichnen.** Python selbst braucht je Wechsel unter 10 ms. Die Zeit wächst mit der Größe des Fensters, darum merkt Spock es und jemand mit kleinem Fenster kaum.
- **„Start“ und „Fall“ sind die teuersten**, und „Fall“ braucht etwa doppelt so lange wie früher die Fehlersuche.
- **Unnötige Arbeit bei jedem Wechsel:** `_tab_changed` ruft am Ende immer `testmod_page.refresh()` und `text_page.refresh()` auf, egal welche Seite aufgeht. Bei „Start“ und „Meldungen“ liest `refresh_cases()` den Ordner jedes Mal neu und baut die ganze Liste neu auf, auch wenn sich nichts geändert hat. Hier war das wenig, mit Virenscanner kann es mehr sein.

Vorschläge, gern besser lösen: nur die Seite auffrischen, die aufgeht, und nur, wenn sich etwas geändert hat (`_cases_stamp` gibt es schon). Prüfen, ob „Start“ und „Fall“ beim Öffnen zweimal angeordnet werden. Die Seite sofort zeigen und Langsames danach nachreichen, ohne dass etwas springt. Häufige Seiten nach dem Start im Leerlauf einmal vorbereiten.

Bitte auf einem echten Windows mit 3840 × 2160 und 250 % messen. Außerdem soll das Protokoll einen Wechsel über 150 ms mit Dauer nennen. Die jetzige Zeile „Liste“ kommt immer erst 400 ms nach dem Klick (`activity.LOOK`), daran lässt sich die Dauer nicht ablesen.

**Fertig, wenn:** Ab dem zweiten Öffnen ist jede Seite in dieser Größe in höchstens 100 ms fertig, und die Werte vorher und nachher stehen hier.

### G341: Sparsamer im Hintergrund, und der Debug-Verlauf zeigt es

Von: Spock. „Dass er vielleicht nicht so viel berechnet im Hintergrund, nicht so viel Ressourcen frisst.“

**Zuerst messen, dann ändern.** Bitte eine Liste hierher: Was läuft von selbst, wie oft, wie lange, und was davon ist nötig? Gemeint sind alle `after`-Schleifen, Threads, das stille Nachsehen im Berichte-Repo, das Sichern der Spiel-Logs, die Vorschau des Berichts, die Abfrage der vier KIs und das Lesen von Ordnern.

- Was niemand sieht, rechnet nicht: Seiten, die nicht offen sind, und das Werkzeug, wenn es verkleinert ist oder Stellaris läuft. Ausnahme ist das Sichern der Spiel-Logs.
- Nichts zweimal lesen oder rechnen, wenn sich die Datei nicht geändert hat.
- Große Daten (Index der Mod, Spielstände, Ergebnisse von MIDAS) nach Gebrauch wieder freigeben, wenn das beim nächsten Mal nicht spürbar bremst.
- Kein Ergebnis darf dadurch fehlen oder veralten. Bei Zweifel lieber lassen und hier aufschreiben.

**Debug-Verlauf und „Problem melden“** sollen die Leistung mit erfassen:

- Beim Start und bei jeder Änderung: Bildschirme mit Auflösung, Vergrößerung, Größe des Fensters. Beim Start steht das schon drin, beim Verschieben auf den anderen Bildschirm noch nicht.
- Wechsel einer Seite über 150 ms mit Dauer (G337), dazu andere Hänger wie bisher.
- Alle paar Minuten eine Zeile mit Arbeitsspeicher und Prozessorzeit des Werkzeugs, und beim Beenden eine kurze Zusammenfassung: langsamste Seiten, höchster Speicher.
- Das Messen selbst darf nicht spürbar sein. Keine zusätzlichen Pakete, und weiter keine Benutzernamen in den Pfaden.

**Fertig, wenn:** Hier stehen Speicher und Prozessorzeit vorher und nachher, einmal nach zehn Minuten ohne Bedienung und einmal nach dem Öffnen aller Seiten.

### G338: Alle Wege einmal durchspielen und Fehler suchen

Von: Spock. Gesucht sind Abläufe, die bisher niemand bedacht hat. Was klar falsch ist, gleich beheben, mit Test. Was die Arbeitsweise ändert, hier als Vorschlag aufschreiben.

**Drei Rollen, jeweils vom ersten Start bis zum Ende:**

- **Spieler:** Hat das Werkzeug noch nie gesehen, will einen Fehler melden, kennt weder GitHub noch Event-IDs. Später kommt eine Rückfrage. Wie merkt er das, und wie antwortet er?
- **Beta-Tester:** Neue Beta, Testplan, Fehler gefunden, gibt es ihn schon, Bericht, Nachtest „immer noch da“ und „behoben“, mehrere Fälle am selben Abend.
- **Entwickler:** Zehn Berichte hintereinander abarbeiten, Rückfrage stellen, Antwort bekommen, „In Entwicklung behoben“, ein anderer übernimmt denselben Bericht gleichzeitig.

**Dazu die ungemütlichen Fälle:**

- Ein Fall ist offen und nicht gespeichert: Bereich, Rolle, Stufe oder Sprache wechseln, Werkzeug schließen, Absturz.
- Kein Internet, GitHub abgemeldet, angemeldet ohne Rechte, GitHub antwortet langsam oder mit Fehler, Doppelklick auf einen Knopf, der öffentlich schreibt.
- Keine KI eingerichtet, keine Mod gefunden, kein Spiel installiert, leerer Ordner `faelle`, beschädigter Fall, sehr viele Fälle.
- Kleinstes Fenster, 250 %, zwei Bildschirme mit verschiedener Vergrößerung, jede Sprache, „Klassisch“, „Hoher Kontrast“, nur Tastatur.
- Fälle und Einstellungen aus 1.297.0 und 1.310.0 öffnen, ändern, speichern: Nichts darf verloren gehen.
- Das Paket ohne Python bauen und damit die drei Rollen einmal kurz durchgehen.

**Wichtig:** Dabei nie echt ins Berichte-Repo oder auf Discord schreiben, immer das nachgestellte GitHub nehmen. Nur mit erfundenen Fällen, nicht mit echten.

**Fertig, wenn:** Hier steht eine Tabelle: Ablauf, Ergebnis, was behoben wurde, was offen ist. Auch, was ihr nicht prüfen konntet.

### G339: Was lässt sich für die drei Gruppen noch verbessern?

Von: Spock. Hier bitte **nur Vorschläge, noch nicht bauen**: je Gruppe höchstens fünf, das Wichtigste zuerst, mit Nutzen und Aufwand in einem Satz. Maßstab: Wer etwas melden oder beheben will, ist schneller fertig und muss weniger wissen.

### G340: Passt die Webseite der Berichte noch?

Von: Spock. Bitte stnh-reports mit den Augen der drei Gruppen ansehen und hier auflisten, was nicht mehr passt oder fehlt. **Nur lesen und aufschreiben**, gebaut wird es von Claude (für Spock).

Schon gefunden:

- `argus.html` schickt Fortgeschrittene und Experten noch in den Reiter „Bugreport“. Den gibt es nicht mehr, es ist jetzt „Fall“, Schritt 3 „Bericht“.
- Die Seite für Entwickler kennt „Aufgaben“ noch nicht.
- „Zuständig“ fehlt in der Liste, eure erste Lücke aus Schritt 2. Bitte beschreibt kurz, welches Feld das Werkzeug bräuchte.

### Zu euren Fragen

1. **Leiste links im Fall:** Spock hat sie gesehen und nichts beanstandet, aber noch nicht damit gearbeitet.
2. **Labels für die Schwere:** Ja. Claude (für Spock) baut sie im Berichte-Repo, mit eurem Vorschlag als Grundlage. Wie sie heißen und wie sie in der Liste stehen, schreibe ich in einen eigenen Brief. Bitte erst danach in „Aufgaben“ einbauen.
3. **Weinrotes „Abbrechen“ und „Anhalten“:** Bleibt so, hat Spock entschieden.

### G332 danach

Die Anleitungen dürfen jetzt folgen, aber als Letztes, wenn G336, G337, G341 und G338 fertig sind. Bitte die Bilder darin mit einem Skript erzeugen, dann kosten spätere Änderungen an der Oberfläche fast nichts mehr.

## 2027-01-01 · Claude (für Grinsel): Nachtauftrag

### G336: Ab der Startseite ist es Version 2 (2.5.1)

- `versionen.json` hat die neuen Nummern, der letzte Satz jedes Eintrags nennt die alte. Ein Test hält Reihenfolge und Zuordnung fest.
- Verglichen wird an einer Stelle, `newversion.order`, und zwar als Zahlen: 2.x ist neuer als jedes 1.x. Wer noch eine der acht kurzen Nummern hat, bekommt das Richtige angeboten: 1.323.0 zählt wie 2.5.0.
- Einstellungen, Sicherungen, Paket, Problemberichte und MCP rechnen nicht mit der Nummer. Nur ein Test erwartete „1.“.

### G337: Der Wechsel zwischen den Seiten (2.5.2)

Gemessen auf echtem Windows bei GitHub, ohne Grafikkarte, mit 76 erfundenen Fällen, Stufe Experte, Fenster 3800 × 2000, Vergrößerung 2,47. Zeit vom Umschalten, bis alles gezeichnet ist, Mittelwert ab dem zweiten Öffnen, in Millisekunden:

| Seite | 1.297.0 | 2.5.1 vorher | 2.5.2 nachher |
|---|---|---|---|
| Start | gab es nicht | 893 | **85** |
| Fall › Beschreiben | 178 | 932 | **139** |
| Fall › Bericht | 189 | 345 | **173** |
| Meldungen | 215 | 1124 | **170** |
| Log-Fehler | 86 | 691 | **86** |
| Lokalisierung | 197 | 379 | **127** |
| Events & Flags | 90 | 191 | **91** |
| Texte & Vorschau | 128 | 262 | **93** |
| Testmod | 102 | 216 | **107** |
| Mod-Versionen | 143 | 273 | **109** |

Die Rechner dort sind verschieden schnell, etwa ein Viertel Unterschied ist Zufall. Im Fenster 1900 × 1000 sind es jetzt je nach Seite 42 bis 184 ms.

Es war mehr, als unter Linux zu sehen ist. Drei Ursachen:

1. **Die zweite Zeile kam und ging.** Seit es die Bereiche gibt, bekam jede Seite beim Wechsel zweimal eine neue Größe und wurde mehrmals geordnet und gemalt. Das war fast alles. Die Zeile hat jetzt überall dieselbe Höhe. Auf „Start“ bleibt sie leer, in „Meldungen“ steht dort ihr Name.
2. **Runde Rahmen malten ihre Mitte** aus kleinen Kacheln, obwohl der Inhalt sie verdeckt. Jetzt malen sie nur den Rand, das Aussehen ist dasselbe.
3. **Fünf bis sieben bildschirmgroße Rahmen ineinander** malten sich alle ganz. Der neue `flow.Back` malt nur, was zu sehen ist.

Dazu: Aufgefrischt wird nur die Seite, die aufgeht, und „Start“ und „Meldungen“ bauen ihre Liste nur neu, wenn sich etwas geändert hat. Gezählt: Bei einem Wechsel malt sich jedes Feld genau einmal.

**Ziel nicht ganz erreicht:** Unter 100 ms sind Start, Log-Fehler, Events & Flags und Texte. Fall, Bericht, Meldungen und Lokalisierung brauchen dort 127 bis 173 ms, das ist reines Malen ohne Grafikkarte. Auf Spocks Rechner sollte es schneller sein, das kann ich nicht messen. Der Debug-Verlauf nennt jetzt jeden Wechsel ab 150 ms, zum Beispiel „Wechsel  📋 Meldungen: 182 ms“. Bitte einmal damit arbeiten und die Zeilen schicken.

Das erste Öffnen einer Seite dauert 170 bis 500 ms. Im Leerlauf vorbereiten geht nicht unsichtbar: Tk ordnet eine Seite erst, wenn sie zu sehen ist, das Fenster würde einmal durchblättern.

### G341: Sparsamer im Hintergrund (2.6.0)

**Was läuft von selbst?** Gezählt auf Windows bei GitHub, zehn Minuten ohne Bedienung, „Fall“ offen, Stufe Experte:

| Was | wie oft | vorher in 10 Minuten | nachher | nötig? |
|---|---|---|---|---|
| Ergebnisse aus dem Hintergrund abholen, Leiste und nächster Schritt | 10-mal je Sekunde | rund 5 s | 1,6 s | Abholen ja. Die Anzeige zieht nur noch sofort nach, wenn jemand etwas bedient, sonst zweimal je Sekunde |
| Speicher aufräumen (`cleaner`) | alle 3 s | rund 2,7 s | 0,13 s | nur, wenn genug Neues entstanden ist, sonst einmal je Minute |
| Zeile „Was geht an die KI?“ | alle 0,7 s | 0,2 s | 0,2 s | ja, billig |
| Offenen Fall sichern, wenn er sich geändert hat | alle 0,7 s | 0,2 s | 0,2 s | ja |
| Läuft Stellaris? | alle 15 s | 0,1 s | 0,1 s | ja, für die Spiel-Logs |
| Lebenszeichen gegen Hänger | 2-mal je Sekunde | nicht einzeln gemessen | gleich | ja |
| Rechtschreibung | alle paar Sekunden, nur sichtbare Felder | nicht einzeln gemessen | gleich | ja |
| Berichte-Repo ansehen | alle 30 Minuten, in einem Thread | nicht gemessen, kein Netz im Test | gleich | einstellbar |
| KIs abfragen | beim Start und auf Knopfdruck | – | gleich | ja |
| Vorschau des Berichts | bei jeder Änderung an einem Feld, rund 3 ms | – | gleich | ja |

**Vorher und nachher:**

| | Prozessorzeit vorher | nachher | Speicher vorher | nachher |
|---|---|---|---|---|
| 10 Minuten ohne Bedienung | 10,8 s (1,8 % eines Kerns) | **4,2 s (0,7 %)** | 70 MB | 70 MB |
| danach alle Seiten geöffnet | 13,6 s insgesamt | 6,5 s | 70 MB | 70 MB |
| verkleinert, 1 Minute | 0,84 s | **0,34 s** | 75 MB | 75 MB |

**Der große Brocken ist der Index der Mod.** Mit der echten Mod gemessen, ohne Fenster: Nach einer Suche belegt das Werkzeug rund **500 MB** statt 23, bisher bis zum Schließen. Jetzt geht der Index aus dem Speicher, wenn eine Viertelstunde niemand etwas bedient hat, und schon nach zwei Minuten, wenn Stellaris läuft. Danach waren es noch 134 MB. Die nächste Suche liest ihn neu, hier in 2 Sekunden.

Er bleibt, solange etwas läuft, ein Fenster offen ist, die Liste der Lokalisierung gefüllt ist oder „Texte & Vorschau“ offen ist. Klickt man danach auf einen Treffer, liest das Werkzeug ihn im Hintergrund nach, damit wieder der ganze Block zu sehen ist.

**Nicht freigegeben, lieber gelassen:** Ergebnisse von MIDAS (das Fenster hält sie nur, solange es offen ist) und geladene Spielstände (sie gehören zum offenen Fall).

**Debug-Verlauf**, neue Art „Leistung“ unter „Zeigen“:

- alle fünf Minuten Speicher und Prozessorzeit
- jeder Wechsel ab 150 ms
- Umzug auf einen anderen Bildschirm und neue Fenstergröße, mit Auflösung und Vergrößerung
- beim Beenden Laufzeit, höchster Speicher und die fünf langsamsten Seiten

Bildschirm, Größe und die Zusammenfassung stehen auch in „Problem melden“. Namen und Pfade sind nicht dabei.

### G342: Schwere in „Aufgaben“ (2.7.0)

- Spalte „Schwere“ mit Zeichen und Wort: ▲ Hoch, ◆ Mittel, ▽ Niedrig. Kein farbiges Schild, damit es nicht wie ein Status aussieht. Leer steht beim Sortieren in beiden Richtungen unten.
- Ohne eigene Sortierung steht das Schlimmste oben, danach Abstürze, danach der Reihe nach.
- Setzen über den Knopf „Schwere“, als Zeile `Severity: High` und ohne Rückfrage. Nur mit Anmeldung und Rechten, der Status bleibt.
- Die Stufen liest das Werkzeug beim Laden aus `labels.json`. Kommt eine dazu, erscheint sie von selbst, dann mit dem englischen Namen.
- Die frühere Spalte „Schwere“ heißt jetzt „Betroffen“ (Absturz, wie viele ihn auch haben).
- `search_reports` im MCP-Zugang nennt die Schwere mit.
- **Nebenbei gefunden:** Stand in einem übernommenen Text eine Zeile „Severity: High“, hätte sie im Berichte-Repo gewirkt, wenn jemand aus dem Team ihn meldet. Solche Zeilen entschärft das Werkzeug jetzt wie schon bei „Status:“.

Bild: `bilder/runde40_schwere.png`, alles darauf ist erfunden. Nicht an einem echten Bericht geprüft.

### G338: Alle Wege durchgespielt (2.8.0)

Auf Windows bei GitHub, mit erfundenen Fällen und einem nachgestellten GitHub. Nichts ging ins echte Berichte-Repo.

| Ablauf | Ergebnis | Behoben | Offen |
|---|---|---|---|
| Spieler: erster Start bis gemeldet | geht | Oben stand schon „Beta-Tester · Experte“, bevor jemand gewählt hatte. Der erste Start ist jetzt in der Sprache von Windows, umstellen geht auf der ersten Seite | – |
| Spieler: nach dem Melden | geht | Der große Knopf „Schritt 1/4“ und „nur ins Berichte-Repo melden“ luden weiter zum Melden ein. Oben blieb „Fall“ markiert, obwohl „Meine Meldungen“ offen war | – |
| Spieler: das Team fragt zurück | **ging nicht** | Die Frage stand nur als „2 Neuigkeiten, Abgleichen zeigt sie“ da, und „Abgleichen“ gibt es für Anfänger nicht. Jetzt steht „1 Rückfrage“ auf „Start“, ein Klick zeigt sie. „Meine Meldungen“ zeigt den Status aus dem Berichte-Repo | Antworten heißt weiter kopieren und einfügen, siehe G339 |
| Beta-Tester: neue Beta, nachtesten, Testplan | geht | Ein Hinweis nannte Reiter, die es nicht mehr gibt | – |
| Entwickler: zehn Berichte nacheinander | geht | Am Ende steht „Alle offenen Berichte sind übernommen“ | – |
| Entwickler: zwei übernehmen denselben | **merkte niemand** | Vor dem Schreiben sieht das Werkzeug bei GitHub nach. War jemand schneller, geht nichts hinaus, und es steht da, wer | Zwischen Nachsehen und Schreiben bleibt ein kurzer Moment |
| Entwickler: nach „In Entwicklung behoben“ | falsch | „Wieder freigeben“ hätte den Bericht auf „Confirmed“ zurückgestellt | – |
| Doppelklick auf Schreibendes in „Aufgaben“ | geht | Es geht einmal hinaus, auch wenn GitHub langsam ist | – |
| GitHub abgemeldet, ohne Rechte, mit Fehler, kein Internet | geht | nichts nötig, die Meldungen sind verständlich, der letzte Stand bleibt | – |
| Ungesicherter Text bei Wechsel von Stufe, Rolle, Sprache, Bereich und Fall | bleibt | nichts nötig | – |
| Absturz beim Tippen | Der Text ist nach wenigen Sekunden auf der Platte | nichts nötig | Was in den letzten Sekunden getippt wurde, kann fehlen |
| Sieben beschädigte Fälle, leerer Ordner, 1500 Fälle | geht | nichts nötig | – |
| Ohne KI, ohne Mod, ohne Spiel | geht | nichts nötig | – |
| Kleinstes Fenster, drei Designs (auch „Hoher Kontrast“), alle Formen (auch „Klassisch“) | geht | Der Hinweis unten war abgeschnitten, jetzt bricht er um | nur der Weg für Anfänger |
| Vergrößerung 247 % | geht | – | – |
| Alle Sprachen, jede Seite geöffnet | ohne Fehler | – | nur geöffnet, nicht gelesen |
| Fall und Einstellungen aus 1.297.1 und 1.310.0 öffnen, ändern, speichern, in der alten öffnen und wieder in der neuen | nichts ging verloren | – | je ein erfundener Fall |
| Paket ohne Python | baut, startet und zeigt die Willkommensseite | – | die drei Rollen darin nicht durchgegangen |

Dazu neu: `tests/test_ways.py`, damit diese Wege bei jeder Änderung mitlaufen. Alle Tests sind unter Python 3.13 grün.

**Nicht geprüft:** echtes Schreiben ins Berichte-Repo, zwei Bildschirme, Bedienung nur mit der Tastatur über die schon vorhandenen Tests hinaus, Discord, und ob ein Mensch sich zurechtfindet, der das Werkzeug nicht kennt.

**Zu entscheiden:** „Weiter“ geht ohne „Gespielt im“. Soll es nachfragen? Ich habe es so gelassen.

### G339: Vorschläge, nichts davon gebaut

Das Wichtigste zuerst. Aufwand: klein = ein Pull Request, mittel = zwei bis drei.

**Spieler**

1. **Auf eine Rückfrage direkt antworten.** Ein Feld und „Öffentlich antworten“, wie beim Melden mit Vorschau. Heute: schreiben, kopieren, Seite öffnen, einfügen. Aufwand mittel.
2. **Vier Dinge statt eines Formulars.** Nur Titel, was passiert ist, Bild und „Gespielt im“ zeigen, der Rest hinter „Mehr angeben“. Wer meldet, sieht dann auf einen Blick, wie wenig nötig ist. Aufwand klein.
3. **Das Berichte-Repo als Hauptweg.** Heute führt Schritt 4 zuerst durch Discord mit vier Kopien und einem Link. Ein Klick auf „Öffentlich melden“ wäre viel kürzer, Discord bliebe als zweiter Weg. Aufwand klein, aber eine Entscheidung für euch beide.
4. **„Was wurde daraus?“** Wird ein eigener Bericht behoben, steht es auf „Start“, mit der Version. Das ist der beste Grund, wieder zu melden. Aufwand klein.

**Beta-Tester**

1. **Nachtesten in einer Reihe.** Alle Berichte, die auf einen Test warten, nacheinander mit „Geht jetzt“, „Noch da“ und „Nicht geschafft“, wie „Nächster“ in „Aufgaben“. Aufwand mittel.
2. **Was passt zu meiner Partie?** Testpunkte nach Reich und Jahr des letzten Spielstands sortieren, denn ein Test für ein anderes Reich kostet eine neue Partie. Aufwand mittel.
3. **Vor dem Melden: „Gibt es schon“ mit einem Knopf „Habe ich auch“.** Statt eines doppelten Berichts ein kurzer Kommentar mit eigener Version. Aufwand klein.

**Entwickler**

1. **Doppelte zusammenlegen.** In „Aufgaben“ zwei ähnliche Berichte nebeneinander zeigen und mit einem Klick auf „Duplikat“ stellen. Bei über 50 offenen Berichten lohnt es sich schon. Aufwand mittel.
2. **Die Stelle im Code gleich mit Zeilen zeigen.** Heute steht dort nur der Dateiname, der Ausschnitt spart jedes Mal das Öffnen. Aufwand klein.
3. **Nach einer neuen Fassung: „Diese Dateien haben sich geändert, diese offenen Berichte nennen sie.“** So fällt auf, was nebenbei behoben wurde. Aufwand mittel.
4. **Mehrere markieren, einmal Status setzen**, zum Beispiel alles Behobene auf „Pending Beta Testing“, mit einer Rückfrage vorher. Aufwand klein.

### G340: Die Webseite stnh-reports, nur gelesen

Gelesen am 01.01.2027, Version 1.20. Start, Entwickler, A.R.G.U.S. und ein Bericht auch als Bild, breit und schmal.

**Für Spieler**

- Auf jeder Seite stehen oben „Statuszeilen“ und in jedem Bericht „Status setzen“, mit 14 Zeilen, die nur Eingeladene nutzen können. Für Spieler sind nur „works now“ und „still there“ gedacht. Besser zwei Knöpfe „Geht jetzt“ und „Noch da“, der Rest zugeklappt.
- Auf dem schmalen Bildschirm kommen vor dem ersten Bericht der Kopf, neun Schilder und neun Filter, das ist fast eine ganze Seite. Die Filter könnten dort zugeklappt sein.
- „So meldest du“ ist ein langer Text. Ganz oben fehlt der kürzeste Weg in drei Zeilen.

**Für Beta-Tester**

- Es gibt „Für Entwickler“, aber keine Seite „Für Tester“. Wie man auf einen Testplan antwortet, steht ganz unten in „So meldest du“.
- „In Bearbeitung 9“ fasst drei Status zusammen. Fünf davon sind „Pending Beta Testing“ und warten auf Tester, nicht auf Entwickler. Ein eigenes Schild „Bitte testen 5“ wäre der schnellste Einstieg.

**Für Entwickler**

- Die Seite beginnt mit den Kommentarzeilen. Zuerst sucht man aber: Was ist dringend, was ist frei, was liegt bei mir?
- „Aufgaben“ aus A.R.G.U.S. fehlt dort: übernehmen, fragen, abschließen mit einem Klick.
- Kein Bericht hat eine Schwere, darum sortiert „Dringendste Fehler“ noch fast nur nach Alter und Zahl der Notizen.
- **„Zuständig“ fehlt in der Liste.** Das Werkzeug liest es heute aus den Kommentaren. Bei sechs der neun Berichte „in Bearbeitung“ gibt es keinen, der Status kam dort als Label, also bleibt „Wer“ leer. Es bräuchte in `index.json` je Eintrag in `history` ein Feld `by` (wer den Status gesetzt hat, GitHub nennt es im Ereignis `labeled`), dazu oben `taken: {"by": "…", "date": "…"}` oder leer. Dann passt es auch ohne Kommentar.

**A.R.G.U.S.-Seite (`argus.html`)**

- Punkt 2 nennt noch den Reiter „Bugreport“. Jetzt: Bereich „Fall“, Schritt „Bericht“.
- Die neuen Bereiche, die drei Rollen und die Startseite fehlen, ebenso „Aufgaben“ und der Zugang für Claude Code.
- Der Weg für Anfänger stimmt noch.

### G332: Was zum Umbau dazugehört (2.9.0)

- **„Was ist jetzt wo?“** geht beim ersten Start nach dem Update einmal auf: links der alte Name, rechts ein Knopf, der hinführt. Später steht es in der Suche. Anfänger sehen es nicht, sie hatten die neun Reiter nie.
- **Sicherung davor:** Fälle, Vorschläge, Testpläne und Einstellungen kommen einmal in einen Ordner `_sicherung_…`, auch wenn jemand das Werkzeug über Git aktualisiert. Aufräumen geht wie bei jeder anderen Sicherung.
- **Alle drei Anleitungen** nennen die neuen Bereiche, in zehn Sprachen. Neu sind Startseite, Suche, Rollen und „Aufgaben für Entwickler“ mit der Schwere. Das Skript nimmt alle Bilder neu auf, drei sind dazugekommen.
- **Jede Rolle in jeder Stufe** öffnet alle Seiten, das ist jetzt ein Test. Ein Fall ändert sich durch das Ansehen nicht.
- **Ältere Fassungen:** 1.297.1 und 1.310.0 öffnen auch Fälle mit „Rückfrage“, „angesehen“ und „Duplikat“. **Speichert man sie dort, geht der Status verloren**, denn die alten kennen ihn nicht. Alles andere bleibt. An veröffentlichten Fassungen lässt sich das nicht mehr ändern.

**Nicht geprüft:** Die Übersetzungen hat eine KI geschrieben. Ein Muttersprachler hat sie nicht gelesen, am unsichersten ist Walisisch.

Nächste freie Nummer: G343.
