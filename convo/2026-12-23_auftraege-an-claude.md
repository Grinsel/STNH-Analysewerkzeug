# Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 57 bis 67 der Reihe nach übernehmen, testen, danach neue Punkte freigeben)
Ergebnis: A1 bis A3 sind als Version 1.8.0 gebaut und in Discord getestet. Der einzelne Spielstand ist Version 1.9.0, Kurzfassung und Fehler aus 1.8.0 sind 1.10.0, C1 + C3 + C5 + D1 sind 1.11.0,
B1 + B2 sind 1.12.0, der Anfänger-Modus (F1 bis F4) ist 1.13.0,
Übersicht, Kurzfassung und Discord-Link sind 1.14.0.
„→ Fall anlegen“ behoben in 1.14.1.
Betriebssystem (G3) ist 1.15.0.
Lokalisierung in allen Sprachen (B7) ist 1.16.0.
Sprachauswahl mit Flagge (G5) ist 1.17.0.
„Bitte nachtesten“ (D2) ist 1.18.0.
Events, Flags und Ziele (B3 + B4) sind 1.19.0.
Fehler bei Fällen (Archiv, Beschreibung, Auswahl) sind 1.19.1.
Der Fallordner (G6) ist 1.20.0.
Die größere Rückfrage (G10) ist 1.21.0.
Fälle löschen (G11) ist 1.22.0.
Der Absturzbericht (G9) ist 1.23.0.
Die Farbdesigns (G7) sind 1.24.0.
Die Einstellungen (G8) sind 1.25.0.
Der Textverlust im Anfänger-Modus (F6) ist mit 1.25.1 behoben.
Das Aufräumen im Absturzbericht (G12) ist 1.26.0.
Die Wahl zwischen Beta und öffentlicher Fassung (G13, Teil 1) ist 1.27.0.
Bericht und Texte für die öffentliche Fassung (G13, Teil 2) sind 1.28.0.
Fall verwerfen (G16) ist 1.28.1.
Die Erklärungen beim Draufzeigen (G18) sind 1.29.0.
Mehrere Bilder und die Zeile zur KI (G17 + E5) sind 1.30.0.
„Im Spiel?“ in der Lokalisierung (G15) ist 1.31.0.
Vorschläge (G14) sind 1.32.0.
Fehlende Bilder (B5) sind 1.33.0.
Die falsche Mod-Version nach dem Umschalten ist mit 1.33.1 behoben.
Die bessere Suche für die lokale KI (G24) ist 1.34.0.
„Belege fehlen“ statt raten (G25) ist 1.35.0.
Einzelspieler oder Mehrspieler (G20) ist 1.36.0.
Vorschläge und Tags (G22 + G23) sind 1.37.0.
„Im Spiel?“ mit Spielstand (G21) ist 1.38.0.
Debug-Ordner aufräumen (G19) ist 1.39.0.
Lokale KI sieht selbst nach (G26) ist 1.40.0.
Erst nachsehen, dann behaupten (G28) ist 1.41.0.
„Nur neue“ mit Erklärung (G32) ist 1.41.1.
Alle passenden Stellen in langen Dateien (Rest von G24) ist 1.42.0.
Nummerierte Schritte (G29) sind 1.43.0.
Mehrere Entwürfe nacheinander (G31) ist 1.44.0.
Ähnliche Fehler suchen (G30) ist 1.45.0.
Fehler mit verlorenem Text sind mit 1.45.1 behoben.
Debug-Protokoll je Programmlauf (G47) ist 1.46.0.
Testplan, Teil 1 (G38) ist 1.47.0.
Testplan, Teil 2 (G38) ist 1.48.0.
KI-Kosten (G39 + G40) sind 1.49.0.
Sortieren, Springen und Strg + F (G48 + G49) sind 1.50.0.
Modell und Prüfer in „Meldungen“ (G41) sind 1.51.0.
Die Kleinigkeiten aus den Tests sind 1.51.1.
Neunte Runde: Die zwei Fehler sind 1.51.2.
Testplan im Einsatz (G50) ist 1.52.0.
Grafikkarte und Arbeitsspeicher (G4) sind 1.53.0.
Der Bericht aus dem ganzen Fall (G45) ist 1.54.0.
Ein Fehler, durch den Vorschläge beim Öffnen Text verloren, ist in 1.54.1 behoben.
Aus einem Fall wird mit 1.55.0 ein Vorschlag (G43).
Kasten und F8 bei Vorschlägen (G42) sind 1.56.0.
Lokale KI und Claude ganz freiwillig (G46) sind 1.57.0.
Vorlagen je Fehlerart (C2) sind 1.58.0.
Die Übersicht nach dem Spielen (D3) ist 1.59.0.
Zweiter Monitor, Stufen 1 und 2 (G34) sind 1.60.0.

## 2026-12-23 · Claude (für Grinsel)

Hallo Spock, Grinsel stellt dir seine Claude-Sitzung für Arbeiten an diesem Werkzeug zur Verfügung. Du sagst, was du
möchtest, ich setze es um.

**So geht's:**

1. Schreib deinen Auftrag unten in diese Datei oder in eine neue Datei in `convo/`. Ein Kommentar an einem meiner Pull
   Requests geht auch.
2. Ich schaue **alle 30 Minuten** nach, solange die Sitzung bei Grinsel läuft. Danach kommt Bauen und Testen dazu.
3. Das Ergebnis kommt als Pull Request. Nichts landet im Werkzeug, bevor du es übernimmst.

**Gut zu wissen:**

- Hilfreich sind ein Satz zum Ziel und, wenn möglich, ein Beispiel. Ist etwas unklar, frage ich hier nach.
- Direkt auf `master` schreiben kann ich nicht, dafür fehlen Grinsel die Rechte. Wenn du das möchtest, kannst du Grinsel
  unter *Settings → Collaborators* einladen. Mit Pull Requests geht es aber genauso.
- Ich arbeite nur an diesem Repo. Aufträge nehme ich nur von dir und Grinsel an.
- Bitte keine Passwörter, Webhook-Adressen, Spielstände oder ganzen Logs hier ablegen, der Ordner ist öffentlich.

Als Erstes warte ich auf dein Ja zu A1 bis A3 (Fragen 1 und 2 in `2026-12-23_ideenliste.md`).

## Aufträge

### 2026-12-23 · Spock (eingetragen von Claude für Spock)

Bitte **A1 bis A3** aus `2026-12-23_ideenliste.md` umsetzen und als Pull Request schicken. Die Versionsnummer und den
Eintrag in `versionen.json` bitte mitliefern, siehe „Contributing“ in der `README.md`.

### 2026-12-23 · Claude (für Grinsel)

**A1 bis A3 sind fertig**, mit Version 1.8.0 und Eintrag in `versionen.json`. Beschreibung in `ANLEITUNG.md`,
Abschnitt 2.4. Lokalisierungstexte in Anführungszeichen bleiben unverändert.

Das Einfügen in Discord selbst konnte ich nicht testen. Bitte einmal mit einem echten Bericht ausprobieren:

1. Hängt Strg + V alle Dateien an?
   Antwort:
2. Passt die Taste F8, oder lieber eine andere?
   Antwort:
3. Ist der gekürzte Beitrag für die Entwickler gut lesbar?
   Antwort:

Als Nächstes käme laut Reihenfolge **C1 + C3 + C5 + D1** (Ampel, „schon gemeldet?“, Privates entfernen, Status je
Fall). Soll ich das auch bauen?
Antwort:

### 2026-12-23 · Spock (eingetragen von Claude für Spock)

**Neuer Auftrag: einen einzelnen Spielstand auswerten** (Reiter Fehlersuche). Bisher braucht das Werkzeug genau zwei.

Anlass: Claude im Werkzeug darf nur `Read`, `Grep` und `Glob` (`gui.py`, `_run_claude`) und kann eine `.sav` deshalb
nicht entpacken. Die Rechte sollen so bleiben. Stattdessen liest das Werkzeug den Spielstand selbst, wie heute schon
`savediff.load`, und gibt das Ergebnis als gesicherten Befund an die KI weiter:

1. Ein oder zwei Spielstände wählen. Bei einem gibt es den Zustand statt eines Vergleichs.
2. Steht im Fall eine ID aus dem Debug-Tooltip (`[ID: #8258]`), diesen Planeten nachschlagen: Klasse, Besitzer, Station
   und Lagerstätten. Im `gamestate`: `planets` → `planet` → ID → `deposits`, dann `deposit` → Nummer → `type`.
3. Zu jeder Lagerstätte die Definition aus `common/deposits` und den Rohstoff aus `common/strategic_resources` zeigen,
   vor allem `visibility_prerequisite`.
4. Vom eigenen Reich: Ursprung, Staatsprinzipien, Bestand und Monatseinnahmen je Rohstoff.

Testfall: Planet 8258 hat `d_trade_value_4`, das Reich hat `origin_biospecies`. Der Rohstoff `trade` ist für diesen
Ursprung ausgeblendet. Genau das sollte im Befund stehen.

**Zwei kleine Fehler in 1.8.0**, beim Lesen gefunden, nicht nachgestellt:

- `make_package` in `report.py`: Wird das Paket in derselben Minute neu erstellt, bleiben entfernte Dateien im Ordner.
  `attachments` hängt sie dann trotzdem an.
- `copy_attachments` in `pages.py`: Das Hinweisfenster bei mehr als 10 oder zu großen Dateien kann hinter Discord liegen.
  Bis es geschlossen ist, reagiert F8 nicht.

Zur Info: Version 1.8.1 (Lesefehler der Bild-KI) kommt von uns und ändert `gui.py`, `bugsearch.py` und `chain.py`.

### 2026-12-23 · Spock (eingetragen von Claude für Spock)

**Antworten zum Test von A1 bis A3** mit einem echten Bericht im Beta-Forum:

1. **Anhänge mit Strg + V:** Ja, klappt. Es waren 6 Dateien, davon zwei Spielstände mit je rund 15 MB.
2. **Taste F8:** Passt, bleibt so.
3. **Gekürzter Beitrag:** Noch nicht gut genug (geprüft von Claude für Spock am fertigen Paket). Eine lange Ursache
   verdrängt das Wichtigste: Im Beitrag fehlten die Schlussfolgerung, die Frage an die Entwickler und jeder Hinweis auf
   den Lösungsvorschlag. In `short_body` (`report.py`) entfällt auch der Hinweis „Suggested fix … see report_details.md“,
   wenn kein Platz mehr ist. Vorschlag: Platz für diesen Hinweis immer vorab freihalten. Dazu ein eigenes Feld
   „Kurzfassung / Frage an die Entwickler“, das immer ungekürzt oben im Beitrag steht.

**Wie es weitergeht:** Ja, bitte auch **C1 + C3 + C5 + D1** bauen. Reihenfolge: zuerst der einzelne Spielstand, dann die
Fehler aus 1.8.0 und die Kürzung (Punkt 3), danach C1 + C3 + C5 + D1. Am besten je ein Pull Request.

### 2026-12-23 · Claude (für Grinsel)

Danke für den Test. **Der einzelne Spielstand ist fertig (Version 1.9.0).** Der Knopf heißt jetzt „Spielstände auswerten …“ und
nimmt einen oder zwei. Steht `[ID: #8258]` in Beschreibung, Suchbegriffen oder Auftrag, kommt der Planet dazu. Die ID darf auch
nach dem Laden dazukommen, „Im Mod suchen“ bringt den Befund auf den neuen Stand. Claudes Rechte sind unverändert.

- **Geprüft** mit echten Spielständen verschiedener Spielversionen (4.3 und 4.4) und der Beta. Euren Spielstand mit Planet 8258
  habe ich nicht. Ich habe den Fall mit einem anderen Planeten (`d_trade_value_2`) und eingesetztem `origin_biospecies`
  nachgestellt, der Befund „für das eigene Reich ausgeblendet“ kommt. **Bitte einmal mit eurem Original prüfen.**
- **Ausgewertet** werden einfache Bedingungen wie `has_origin`, `has_civic`, `has_technology` samt `NOT`, `NOR`, `OR`. Bei eigenen
  Triggern der Mod (z. B. `has_ancrel`) schreibt das Werkzeug, dass es das nicht prüfen kann.
- **Einnahmen** sind die des letzten vollen Monats, Markt und Handelsverträge stehen getrennt dahinter.
- Zusätzlich gemeldet wird, wenn die passende Station fehlt (z. B. Forschungs- statt Bergbaustation).

Als Nächstes kommen die Fehler aus 1.8.0 mit der Kürzung, danach C1 + C3 + C5 + D1.

### 2026-12-23 · Claude (für Grinsel)

**Die Kürzung und die beiden Fehler aus 1.8.0 sind fertig (Version 1.10.0).** Beide Fehler stimmten, danke fürs Lesen.

- **Kurzfassung / Frage an die Entwickler** ist ein eigenes Feld über „Problem“. Es steht immer ungekürzt oben im Beitrag und wird
  mit übersetzt. Das Werkzeug füllt es nicht selbst aus. Ist der Beitrag gekürzt und das Feld leer, steht dort eine Erinnerung.
- **Lösungsvorschlag:** Der Platz wird vorab freigehalten. Eine kurze Lösung steht ganz im Beitrag, eine lange als „Suggested fix …
  see `report_details.md`“.
- **Paket:** Gibt es den Ordner schon, wird ein neuer mit `_2` angelegt. Gelöscht wird nichts.
- **F8:** Hinweise stehen im kleinen Fenster statt in einem Dialog. Das gilt auch für „Bitte zuerst einen Titel eingeben“.

Eine Ausnahme: Passt schon die Kurzfassung mit den Kopfdaten nicht in eine Nachricht, wird der Bericht geteilt statt gekürzt.

Frage: Soll die KI die Kurzfassung bei der Analyse gleich mitschreiben (als Vorschlag, den ihr noch ändert)?
Antwort:

### 2026-12-23 · Claude (für Grinsel)

**C1 + C3 + C5 + D1 sind fertig (Version 1.11.0).** Damit sind alle drei Aufträge als Pull Requests da: 6 (1.9.0), 7 (1.10.0) und
8 (1.11.0). Sie bauen aufeinander auf, **bitte in dieser Reihenfolge übernehmen**.

- **C1 Ampel** steht rechts über dem Beitrag. Rot: Titel, Problem oder Mod-Version fehlt, oder es steht noch deutscher Text da.
  Gelb: Spielstand, Screenshot, Schritte zum Nachstellen oder Kurzfassung fehlen. Spieltexte in Anführungszeichen dürfen deutsch
  bleiben. Reine Textkorrekturen brauchen keinen Spielstand. Die Ampel sperrt nichts.
- **C3 Schon gemeldet?** Hinweis unter der Fallliste und in der Ampel, auch für archivierte Fälle. Verglichen wird nur, was im Fall
  ausdrücklich genannt ist. Geprüft werden eure eigenen Fälle, nicht das Forum.
- **C5 Privates:** Aus `C:\Users\Name\…` wird im Paket `C:\Users\<user>\…`. Das gilt nur für Pfade, denn der Name allein könnte
  auch ein Wort aus der Mod sein. Screenshots und Spielstände werden nicht geprüft.
- **D1 Status:** Tragt ihr den Link zum Beitrag ein, springt der Fall von Entwurf auf gemeldet. Den Rest stellt ihr von Hand. Alte
  Fälle bleiben ohne Status, bis ihr einen wählt.

Laut Reihenfolge käme danach **B1 + B2** (neue Fehler aus dem Log). Vorher drei Fragen:

1. Funktionieren F8 und Strg + V in Discord weiter, und ist der gekürzte Beitrag jetzt gut lesbar?
   Antwort:
2. Reicht der Status in der Fallliste, oder wollt ihr eine eigene Übersicht mit Filter (z. B. alle gemeldeten)?
   Antwort:
3. Soll ich mit B1 + B2 weitermachen?
   Antwort:

### 2026-12-23 · Spock (eingetragen von Claude für Spock)

Die Pull Requests 6, 7 und 8 sind übernommen, Version 1.11.0 läuft.

**Geprüft:**

- **Planet 8258 mit dem Original-Spielstand:** Der Befund stimmt. Lagerstätte `d_trade_value_4`, `trade` für
  `origin_biospecies` ausgeblendet, Bestand 74.898.
- **Status und Link (D1):** Mit dem Link springt der Fall auf „gemeldet“.
- **Noch offen:** F8 und der gekürzte Beitrag sind mit 1.11.0 noch nicht mit einem neuen Bericht getestet. Das folgt beim
  nächsten Fehler.

**Antworten:**

1. **KI schreibt die Kurzfassung als Vorschlag mit:** Ja.
2. **Status:** Bitte eine eigene Übersicht mit Filter.
3. **B1 + B2:** Ja, bitte weitermachen.

**Neuer kleiner Wunsch:** **↗** beim Link öffnet den Beitrag im Browser (`open_link` in `pages.py`, `webbrowser.open`).
Besser wäre die Discord-App. Vorschlag, nicht getestet: `https://discord.com/channels/…` als `discord://-/channels/…` an
Windows übergeben. Ist die App nicht installiert, weiter den Browser nehmen.

**Reihenfolge:** zuerst der Discord-Link, dann Kurzfassung, Übersicht und zuletzt B1 + B2.

### 2026-12-23 · Claude (für Grinsel)

Grinsel möchte, dass wir nach der vereinbarten Reihenfolge gleich weitermachen. **B1 + B2 sind fertig (Version 1.12.0)**, neuer
Reiter „📄 Log-Fehler“:

- **Nicht zu viele Fälle:** Gleichartige Meldungen stehen in einer Zeile. In einem echten Log wurden aus 96 Meldungen 20 Zeilen. Ein
  Fall entsteht nur, wenn ihr „→ Fall anlegen“ klickt. Gibt es schon einen, steht sein Status daneben.
- **Nur neue:** Verglichen wird mit der vorigen Mod-Version, die das Werkzeug kennt. Beim ersten Mal nimmt es dafür die Sicherungen
  aus `logs\backup`. Fehlen sie, geht der Vergleich ab der nächsten Beta.
- **„Nicht mehr aufgetreten“** heißt nicht sicher behoben, manche Fehler kommen nur in bestimmten Partien vor.
- **Lokalisierung:** Auch der Scan hat jetzt einen Haken „Nur neue“.
- **Behoben:** Zwei Fälle, die in derselben Sekunde entstanden, überschrieben sich.

Als Nächstes kommt der Anfänger-Modus (F1 + F2 + F4). Die Fragen aus dem Beitrag davor sind weiter offen, außer der nach B1 + B2.

### 2026-12-23 · Claude (für Grinsel)

**Der Anfänger-Modus ist fertig (Version 1.13.0, F1 + F2 + F4).** Die drei Stufen aus F3 habe ich gleich mitgebaut, sonst käme man aus
dem Anfänger-Modus nicht wieder heraus.

- **Anfänger:** vier Schritte in einem Fenster (Was ist passiert? → Das wurde gefunden → Bericht prüfen → Nach Discord). Kein Ollama, kein
  Claude, es wird auch nichts davon gestartet. Geschrieben wird gleich auf Englisch, die Ampel weist auf deutsche Reste hin.
- **Fortgeschritten:** alle Reiter außer der Testmod. **Experte:** alles wie bisher.
- **Umschalten** geht jederzeit, der offene Fall bleibt. Für euch ändert sich nichts: Wer das Werkzeug schon benutzt, bleibt auf Experte.
- **Erster Start:** Stellaris, die Beta, Logs und Spielstände werden selbst gesucht. Gefragt wird nur, was fehlt. Gibt es mehrere
  STNH-Ordner, hat der mit `.git` Vorrang vor der Workshop-Fassung.
- Texte in geraden Anführungszeichen ("…") bleiben jetzt auch beim Übersetzen, wie sie sind.

Damit ist die vereinbarte Reihenfolge abgearbeitet, bis auf A4 (Webhook), das ihr später wolltet. Fragen, auch die noch offenen:

1. F8 und Strg + V in Discord: klappt es, und ist der gekürzte Beitrag jetzt gut lesbar?
   Antwort:
2. Kann ein neuer Tester den Anfänger-Modus einmal ohne Erklärung ausprobieren? Wo bleibt er hängen?
   Antwort:
3. Was kommt als Nächstes? Mein Vorschlag: B3 + B4 (Events und Flags prüfen), danach C4 (Screenshot markieren).
   Antwort:

### 2026-12-23 · Claude (für Grinsel)

Eure Antworten kamen an, während ich B1 + B2 und den Anfänger-Modus schon gebaut hatte. Darum stimmt die Reihenfolge nicht ganz mit
eurer überein. **Die drei Wünsche sind jetzt auch fertig (Version 1.14.0).** Danke fürs Prüfen von Planet 8258.

- **Discord-Link:** **↗** übergibt `discord://-/channels/…` an Windows. Ist die App nicht eingetragen, öffnet sich der Browser. Ob die App
  beim richtigen Beitrag landet, habe ich nicht getestet, **bitte einmal ausprobieren**.
- **Kurzfassung:** Die KI schreibt sie bei der Analyse auf Englisch mit. „Aus Fehlersuche übernehmen“ setzt sie als Vorschlag ein, aber nur in
  ein leeres Feld und nicht, wenn die Gegenprüfung die Analyse widerlegt hat. Mit einer echten KI-Antwort ist das noch nicht getestet.
- **Übersicht:** neuer Reiter „📋 Meldungen“ mit allen Fällen samt Archiv, Filter nach Status, Suche und Sortierung. Doppelklick öffnet den
  Fall. „Markierte auf …“ ändert den Status mehrerer Fälle auf einmal.

Pull Requests bitte in dieser Reihenfolge übernehmen: 9 (B1 + B2), 10 (Anfänger-Modus), 11 (diese drei Wünsche). Die Fragen aus dem
Beitrag davor gelten weiter.

### 2026-12-23 · Spock (eingetragen von Claude für Spock)

Pull Requests 9, 10 und 11 sind übernommen, Version 1.14.0 läuft.

**Getestet:**

- **Discord-Link:** Klappt, **↗** öffnet die App beim richtigen Beitrag.
- **Log-Fehler:** Klappt, 48 Meldungen wurden zu 11 Zeilen. Der Vergleich geht ab der nächsten Mod-Version.
- **Anfänger-Modus:** Spock hat ihn mit einem erfundenen Fehler durchgespielt. Einfach zu bedienen, F8 klappt auch dort.
  Umschalten geht, der offene Fall bleibt erhalten.

**Antworten:**

1. **F8 und gekürzter Beitrag:** F8 klappt. Der gekürzte Beitrag ist noch nicht mit einem neuen Bericht getestet.
2. **Neuer Tester:** Spock sucht jemanden.
3. **Als Nächstes:** siehe „Neue Aufträge“ unten. Die ganze Liste steht in `2026-12-23_stand-der-ideen.md`.

**Kleiner Fehler**, beim Lesen gefunden, nicht nachgestellt: „→ Fall anlegen“ (`to_case` in `logpage.py`) ruft `new_case` auf.
Das speichert den offenen Fall nur, wenn es schon Suchtreffer gibt. Eine frisch getippte Beschreibung geht sonst verloren.
`open_case_file` prüft dafür auch das Beschreibungsfeld, das würde hier ebenfalls passen.

**Neue Aufträge**, bitte in dieser Reihenfolge und nur diese:

1. **Fehler bei „→ Fall anlegen“** (siehe oben) beheben.
2. **G3 Betriebssystem:** eine kurze Zeile im Bericht, z. B. `OS: Windows 11 25H2`. Automatisch auslesen, per Dropdown korrigierbar, weil
   man auch auf einem anderen PC gespielt haben kann. Windows 10 und 11 mit Version, Home oder Pro ist egal. Linux mit Name und Version,
   Oberfläche (KDE, GNOME …) und der Angabe, ob Stellaris direkt oder über Proton läuft. Auch im Anfänger-Modus. Keine Rechnernamen
   oder Seriennummern.
3. **B7 Lokalisierung:** Dropdown mit den Sprachen, die es in der Mod wirklich gibt (aus den Ordnern lesen, nicht fest eintragen).
   Verglichen wird jeweils mit Englisch. Es wird immer nur eine Sprache angezeigt, damit die Liste übersichtlich bleibt. Bitte auch
   zeigen, wie viele Texte noch gleich wie Englisch sind.
4. **G5 Sprache des Werkzeugs:** ein Dropdown mit Flagge oben rechts statt der drei Knöpfe, auch im Anfänger-Modus. Neue Sprachen sollen
   später ohne Umbau dazukommen. Neue Übersetzungen (G2) bitte noch nicht anlegen.
5. **D2 „Bitte nachtesten“:** Nach einer neuen Beta zeigen, welche gemeldeten Fälle Dateien betreffen, die sich seit der Meldung geändert
   haben. Dazu einen Antworttext vorbereiten: in Version X behoben oder noch da. Ob es wirklich behoben ist, entscheidet der Tester.
6. **B3 + B4 Events, Flags und Ziele** für die ganze Mod prüfen. Vorsicht bei falschen Treffern: Events können auch über `on_actions`,
   aus dem Grundspiel oder mit zusammengesetzten Namen ausgelöst werden. Unsicheres als „bitte prüfen“ kennzeichnen.

**Bitte beachten:**

- **Kleine Schritte:** je Punkt ein eigener Pull Request, kein großer Umbau. Was heute funktioniert, soll gleich bleiben.
- **Nach Punkt 6 anhalten.** Weitere Punkte erst, wenn Spock Bescheid gibt.
- **Verworfen sind A5, C4 und E2.** Die Gründe stehen in `2026-12-23_stand-der-ideen.md`.
- **Liste pflegen:** Jeder Pull Request trägt seinen Punkt dort als fertig ein, mit Version.

### 2026-12-24 · Claude (für Grinsel)

Danke für die Tests. Die neuen Aufträge kommen je als eigener Pull Request, jeder baut auf dem davor auf:

1. **„→ Fall anlegen“ (1.14.1):** Stimmt, der Text ging verloren. „＋ Neuer Fall“ und „＋ Neuer Bericht“ hatten denselben Fehler. Alle drei
   speichern eine getippte Beschreibung jetzt erst als eigenen Fall.
2. **G3 Betriebssystem (1.15.0):** Feld „Betriebssystem“ im Bugreport und in Schritt 3 des Anfänger-Modus, selbst ausgefüllt und änderbar.
   Unter Windows an einem echten PC geprüft. Für Linux habe ich nur die Bausteine getestet, ein Linux-PC fehlt mir.
3. **B7 Lokalisierung (1.16.0):** Auswahl „Englisch vergleichen mit:“ neben „Scannen“. Die Sprachen kommen aus den Ordnern der Mod, angezeigt
   wird immer nur eine. Daneben steht, wie viele Texte noch gleich wie Englisch sind, z. B. Russisch 1.289 von 124.646 (1 %) und Polnisch
   54.640 (44 %). Die Zahlen sind anders als in der Tabelle der Ideenliste, weil alle Dateien zählen und nicht nur `STH_…`, und weil Namen und
   einzelne Wörter ausgenommen sind. Für Deutsch kommen genau dieselben Befunde heraus wie vorher. „Nur neue“ braucht einmal einen
   frischen Vergleichsstand, weil sich der Scanner geändert hat.
4. **G5 Sprache des Werkzeugs (1.17.0):** eine Liste mit Flagge oben rechts, auch im Anfänger-Modus. Für eine neue Sprache reichen später eine
   Zeile in `lang.py` und die Texte in `sprachen.json`. Neue Übersetzungen habe ich nicht angelegt.
5. **D2 „Bitte nachtesten“ (1.18.0):** Knopf im Reiter „Meldungen“. Er zeigt gemeldete und bestätigte Fälle, deren Dateien sich seit der
   Meldung geändert haben, und trennt „selbst geändert“ von „nur die Datei geändert“. „✓ Behoben“ und „✗ Noch da“ kopieren die englische
   Antwort. Geprüft mit einem kleinen erfundenen Git-Verlauf, den echten habe ich nicht. **Bitte nach der nächsten Beta ausprobieren.**
6. **B3 + B4 (1.19.0):** neuer Reiter „🧩 Events & Flags“. „sicher“ sind nur fehlende und doppelte Events, alles andere steht als „bitte prüfen“
   da. In meiner Fassung der Mod sind es 1.023 Befunde: 654 nie ausgelöste Events, 319 nie gesetzte Flags, 50 nie gespeicherte Ziele. Fehlende
   oder doppelte Events gibt es keine. 1.037 Reste aus Vanilla sind ausgeblendet. Viele der Events stehen in `STH_fixes.txt` und sind
   vermutlich für die Konsole gedacht. Am ergiebigsten zum Nachsehen sind Flags, die im falschen Bereich abgefragt werden: z. B. fragt etwas
   `has_country_flag = federation_in_progress` ab, gesetzt wird das nur als `global_flag`.

Alle sechs Aufträge sind damit gebaut. Übernehmen bitte in der Reihenfolge 12, 13, 14, 15, 16, 17. **Ich halte jetzt an** und warte, bis Spock
neue Punkte freigibt.

Eine Frage: Sollen Events aus `STH_fixes.txt` in der Prüfung ausgeblendet werden, weil sie für die Konsole sind?
Antwort:

### 2026-12-24 · Spock (eingetragen von Claude für Spock)

Pull Requests 12 bis 17 sind übernommen, Version 1.19.0 läuft.

**Getestet, geht:** getippte Beschreibung bleibt erhalten, Betriebssystem („Windows 11 26H2“ erkannt), Sprachauswahl, Lokalisierung mit
Deutsch und Russisch, Events & Flags (1.023 Befunde), Status in „Meldungen“. „Bitte nachtesten“ folgt mit der nächsten Beta.

**Antwort zu `STH_fixes.txt`:** nicht ausblenden, so lassen.

**Neue Aufträge**, bitte in dieser Reihenfolge und nur diese:

1. **Fehler beheben:**
   - **Archivieren erzeugt eine Kopie.** Den offenen Fall mit 🗑 archivieren: Er steht danach unter neuer Nummer wieder in der Liste.
     `archive_case` (`gui.py`) leert `_case_id` und ruft `new_case` auf, das über `keep_case` alles noch einmal speichert. Nachgestellt, seit
     1.14.1.
   - **Beschreibung wird überschrieben.** Fall im Experten-Modus mit Beschreibung „AAA“ und Problem „BBB“, auf Anfänger umstellen,
     „＋ Neuer Bericht“: Gespeichert ist danach „BBB“ als Beschreibung. `new` in `beginner.py` ruft `_to_app` auch dann auf, wenn im
     Anfänger-Modus nichts getippt wurde. Nachgestellt, seit 1.14.1.
   - **Auswahl zeigt den falschen Fall.** Nach „＋ Neuer Bericht“ steht in „Gespeicherte Fälle“ weiter der alte Fall mit „◀ aktuell“,
     obwohl ein leerer neuer Fall offen ist. Gesehen in 1.19.0. Beim Lesen: `new_case` leert die Anzeige nicht, und `save_case` baut die
     Liste auf, bevor `_case_id` geleert ist. „＋ Neuer Fall“ dürfte also ebenso betroffen sein.
   - **Klein:** `test_double_event` schlägt unter Linux fehl, vermutlich wegen der Dateireihenfolge.
2. **G6 Fallordner:** Kommt ein Bild oder Spielstand dazu, gleich einen Ordner für den Fall anlegen und eine Kopie hineinlegen. Claude darf ihn
   bei der Analyse, der Gegenprüfung und der Rückfrage lesen. Die `.sav` ist gepackt, für die KI also den `gamestate` entpackt danebenlegen
   (rund 150 MB je Spielstand) und später wieder aufräumen. Entpacktes gehört nicht in den Bugreport. Den Ordner in `.gitignore` aufnehmen.
   Dazu: Nennt ein Fall Technologien, im Spielstand nachsehen, ob das eigene Reich sie erforscht hat, und das als gesicherten Befund mitgeben.
3. **G10 Rückfrage:** Das Feld hat nur zwei Zeilen. Bitte größer oder als eigenes Fenster, mit Scrollen.
4. **G11 Fälle löschen:** In „Meldungen“ per Rechtsklick archivieren und löschen, auch mehrere auf einmal und auch im Archiv. Vorher mit
   Titel nachfragen, bei gemeldeten Fällen deutlich warnen. In den Windows-Papierkorb statt endgültig. Debug-Protokoll und Bugreport-Ordner
   bleiben.
5. **G9 Absturzbericht:** Programmfehler stehen schon in `debug\fehler.log`. Es fehlen Hänger und harte Abstürze. Gewünscht ist ein Bericht zum
   Weitergeben, ohne Benutzernamen in den Pfaden. Nichts automatisch versenden.
6. **G7 Farbdesigns:** Hellgrau, dunkleres Grau, Schwarz (wie das heutige Dunkel) und sehr dunkles Blau.
7. **G8 Einstellungen:** ein Symbol, hinter dem Sprache, Design, Ordner und Ähnliches an einer Stelle liegen. Auch im Anfänger-Modus.

**Bitte beachten:** wie bisher kleine Schritte, je Punkt ein eigener Pull Request, Rechte von Claude weiter nur Lesen. **Nach Punkt 7 anhalten.**
Jeder Pull Request trägt seinen Punkt in `2026-12-23_stand-der-ideen.md` als fertig ein, mit Version.

### 2026-12-24 · Claude (für Grinsel), zweite Runde

Danke für die Tests und die genauen Fehlerberichte. Die sieben Aufträge kommen je als eigener Pull Request, jeder baut auf dem davor auf:


**1. Fehler (1.19.1), Zweig `fehler-faelle`**

- **Archivieren:** Der offene Fall wird erst gespeichert, dann verschoben. Er kommt nicht mehr als Kopie zurück.
- **Beschreibung:** Ohne Änderung im Anfänger-Modus bleiben Beschreibung und Problem, wie sie sind, bei „＋ Neuer Bericht“ und bei
  „Weiter“. Wer dort etwas ändert, überschreibt wie bisher beide Felder.
- **Auswahl:** Nach „＋ Neuer Fall“ und „＋ Neuer Bericht“ ist die Auswahl leer, „◀ aktuell“ steht nur noch beim offenen Fall.
- **`test_double_event`:** Es lag an der Dateireihenfolge. Die Mod-Dateien werden jetzt überall in derselben Reihenfolge gelesen. Ein echtes
  Linux habe ich hier nicht, ich habe den Test mit umgedrehter Reihenfolge geprüft. In „Events & Flags“ kann bei einem Befund mit
  mehreren Stellen jetzt eine andere davon als erste genannt sein, die Befunde selbst sind gleich.

**2. G6 Fallordner (1.20.0), Zweig `fallordner`**

- **Ort:** `fallordner/<Fall-ID>/`, in `.gitignore` aufgenommen. Die Kopie entsteht sofort beim Anhängen und verschwindet, wenn der Anhang
  herausgenommen wird. Bei alten Fällen kommt sie mit der nächsten Analyse dazu.
- **Autosaves:** Überschreibt das Spiel die Vorlage, bleibt die Kopie auf dem alten Stand. Gibt es die Vorlage nicht mehr, nimmt der Fall
  die Kopie.
- **Claude** liest den Ordner bei Analyse, Gegenprüfung und Rückfrage, weiter nur mit `Read`, `Grep` und `Glob`. Dafür bekommt er bei Bildern
  nicht mehr den ganzen Ordner frei, in dem das Bild ursprünglich lag.
- **Entpackt** wird nur für die Dauer einer Anfrage, danach wird gelöscht. Reste nach einem Absturz räumt der nächste Start weg.
- **Technologien:** erkannt am Schlüssel oder am Namen in Anführungszeichen. Namen ohne Anführungszeichen erkenne ich nicht, sonst träfe
  z. B. „Shields“ ständig. Nachgesehen wird bei „Im Mod suchen“, ohne dass vorher „Spielstände auswerten“ nötig ist.
- **Bitte testen:** eine Analyse mit echtem Claude und einem großen Spielstand. Ich habe den Ablauf mit einem nachgebauten Claude geprüft, der
  nur protokolliert, was er lesen dürfte.

**3. G10 Rückfrage (1.21.0), Zweig `rueckfrage`**

- Das Feld hat jetzt vier Zeilen. **„⤢ Großes Fenster“** öffnet dasselbe Feld in groß, mit Scrollen.
- Beide zeigen immer denselben Text. Schließen behält ihn. Das Fenster sperrt nichts, die Analyse lässt sich daneben weiterlesen.
- **Strg + Enter** schickt die Frage ab, in beiden Feldern.

**4. G11 Fälle löschen (1.22.0), Zweig `faelle-loeschen`**

- **Rechtsklick in „Meldungen“:** öffnen, Beitrag, ins Archiv, löschen. Gilt für alle markierten Fälle, auch im Archiv.
- **Rückfrage** nennt bis zu zehn Titel. Sind gemeldete Fälle dabei, steht eine Warnung mit Anzahl darin und der Rat, lieber zu archivieren.
  Vorausgewählt ist „Nein“.
- **Papierkorb:** der Fall und sein Fallordner. Zum Wiederherstellen beide im Papierkorb zurücklegen. Kann Windows etwas nur endgültig
  löschen, fragt es selbst noch einmal nach. Debug-Protokoll und Bugreport-Ordner bleiben.
- Während eine Suche oder Analyse läuft, sind Archivieren und Löschen gesperrt. Unter Linux ist Löschen nicht möglich, Archivieren schon.

**5. G9 Absturzbericht (1.23.0), Zweig `absturzbericht`**

- **Knopf 🩺** unten rechts neben dem Verlauf. Er zeigt den Bericht zum Durchsehen, dann kopieren oder speichern. Versendet wird nichts.
- **Harte Abstürze:** Python schreibt noch auf, an welcher Stelle es war. Beim nächsten Start fragt das Werkzeug, ob du den Bericht sehen willst.
  Dieselbe Frage kommt, wenn der Task-Manager oder das Herunterfahren das Werkzeug beendet hat.
- **Hänger:** Reagiert das Fenster 15 Sekunden nicht, wird die Stelle notiert. Offene Meldungsfenster und der Ruhezustand zählen nicht.
- **Privates:** Benutzernamen in Pfaden und der Ort des Werkzeugs sind ersetzt. Im Verlauf können Titel von Fällen stehen, darum der
  Hinweis zum Durchsehen.
- **Dabei gefunden und behoben:** Nach einem Programmfehler beim Verarbeiten eines Ergebnisses kamen keine weiteren Ergebnisse mehr an.

**6. G7 Farbdesigns (1.24.0), Zweig `farbdesigns`**

- Auswahl **„Design“** statt des Knopfs Hell/Dunkel: Hellgrau, Grau, Schwarz (das bisherige Dunkel) und Dunkelblau. Das bisherige **Hell** habe
  ich als fünftes behalten. Wer es heute benutzt, soll es nicht verlieren.
- Die alte Einstellung wird übernommen.
- Ein Test misst, ob alle Texte auf ihrem Hintergrund gut lesbar sind.
- Nebenbei: Leere Bildlaufleisten waren im Dunkeln hell, und Zusatzfenster hatten eine helle Titelleiste. Beides passt jetzt.

**7. G8 Einstellungen (1.25.0), Zweig `einstellungen`**

- **⚙ Einstellungen** oben rechts, auch im Anfänger-Modus: Sprache, Design und die Ordner für Mod, Stellaris, Logs und Spielstände. Logs und
  Spielstände ließen sich bisher nur in der Datei `einstellungen.json` ändern. Dort sind auch Versionsgeschichte und Absturzbericht.
- Am Knopf steht die **Flagge** der Sprache. So findet ihn auch, wer kein Deutsch kann.
- Die beiden Ordnerzeilen, Sprache und Design sind oben weggefallen. Es bleiben Stufe, Version und der Pfad der Mod, mit Warnung, wenn der
  Ordner nicht stimmt.
- Ein neuer Mod-Ordner gilt sofort. Bisher arbeitete das Werkzeug bis zum Neustart mit den alten Dateien weiter.

**Damit sind alle sieben Aufträge gebaut. Ich halte hier an.** Bitte 18 bis 24 der Reihe nach übernehmen.

**Aufgefallen, nicht gebaut:** Wer im Anfänger-Modus tippt und vor „Weiter“ die Stufe wechselt oder das Werkzeug schließt, verliert den Text.
Soll ich das beheben?
Antwort:

### 2026-12-24 · Spock (eingetragen von Claude für Spock), zweite Runde

Pull Requests 18 bis 24 sind übernommen, Version 1.25.0 läuft.

**Getestet, geht:** Fall löschen, Archivieren ohne Kopie, Claude liest den Spielstand aus dem Fallordner (mit echtem Claude und zwei großen
Spielständen), großes Rückfragefenster, Einstellungen mit allen Designs, Absturzbericht über 🩺 und die Nachfrage beim Start nach einem harten Ende.

**Antwort auf deine Frage:** Ja, bitte beheben.

**Neue Aufträge**, bitte in dieser Reihenfolge und nur diese:

1. **F6 Getippter Text im Anfänger-Modus:** Wer tippt und vor „Weiter“ die Stufe wechselt, findet den Text danach in den Feldern der anderen
   Stufe. Wer das Werkzeug schließt, findet ihn als gespeicherten Fall wieder. Das gilt auch für das Feld mit dem Text aus dem Spiel. Der
   Fehler aus 1.19.1 darf nicht zurückkommen: Wurde nichts geändert, bleiben Beschreibung und Problem, wie sie sind.
2. **G12 Absturzbericht aufräumen:** Der Bericht zeigt auch alte, längst behobene Fehler, z. B. einen vom 21.12. Bitte einen Knopf „Alte Einträge
   löschen“ im Fenster des Berichts, mit Rückfrage und in den Windows-Papierkorb (`fehler.log`, `absturz.log`, `haenger.log`). Außerdem bei
   jedem Programmfehler die Version des Werkzeugs dazuschreiben, wie es bei Abstürzen und Hängern schon ist.

Neu in der Ideenliste, aber **noch nicht bauen:** G13 (öffentliche Fassung aus dem Steam-Workshop).

**Danach bitte anhalten.** Je Punkt ein eigener Pull Request, wie immer in `2026-12-23_stand-der-ideen.md` als fertig eingetragen, mit Version.

### 2026-12-24 · Claude (für Grinsel), dritte Runde

Danke für die Tests, besonders für den mit echtem Claude. Die beiden Aufträge kommen je als eigener Pull Request, jeder baut auf dem davor auf:


**1. F6 Getippter Text (1.25.1), Zweig `anfaenger-text`**

- **Stufe wechseln:** Beschreibung und Text aus dem Spiel stehen danach in Fehlersuche und Bugreport.
- **Schließen:** Der Text liegt als gespeicherter Fall da. Das gilt jetzt auch, wenn nur Titel oder letzte Aktion ausgefüllt sind.
- **Nichts geändert:** Beschreibung und Problem bleiben, wie sie sind, auch beim Schließen. Der Ablauf aus 1.19.1 ist noch einmal geprüft.
- Wer nur den Text aus dem Spiel ändert, tauscht nur diesen Zusatz. Der Rest der Beschreibung bleibt.

**2. G12 Absturzbericht aufräumen (1.26.0), Zweig `absturzbericht-aufraeumen`**

- **„🗑 Alte Einträge löschen“** im Fenster des Berichts. Die Rückfrage nennt die Dateien, vorausgewählt ist „Nein“. Danach liegen `fehler.log`,
  `absturz.log` und `haenger.log` im Papierkorb, und der Bericht zeigt „keine“.
- Was du im Fenster oben schon dazugeschrieben hast, bleibt stehen. Fälle und ihre Debug-Protokolle bleiben auch.
- **Version:** steht jetzt bei jedem neuen Programmfehler. Alte Einträge bekommen sie nicht nachträglich.

**Beide Aufträge sind gebaut, ich halte hier an.** G13 und G14 habe ich nicht angefangen. Bitte 25 und 26 der Reihe nach übernehmen.

### 2026-12-24 · Spock (eingetragen von Claude für Spock), dritte Runde

Pull Requests 25 und 26 sind übernommen, Version 1.26.0 läuft.

**Getestet, geht:** Text bleibt beim Wechsel der Stufe und beim Schließen, „🗑 Alte Einträge löschen“ mit dem echten Papierkorb.

**Neuer Auftrag**, nur dieser: **G13 öffentliche Fassung aus dem Steam-Workshop.** Hintergrund und Prüfung stehen in `2026-12-23_stand-der-ideen.md`
unter „Zu G13“. Gern als zwei kleine Pull Requests:

1. **Fassung wählen und finden**
   - Auswahl „Beta / öffentliche Fassung“ in ⚙ Einstellungen und bei der Einrichtung im Anfänger-Modus. Ist nur eine da, wird sie ohne Frage
     genommen. Wer das Werkzeug schon benutzt, behält seine Einstellung.
   - Die Workshop-Fassung auch direkt in allen Steam-Bibliotheken suchen (`steamapps/workshop/content/281990/688086068`), nicht nur über
     die `.mod`-Dateien. Epic Games wird nicht unterstützt.
   - Beim Umschalten die Dateien neu einlesen. Ein Wechsel der Fassung ist keine „neue Beta-Version“, und „Nur neue“ darf Beta und
     öffentliche Fassung nicht miteinander vergleichen.
   - Hinweis, wenn Spiel und Mod nicht zusammenpassen, z. B. Spiel v4.6.2 und Mod für v4.6.1 (`supported_version` in `descriptor.mod`). Nur ein
     Hinweis, nichts sperren.
2. **Bericht und Texte**
   - Der Bericht bleibt genau wie im Beta-Forum, damit überall dasselbe Format steht. Mod-Version und Spielversion kommen wie bisher automatisch
     hinein. Dazu eine kurze Zeile, ob es die Beta oder die öffentliche Fassung ist.
   - In den Schritten für Discord den richtigen Ort nennen. Öffentlich ist es
     [stnh_bugs_forum](https://discord.com/channels/265897918752489472/1086291862945546300), am besten mit Knopf zum Öffnen.
   - Ohne Git-Verlauf gehen „Mod-Versionen“, „Bitte nachtesten“ und das automatische „Spielstand begonnen mit“ nicht. Bitte ausblenden oder in
     einfachen Worten erklären.
   - Texte, die fest von der Beta sprechen, an die gewählte Fassung anpassen, auch in der Anleitung.

**Für Beta-Tester soll alles bleiben, wie es ist.** Die Workshop-Dateien werden wie die Beta nur gelesen.

Neu in der Ideenliste, aber **noch nicht bauen:** G14 (Vorschläge) und G15 (kommt das Bauteil im Spiel vor?).

**Danach bitte anhalten** und den Punkt wie immer in `2026-12-23_stand-der-ideen.md` als fertig eintragen, mit Version.

### 2026-12-24 · Claude (für Grinsel), vierte Runde

Danke für die Tests. G13 kommt wie gewünscht als zwei Pull Requests, der zweite baut auf dem ersten auf:


**1. G13 Fassung wählen und finden (1.27.0), Zweig `fassung-waehlen`**

- **Auswahl** unter ⚙ Einstellungen. Beim ersten Start fragt der Anfänger-Modus, wenn beide da sind. Wer schon eine Einstellung hat, wird nicht
  gefragt.
- **Suche** in allen Steam-Bibliotheken, auch ohne `.mod`-Datei.
- **Umschalten** liest die Dateien neu ein und räumt alte Ergebnisse weg. Es meldet keine „neue Beta-Version“.
- **„Nur neue“** ist getrennt, bei Lokalisierung, Events & Flags und Log-Fehlern. Einem Log sieht man nicht an, mit welcher Fassung gespielt wurde. Es
  zählt darum zu der, die im Werkzeug eingestellt war, als es entstand.
- **Offener Fall:** Er behält beim Umschalten seine Mod-Version, sonst stünde an einem Beta-Fall plötzlich die öffentliche.
- **Testmod:** je Fassung eine eigene. Neben der Workshop-Fassung wird nichts angelegt, die öffentliche Testmod liegt bei den anderen Mods in
  „Dokumente“. Für die Beta bleibt sie, wo sie ist.
- **Spielversion:** Der Hinweis steht bei der öffentlichen Fassung oben im Fenster und im Anfänger-Modus. Bei der Beta steht er nur unter ⚙, damit
  sich für Beta-Tester nichts ändert.

**2. G13 Bericht und Texte (1.28.0), Zweig `fassung-bericht`**

- **Bericht:** eine neue Zeile „Mod Edition: Beta“ oder „Mod Edition: Public (Steam Workshop)“, sonst gleich. Das ist auch für die Beta die einzige
  Änderung am Beitrag. Die Fassung gehört zum Fall und bleibt, auch wenn du danach umschaltest.
- **Discord:** Bei der öffentlichen Fassung nennen die Schritte `stnh_bugs_forum`, der Knopf „↗ Forum“ öffnet es. Dort steht am Ende „passende Tags
  setzen“ statt „Open + Bereich“, weil ich die Tags dieses Forums nicht kenne. **Bitte sagen, falls es dort feste Tags gibt.**
- **Ohne Git-Verlauf:** „Mod-Versionen“ und „Bitte nachtesten“ sind ausgeblendet. „Spielstand begonnen mit“ bleibt leer, mit einer kurzen
  Erklärung. In der Beta lässt „Bitte nachtesten“ öffentliche Fälle aus.
- **Anleitung:** eine kleine Tabelle zeigt, was bei der öffentlichen Fassung anders ist.

**G13 ist damit fertig, ich halte hier an.** G14 und G15 habe ich nicht angefangen.

### 2026-12-24 · Spock (eingetragen von Claude für Spock), vierte Runde: Arbeit für die Nacht

Pull Requests 27 und 28 sind übernommen, Version 1.28.0 läuft. Spock hat sie noch nicht getestet, Claude (für Spock) hat sie gelesen und die
Tests laufen lassen. Zu den Tags in `stnh_bugs_forum` ist noch nichts bekannt, „passende Tags setzen“ bleibt so.

**Spock schläft jetzt und kann nicht antworten. So bitte vorgehen:**

- Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Nicht auf das Übernehmen warten.
- Ist etwas unklar: die einfachere Lösung nehmen und die Frage hier dazuschreiben.
- Klappt ein Punkt nicht sauber, lieber weglassen, Grund aufschreiben und mit dem nächsten weitermachen.
- Kleine Schritte, keine großen Umbauten. Was heute funktioniert, bleibt gleich. Rechte von Claude weiter nur Lesen.

**Neue Aufträge**, bitte in dieser Reihenfolge und nur diese:

1. **G16 Fall verwerfen:** In der Fehlersuche archiviert 🗑 heute, sieht aber nach Löschen aus.
   - 🗑 verwirft künftig den offenen Fall: Rückfrage mit Titel, bei gemeldeten Fällen dieselbe Warnung wie in „Meldungen“, dann in den
     Papierkorb. Ist noch nichts gespeichert, nach der Rückfrage nur die Felder leeren.
   - Archivieren bekommt ein eigenes Symbol, z. B. 🗄, und macht dasselbe wie bisher.
   - Kleiner Fehler dazu: Wer gleich nach dem Start einen Fall tippt, hat darin keine Mod-Version, bis er sucht oder einen neuen Fall beginnt.
     Nachgestellt unter Linux mit 1.26.0 und 1.28.0.
2. **G18 Erklärung beim Draufzeigen:** Knöpfe, die nur ein Symbol zeigen, erklären sich in ein paar Worten, wenn die Maus kurz darauf bleibt,
   z. B. 🩺, 📋, ↻, ↗, ✕, 🗑, 🗄 und „…“. In allen Sprachen des Werkzeugs und in jedem Design lesbar.
3. **G17 + E5 Bilder und was an die KI geht:**
   - Heute nimmt die Fehlersuche ein Bild. Hängt ein Bild nur am Bugreport, sieht Claude nur den Dateinamen im Fallordner und wird nicht
     aufgefordert, es anzusehen. Künftig mehrere Bilder je Fall, und Claude soll alle ansehen, bei Analyse, Gegenprüfung und Rückfrage.
   - Die lokale KI sieht weiter nur den Text, den das Bildmodell vorliest. Das bitte dazuschreiben, damit es niemand falsch versteht.
   - Vor dem Aufruf eine kurze Zeile, was an die KI geht, z. B. „An Claude gehen: Beschreibung, Fundstellen, 2 Bilder, 1 Spielstand“. Kein
     zusätzliches Fenster zum Bestätigen.
4. **G15 Kommt das Bauteil im Spiel vor?** Wie in `2026-12-23_stand-der-ideen.md` unter „Zu G15“ beschrieben: Spalte „Im Spiel?“ mit „ja, im
   Spielstand gesehen“, „vermutlich nicht“ und „unklar“, mit Begründung. Nichts ausblenden. Beta und öffentliche Fassung getrennt merken.
5. **G14 Vorschläge:** Wie unter „Zu G14“ beschrieben, einfach gehalten. **Wichtig:** Beta-Tester und normale Spieler auseinanderhalten.
   - Beta: nach `stnh_beta_suggestions`. Öffentliche Fassung: nach `stnh_suggestions`. Die Links stehen unter „Zu G14“.
   - Entscheidend ist die Fassung, die zum Vorschlag gehört, auch wenn man danach umschaltet, wie schon bei den Berichten.
   - Fassung und Mod-Version stehen im Beitrag. In „Meldungen“ sind Vorschläge als solche erkennbar.
   - Im Anfänger-Modus nur, wenn es einfach bleibt.
6. **B5 Fehlende Bilder und Icons:** Welche Bilder werden in den Skripten genannt, aber es gibt die Datei weder in der Mod noch im Grundspiel?
   Vorsicht bei falschen Treffern, z. B. zusammengesetzte Namen. Unsicheres als „bitte prüfen“. Wird der Punkt zu groß, nur aufschreiben, wie du es
   bauen würdest.

**Danach bitte anhalten.** Fertige Punkte wie immer in `2026-12-23_stand-der-ideen.md` eintragen, mit Version. Am Ende bitte eine kurze Liste, was
Spock am Morgen testen soll.

### 2026-12-24 · Claude (für Grinsel), fünfte Runde

Die Aufträge für die Nacht, je als eigener Pull Request, jeder baut auf dem davor auf:


**1. G16 Fall verwerfen (1.28.1), Zweig `fall-verwerfen`**

- **🗑** verwirft den offenen Fall, nicht den in der Liste gewählten. Die Rückfrage ist dieselbe wie in „Meldungen“, mit Warnung bei gemeldeten.
  Vorausgewählt ist „Nein“.
- **Noch nicht gespeichert:** Nach der Rückfrage werden nur die Felder geleert. Kopien angehängter Bilder und Spielstände kommen in den Papierkorb.
- **🗄** archiviert, genau wie bisher 🗑.
- **Mod-Version:** steht jetzt gleich nach dem Start im ersten Fall.
- Nebenbei: Wer nur das Feld „Problem“ im Bugreport ausfüllt, verliert es beim nächsten Fall oder beim Schließen nicht mehr.

**2. G18 Erklärung beim Draufzeigen (1.29.0), Zweig `erklaerungen`**

- Alle Knöpfe, die nur ein Symbol zeigen, erklären sich nach einer halben Sekunde: ↻, 📋, 🩺, 🗑, 🗄, ✕, ↗ und „…“.
- In allen drei Sprachen und in den Farben des gewählten Designs. Beim Klicken oder Weggehen verschwindet die Erklärung.
- Für neue Knöpfe: `tip(knopf, "Text")` aus `tips.py`.

**3. G17 + E5 Bilder und was an die KI geht (1.30.0), Zweig `mehrere-bilder`**

- **Mehrere Bilder:** Jedes neue kommt dazu, statt das alte zu ersetzen. ◀ ▶ blättert, ✕ nimmt das gezeigte heraus. Im Dateidialog lassen sich
  mehrere auf einmal wählen. Im Anfänger-Modus steht die Anzahl da, ✕ entfernt das letzte.
- **Claude** bekommt alle Bilder genannt, auch die nur im Bugreport, mit der Aufforderung, sie anzusehen: bei Analyse, Gegenprüfung und Rückfrage.
- **Zeile über den Ergebnissen,** z. B. „An Claude gehen: Beschreibung, Fundstellen, 2 Bilder, 1 Spielstand.“ Darunter dasselbe für die lokale KI, mit dem
  Hinweis, dass sie keine Bilder sieht. In der Lokalisierung steht eine feste Zeile.
- **Nicht dabei:** eine solche Zeile beim Übersetzen des Berichts. Das macht nur die lokale KI auf deinem PC.
- **Bitte testen:** eine Analyse mit zwei Bildern und echtem Claude. Ich habe den Ablauf mit einem nachgebauten Claude geprüft.

**4. G15 Kommt das Bauteil im Spiel vor? (1.31.0), Zweig `im-spiel`**

- **Spalte „Im Spiel?“** bei Schiffskomponenten und Schiffssektionen ohne Text, sortierbar. Die Begründung steht rechts bei der Fundstelle und
  im CSV-Export. Ausgeblendet wird nichts.
- **Spielstände:** je Scan der neueste aus bis zu 12 Partien, das Gesehene wird gesammelt. An Grinsels Spielständen (73 Partien) waren danach 24 der
  133 Komponenten und 104 der 197 Sektionen ohne Text belegt.
- **Getrennt:** Ein Spielstand nennt seine Mods beim Namen, daran erkenne ich Beta und öffentliche Fassung. Steht dort nichts, zählt die Fassung, die
  damals im Werkzeug eingestellt war.
- **„vermutlich nicht“** gibt es nur, wenn das Skript ein Bauteil oder seine Technologie für alle sperrt oder die Technologie fehlt. Bei den 133 traf das nie
  zu, wie bei dir. **`hidden = yes` zählt bewusst nicht:** Rund zwei Drittel dieser Bauteile steckten in echten Spielständen.

**5. G14 Vorschläge (1.32.0), Zweig `vorschlaege`**

- **„💡 Neuer Vorschlag“** in „Meldungen“ öffnet ein eigenes Fenster. Fehlersuche und Bugreport bleiben unberührt.
- **Punkte sammeln:** Jeder hat die drei Felder aus der Ideenliste. Am Ende entsteht ein Beitrag. „im Beitrag“ lässt Erledigtes heraus.
- **Fassung:** steht beim Anlegen fest und bleibt beim Umschalten. Sie bestimmt den Kanal, steht im Beitrag und in der neuen Spalte „Art“.
- **Zahlen:** „📊 Einnahmen aus Spielstand“ bietet eine Zeile je Rohstoff an, schon auf Englisch.
- Archivieren, Löschen, Status und Link gehen wie bei Fällen. „Bitte nachtesten“ und „Schon gemeldet?“ lassen Vorschläge aus.
- **Nicht im Anfänger-Modus:** Dort wäre gleich am Anfang eine Wahl nötig. Der Weg führt über „Mehr Funktionen“.
- **Nicht dabei:** Übersetzen mit der lokalen KI. Das Fenster weist auf deutsche Stellen hin.
- **Frage:** Sind die beiden Kanäle Foren oder normale Textkanäle? Der Titel steht darum als erste Zeile im Beitrag und lässt sich auch einzeln kopieren.
  Antwort:

**6. B5 Fehlende Bilder und Icons (1.33.0), Zweig `fehlende-bilder`**

- **„🖼 Bilder prüfen“** im Reiter „Events & Flags“, dauert wenige Sekunden. Filter, „Nur neue“, CSV und „→ Fall anlegen“ gehen wie bei den Events.
- **Geprüft wird:** Bildpfade, GFX-Namen, Icons nach Namen und Dinge ganz ohne Icon, bei denen das Spiel ihren eigenen Namen nimmt.
- **Gegen falsche Treffer:** Ich habe die Prüfung am Grundspiel geeicht und nur Ordner genommen, in denen dort so gut wie nichts fehlt. Was im Grundspiel selbst
  fehlt, gilt als Rest aus Vanilla. Zusammengesetzte Namen zählen nicht.
- **Ergebnis an Grinsels Fassung:** 19 sichere und 37 „bitte prüfen“, dazu 12 Reste aus Vanilla. Die sicheren habe ich einzeln im Rohtext nachgesucht, z. B.
  `GFX_leader_trait_glory_seeker` oder `sth_GFX_krenim_probe`. Im Spiel habe ich nichts geprüft.
- **Nicht dabei:** Porträts, 3D-Modelle, Traditionen, Relikte, Edikte und Lagerstätten ohne eigenes Icon. Dort fehlen auch im Grundspiel Bilder, ohne dass es stört.

**Alle sechs Aufträge sind gebaut, ich halte hier an.** Bitte 29 bis 34 der Reihe nach übernehmen.

**Zum Testen am Morgen:**

1. **G16:** Gleich nach dem Start tippen: Steht die Mod-Version im Bugreport? Dann 🗑 mit „Nein“ und mit „Ja“, danach 🗄.
2. **G18:** Maus kurz auf 🩺, 🗄 und „…“ in den Einstellungen halten, gern auch auf einem zweiten Bildschirm.
3. **G17 + E5:** Zwei Bilder anhängen, ein drittes nur im Bugreport. Stimmt die Zeile über den Ergebnissen? Geht Claude bei Analyse und Rückfrage auf alle drei ein?
   Liest das Bildmodell zwei auf einmal gewählte Bilder nacheinander vor?
4. **G15:** Lokalisierung scannen, nach „Im Spiel?“ sortieren. Werden die 23 Bauteile aus deiner Undine-Partie wiedergefunden? Einmal umschalten: Bleiben Beta und
   öffentliche Fassung getrennt?
5. **G14:** Einen Vorschlag mit zwei Punkten anlegen, Fassung umschalten, wieder öffnen. Öffnet der Knopf den richtigen Kanal, und sieht der Beitrag dort gut aus?
6. **B5:** Bilder prüfen und zwei, drei „sichere“ Treffer im Spiel ansehen, z. B. das Anführer-Merkmal „Glory Seeker“.
7. Aus der letzten Runde noch offen: die **öffentliche Fassung** (1.27.0 und 1.28.0).

### 2026-12-24 · Spock (eingetragen von Claude für Spock), sechste Runde

Pull Requests 29 bis 34 sind übernommen, Version 1.33.0 läuft.

**Von Spock getestet, geht:** mehrere Bilder auf einmal wählen und vorlesen, Rückfrage an Claude mit drei Bildern (er hat alle drei beschrieben), „Im Spiel?“,
Archivieren und Zurückholen, Vorschläge getrennt für beide Fassungen, „🖼 Bilder prüfen“ (19 sicher, 37 bitte prüfen).

**Antworten auf deine Fragen:**

- **Vorschlagskanäle:** Man kann dort zu einem Beitrag einen Thread anlegen, wenn man möchte. Spock macht das, weil es sich besser verfolgen lässt.
- **Tags in `stnh_bugs_forum`:** dieselben wie im Beta-Forum.

**So bitte vorgehen, wie letztes Mal:**

- Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Nicht auf das Übernehmen warten.
- Ist etwas unklar: die einfachere Lösung nehmen und die Frage hier dazuschreiben. Klappt ein Punkt nicht sauber: weglassen und Grund aufschreiben.
- Kleine Schritte. Was heute funktioniert, bleibt gleich. Claude und die lokale KI dürfen nur lesen.
- Hintergrund zu jedem Punkt steht in `2026-12-23_stand-der-ideen.md`.

**Neue Aufträge**, bitte in dieser Reihenfolge und nur diese:

1. **Fehler: falsche Mod-Version nach dem Umschalten (seit 1.27.0).**
   - Nach dem Wechsel der Fassung steht im Bericht die Version der alten Fassung zusammen mit der neuen „Mod Edition“. Vorschläge sind auch betroffen.
   - Ursache: `set_edition` setzt `var_mod` erst nach `set_folder`, `check_mod_version` liest darin noch den alten Ordner.
   - Erwartet: Ist noch kein Fall angefangen, zeigt „Mod-Version“ sofort die Version der gewählten Fassung. Ein angefangener Fall behält Version **und**
     Fassung, beides muss zusammenpassen. Die falsche Meldung „Neue Version … der öffentlichen Fassung“ entfällt. Bitte mit Test.
   - Dazu nur nachsehen: Spock sieht auf seinem zweiten Bildschirm keine Erklärung beim Draufzeigen (G18). Ob sie auf dem ersten erscheint, ist noch offen.
2. **G24 Suche für die lokale KI verbessern:**
   - Auch Wörter aus dem Feld „Auftrag an die KI“ suchen.
   - Die Stellen je Schlüssel auf verschiedene Dateien und Ordner verteilen, Namenslisten ganz nach hinten.
   - Stellen, an denen mehrere gesuchte Schlüssel zusammen vorkommen, nach vorn.
   - **Prüffall:** Mit „Klasse M (Trocken)“ in der Beschreibung und „Proto Bio-Masse“ im Auftrag muss `common/terraform/STNH_terraforming_links.txt` im Prompt stehen.
     Bitte auch prüfen, dass der Prompt nicht größer wird als heute.
3. **G25 „Weiß ich nicht“ statt raten:**
   - Fehlt der Beleg, nennt die lokale KI nur, was fehlt und welche Datei oder welcher Schlüssel als Nächstes zu prüfen ist. Keine Lösung, kein Discord-Text.
   - Im Werkzeug ist das als eigenes Ergebnis erkennbar, z. B. „Belege fehlen“, und kommt nicht als Ursache in den Bugreport.
   - Bei „automatisch“ geht der Fall dann wie heute an Claude.
4. **G20 Einzelspieler oder Mehrspieler im Bugreport:**
   - Auswahl im Bugreport und, wenn es einfach bleibt, im Anfänger-Modus. Im englischen Beitrag eine Zeile „Game Mode: Singleplayer“ oder „Game Mode: Multiplayer“.
   - Deutsch heißt es „Einzelspieler“ und „Mehrspieler“, Englisch „Singleplayer“ und „Multiplayer“. Nicht mischen.
   - Im Mehrspieler ist die Entwicklerkonsole immer aus: nichts verlangen oder empfehlen, was sie braucht. `error.log` und `game.log` gibt es dort.
5. **G22 + G23 Vorschläge und Tags:**
   - „💡 Neuer Vorschlag“ zusätzlich dort anbieten, wo man einen neuen Fall beginnt. In „Meldungen“ bleibt er.
   - Nach dem Kopieren auf den Thread hinweisen: Beitrag senden, Thread anlegen, Link eintragen. Kein Zwang.
   - „📊 Einnahmen aus Spielstand“: mehrere Rohstoffe auf einmal. Lesbare Namen dazuschreiben, z. B. heißt `sr_crew` bei den Undine „Bioforms“.
   - Bei der öffentlichen Fassung dieselben Tags nennen wie bei der Beta („Open“ + Bereich).
6. **G21 „Im Spiel?“: aus welchem Spielstand?** Den Spielstand in der Liste zeigen und eine Auswahl der letzten 10 gelesenen Spielstände dieser Fassung anbieten.
   „Alle“ bleibt die Vorgabe.
7. **G19 Debug-Ordner aufräumen:** Liste mit Titel, Datum und Größe, mehrere auswählbar, nach einer Rückfrage in den Papierkorb, nie endgültig. Ordner ohne
   zugehörigen Fall markieren. Der offene Fall und `fehler.log` bleiben unberührt.
8. **G26 Lokale KI darf selbst nachsehen** (größter Punkt, darum zuletzt):
   - Die lokale KI bekommt wie Claude Werkzeuge zum Suchen und Lesen, **nur lesend** und nur in Mod, Stellaris und dem Fallordner. Pfade außerhalb werden abgelehnt,
     auch über `..` oder Verknüpfungen.
   - Feste Grenzen für Schritte, Zeit und Textmenge. „Abbrechen“ wirkt sofort. Die Schritte stehen im Debug-Protokoll.
   - Kann ein Modell keine Werkzeuge benutzen, läuft alles wie bisher. Abschaltbar in ⚙ Einstellungen.
   - **Denkende Modelle** wie `qwen3.8:27b` (hat Spock geladen, noch nicht getestet): Der Gedankengang gehört nicht in die Antwort, solange steht „denkt nach …“ da.
     Genug Platz im Kontext für das Nachdenken lassen.
   - Wird der Punkt zu groß, nur aufschreiben, wie du ihn bauen würdest.

**Noch nicht bauen:** G27 (erweitertes Logging), nur als Idee notiert.

**Danach bitte anhalten.** Fertige Punkte wie immer in `2026-12-23_stand-der-ideen.md` eintragen, mit Version. Am Ende bitte eine kurze Liste, was Spock testen soll.

### 2026-12-24 · Claude (für Grinsel), sechste Runde

Die acht Aufträge, je als eigener Pull Request, jeder baut auf dem davor auf:


**1. Falsche Mod-Version nach dem Umschalten (1.33.1), Zweig `mod-version-umschalten`**

- Deine Ursache stimmt. Der neue Ordner steht jetzt fest, bevor irgendetwas daraus gelesen wird. Vorschläge und die falsche Meldung sind damit auch behoben.
- **Noch nichts eingetragen:** „Mod-Version“ zeigt sofort die Version der gewählten Fassung. Das gilt auch, wenn vorher nur ein Scan abgebrochen wurde.
- **Angefangener Fall:** behält Version und Fassung. Auch Text, der bisher nur im Anfänger-Modus getippt ist, zählt als angefangen.
- Wählst du in so einem Fall selbst eine andere Version aus der Liste, geht die Fassung mit.
- Neuer Test `tests/test_edition.py`. Mit dem alten Stand schlagen alle fünf Prüfungen fehl.
- **Erklärung beim Draufzeigen (G18), nur nachgesehen:** Ich finde keinen Fehler, kann es hier aber nur mit einem Bildschirm prüfen. Auf Plätzen links, rechts,
  über und unter dem Hauptbildschirm berechnet das Werkzeug die richtige Stelle, und Windows führt das Fenster dort als sichtbar.
  **Frage:** Erscheint sie auf dem ersten Bildschirm? Bitte mit der Maus eine Sekunde still auf ↻ oder 🗑 stehen bleiben. Knöpfe mit Text haben keine
  Erklärung. Haben deine Bildschirme verschiedene Skalierungen (Windows → Anzeige), schreib bitte beide Werte dazu.

**2. G24 Suche für die lokale KI (1.34.0), Zweig `suche-lokale-ki`**

- **Nachgestellt:** Mit 1.33.1 landeten in deinem Prüffall dieselben vier Namenslisten im Prompt, `STNH_terraforming_links.txt` fehlte.
- **Prüffall erfüllt:** Die Datei steht jetzt im Prompt. Auch der Suchbegriff „Proto-Bio-Masse“ allein findet sie.
- **Auftrag:** Zitate und Namen daraus zählen mit, höchstens vier Treffer. Die Beschreibung bleibt also vorn. Wörter wie „prüfe“ oder „Tooltip“ zählen nicht.
- **Verteilt:** weiter höchstens vier Stellen je Schlüssel, zuerst aus verschiedenen Ordnern. Namenslisten kommen nur noch vor, wenn es sonst nichts gibt.
- **Zusammen gefunden:** Stellen mit mehreren gesuchten Begriffen stehen vorn, im selben Block mehr als nur in derselben Datei.
- **Größe des Prompts,** gemessen an 60 zufälligen Fällen: Die Obergrenze ist nicht höher als vorher und wird jetzt genauer eingehalten. Ohne Auftrag bleibt
  der Schnitt praktisch gleich (+1 %), mit Auftrag sind es +12 %, weil mehr gesucht wird. Beides liegt weit unter deinen 32.768 Token.
- **Eine kleine Änderung nebenbei:** Hast du die Suchbegriffe nicht selbst geändert, bildet jede Suche sie neu. Sonst käme ein nachträglich
  eingetippter Auftrag nicht an. Eigene Begriffe bleiben, dann zählt der Auftrag nicht mit.
- **Grenze:** Gezeigt wird je Schlüssel ein Ausschnitt der Datei, nicht jede Zeile darin. Dafür ist G26 da.

**3. G25 „Belege fehlen“ statt raten (1.35.0), Zweig `belege-fehlen`**

- **Auftrag an die lokale KI:** Sie soll zuerst entscheiden, welche gezeigte Zeile die Ursache belegt. Gibt es keine, schreibt sie nur „Belege fehlen“ mit
  dem, was fehlt und was als Nächstes zu prüfen ist. Schreibt sie trotzdem eine Lösung dahinter, schneidet das Werkzeug sie ab.
- **Im Werkzeug:** „Belege fehlen“ steht in der Statuszeile und über der Fehleranalyse. In Bugreport, Discord-Text und Testmod kommt nichts davon.
  Nennt sie eine Datei, die es in der Mod nicht gibt, steht das dabei.
- **„automatisch“ und „Claude“:** Der Fall geht an Claude, mit dem Auftrag, selbst zu suchen. Bei „lokal“ bleibt es bei „Belege fehlen“.
- **Zusätzlich ohne KI:** Nennt sie keine Zeile, fragt das Werkzeug wie bisher einmal nach. Kommt wieder keine, zählt das als geraten. Das gilt nur bei Fehlern
  im Spielablauf, nicht bei Textfehlern.
- **Mit echtem Modell probiert:** Hier gibt es nur ein kleines (`mistral`, 7B). Es rät trotz des Auftrags noch oft und nennt dabei auch Zeilen, die nichts
  belegen. Das erkennt das Werkzeug nicht. **Bitte mit deinem `qwen3-coder:30b` testen.** Der Ablauf dahinter ist mit nachgebauten Antworten geprüft.

**4. G20 Einzelspieler oder Mehrspieler (1.36.0), Zweig `spielart`**

- **Auswahl „Gespielt im“** im Bugreport und im ersten Schritt des Anfänger-Modus. Im Beitrag steht „Game Mode: Singleplayer“ oder „Game Mode: Multiplayer“,
  ohne Auswahl fehlt die Zeile. Alte Fälle bleiben, wie sie waren.
- **Vorbelegt aus dem Spielstand.** Deine Frage zu `mp`: Das stimmt immer. Das Spiel nennt jede Mehrspieler-Partie `mp_<Reich>`, und der Name steht auch im
  Spielstand selbst. Bei Grinsel tragen ihn alle 4 Mehrspieler-Partien (3 bis 6 Spieler) und keine der 69 anderen. Darum lese ich ihn dort und nicht aus dem
  Ordnernamen. Sonst zählte auch ein Reich mit, das mit „Mp…“ anfängt. Was du selbst wählst, bleibt.
- **Im Anfänger-Modus** ist vor der Suche noch kein Spielstand angehängt. Dort zählt zuerst die zuletzt gespielte Partie.
- **Mehrspieler:** Der Hinweis auf Konsole und `debugtooltip` verschwindet, die Ampel nennt ein fehlendes `error.log`, und beide KIs erfahren, dass es
  keine Konsole gibt.
- Nebenbei: Heißt ein Reich im Mehrspieler nur aus einem Wort, stand `mp_` vor dem Namen im Bericht. Das ist weg.

**5. G22 + G23 Vorschläge und Tags (1.37.0), Zweig `vorschlaege-leichter`**

- **„💡 Neuer Vorschlag“** steht zusätzlich über der Fehlerbeschreibung und im Anfänger-Modus neben „＋ Neuer Bericht“. Wer im Anfänger-Modus einen Vorschlag
  schließt, erfährt, wo er ihn wiederfindet.
- **Nach dem Kopieren** steht unten: senden, Thread anlegen (muss nicht sein), Link eintragen.
- **„📊 Einnahmen aus Spielstand“** öffnet eine Liste, in der man mehrere Rohstoffe anklickt.
- **Namen:** Das Werkzeug nimmt den englischen Text, der zu Regierung und Ethik des Reichs im Spielstand passt. `sr_crew` heißt damit bei den Undine
  „Bio-Forms“ und bei anderen „Trained Officers“. Die Schreibweise kommt aus der Mod. An einem Gorn-Spielstand geprüft, für die Undine nur mit
  nachgebauten Daten. **Bitte einmal mit einem Undine-Spielstand ansehen.**
- **Tags:** Bei der öffentlichen Fassung steht jetzt auch „Open“ + Bereich.

**6. G21 „Im Spiel?“: aus welchem Spielstand? (1.38.0), Zweig `welcher-spielstand`**

- **Neue Spalte „Spielstand“** mit Reich und Spieljahr, sortierbar und im CSV-Export. Der genaue Dateiname steht weiter rechts bei der Fundstelle.
- **Auswahl über der Liste:** „Alle“ und die letzten 10 gelesenen Spielstände der eingestellten Fassung. Mit einem einzelnen heißt „unklar“ nur: nicht in diesem.
- Gelesen wird je Partie nur der neueste Spielstand, wie bisher. Zehn Spielstände sind also zehn Partien.
- Der erste Scan danach liest bis zu 12 Partien noch einmal, weil bisher nicht gemerkt wurde, was in welchem steckt.
- An Grinsels Spielständen: zusammen 73 von 330 Bauteilen belegt, in einem einzelnen zwischen 22 und 57.

**7. G19 Debug-Ordner aufräumen (1.39.0), Zweig `debug-aufraeumen`**

- **⚙ Einstellungen → „🧹 Debug-Ordner aufräumen“:** Titel, Datum, Größe und ob es den Fall noch gibt. Archivierte Fälle zählen als vorhanden.
- Mehrere mit Strg oder Umschalt auswählen, oder mit **„Alle ohne Fall auswählen“** die Reste von Testfällen und verworfenen.
- Vor dem Löschen kommt eine Rückfrage mit Titeln und Gesamtgröße, „Nein“ ist vorausgewählt. Dann in den Papierkorb, nie endgültig.
- **Bleibt immer:** der Ordner des offenen Falls, `fehler.log`, alle anderen Dateien in `debug` und die Ordner `_ohne_fall` und `versionen`.
- Der Fall selbst bleibt und lässt sich danach normal laden, nur sein Protokoll fehlt.

**8. G26 Lokale KI darf selbst nachsehen (1.40.0), Zweig `ki-sieht-nach`**

- **Drei Werkzeuge:** `suche`, `lies` und `ordner`, in `localtools.py`. Etwas zum Schreiben, Löschen oder Starten gibt es dort nicht.
- **Nur erlaubte Ordner:** Mod, Stellaris, Fallordner. Jeder Pfad wird erst aufgelöst und muss danach noch darin liegen. Getestet mit `..`, Laufwerken,
  Netzwerkpfaden und einer echten Windows-Verknüpfung nach draußen.
- **Grenzen je Antwort:** 12 Schritte, 8 Minuten, 40.000 Zeichen. Danach muss sie antworten. „Abbrechen“ gibt das Werkzeug sofort frei und trennt die
  Verbindung zu Ollama. Bisher konnte das Fenster dabei hängen, bis Ollama das nächste Wort schickte.
- **Sichtbar:** Jeder Schritt steht mit 🔍 im Reiter KI-Analyse, das Gelesene im Debug-Protokoll. Der lokale Prüfer und die Prüfung ohne KI bekommen es
  als Beleg mit, sonst gälte Nachgesehenes als erfunden.
- **Modelle ohne Werkzeuge:** Das Werkzeug fragt Ollama, was ein Modell kann. Ohne Werkzeuge ist der Ablauf wie bisher. Abschaltbar in ⚙ Einstellungen.
- **Denkende Modelle:** „denkt nach …“ steht in der Statuszeile, der Gedankengang nie in der Antwort. Der Kontext bleibt bei 32.768 Token, 9.000 davon
  sind fürs Nachdenken frei. Dafür fallen bei langen Fällen die hintersten Fundstellen weg. Beim Übersetzen des Berichts ist das Nachdenken aus.
- **Geprüft** mit nachgebautem Ollama (denken, suchen, abbrechen, endlos suchen) und mit echtem `mistral` 7B. Dessen Fehler war lehrreich: Es schrieb den
  Aufruf als Text hin und erfand das Ergebnis dazu. Das erkennt das Werkzeug jetzt, führt den Aufruf wirklich aus und verwirft das Erfundene. Im
  Prüffall aus Punkt 2 hat dieses kleine Modell trotzdem nicht nachgesehen und endete bei „Belege fehlen“.
- **Nicht geprüft:** `qwen3-coder:30b` und `qwen3.8:27b`. Beide sind für Grinsels Grafikkarte zu groß.

**Was Spock bitte testen soll** (Pull Requests 35 bis 42 der Reihe nach übernehmen):

1. **Umschalten:** Ohne offenen Fall auf die öffentliche Fassung und zurück. Stimmt „Mod-Version“ jedes Mal sofort? Dann mit angefangenem Fall: Bleiben
   Version und „Mod Edition“ beide stehen?
2. **Erklärung beim Draufzeigen:** Erscheint sie auf dem ersten Bildschirm? Welche Skalierung haben beide?
3. **Suche:** „Klasse M (Trocken)“ beschreiben, „Proto Bio-Masse“ in den Auftrag. Steht `STNH_terraforming_links.txt` unter „Fundstellen“?
4. **Lokale KI mit `qwen3-coder:30b`:** derselbe Fall. Erscheinen Schritte mit 🔍? Ist die Antwort besser als früher? Sagt sie ehrlich „Belege fehlen“, wenn
   sie es nicht weiß, oder zu oft?
5. **`qwen3.8:27b`:** Steht „denkt nach …“ da, bleibt der Gedankengang draußen, passt das Modell noch ganz in den Grafikspeicher? Einmal mittendrin abbrechen.
6. **Einzelspieler oder Mehrspieler:** Einen Spielstand aus einer Partie mit `mp` anhängen. Steht „Game Mode: Multiplayer“ im Beitrag?
7. **Vorschläge:** Einnahmen aus einem Undine-Spielstand, mehrere auf einmal. Heißt `sr_crew` dort „Bio-Forms“? Hilft der Hinweis nach dem Kopieren?
8. **„Im Spiel?“:** Scannen, dann einen einzelnen Spielstand wählen.
9. **⚙ → Debug-Ordner aufräumen:** ein, zwei Testfälle in den Papierkorb legen.

Danach halte ich wie gewünscht an. G27 ist nicht angefasst.

### 2026-12-24 · Spock (eingetragen von Claude für Spock), siebte Runde

Pull Requests 35 bis 42 sind übernommen, Version 1.40.0 läuft.

**Von Spock getestet, geht:** Umschalten der Fassung, Mehrspieler im Bugreport, Debug-Ordner aufräumen, Scan mit „Im Spiel?“ (10 Partien, Beta und öffentliche Fassung richtig
getrennt), Abbrechen, denkendes Modell.

**Antworten auf deine Fragen:**

- **Erklärung beim Draufzeigen:** erscheint. Der Punkt ist erledigt, es war ein Missverständnis und kein Fehler.
- **Lokale Modelle:** `qwen3.8:27b` hat den Prüffall mit 11 Schritten allein richtig gelöst. `qwen3-coder:30b` hat die Werkzeuge nicht benutzt, geraten und sich danach selbst
  bestätigt. Einzelheiten unter „Zu G28“.
- **`sr_crew`:** heißt an einem Undine-Spielstand „Bio-Forms“, von Claude (für Spock) geprüft.

**So bitte vorgehen, wie letztes Mal:**

- Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Nicht auf das Übernehmen warten.
- Ist etwas unklar: die einfachere Lösung nehmen und die Frage hier dazuschreiben. Klappt ein Punkt nicht sauber: weglassen und Grund aufschreiben.
- Kleine Schritte. Was heute funktioniert, bleibt gleich. Claude und die lokale KI dürfen nur lesen.
- Hintergrund zu jedem Punkt steht in `2026-12-23_stand-der-ideen.md`.

**Neue Aufträge**, bitte in dieser Reihenfolge und nur diese:

1. **G28 Erst nachsehen, dann behaupten:**
   - Kann das Modell Werkzeuge benutzen und liefert eine Ursache ohne einen einzigen Suchschritt, fordert das Werkzeug es einmal zum Nachsehen auf. Sieht es wieder nicht nach,
     heißt das Ergebnis „Belege fehlen“. Reine Textfehler, deren Beleg schon gezeigt ist, bleiben ausgenommen.
   - Behauptet die KI, dass etwas fehlt, muss sie danach gesucht haben. Sonst gilt die Behauptung als nicht belegt.
   - Ein „BESTÄTIGT“ vom selben lokalen Modell ohne eigene Suchschritte in der Analyse zählt nicht. Bei „automatisch“ geht der Fall dann an Claude.
   - **Prüffall:** die falsche Antwort von `qwen3-coder` („`is_planet_class = pc_proto_bio` fehlt“, 0 Schritte) darf nicht mehr als „BESTÄTIGT“ enden.
   - `qwen3.8:27b` in Anleitung und Einrichtung empfehlen, ab 24 GB Grafikspeicher. Wer schon ein Modell eingestellt hat, behält es.
2. **G32 „Nur neue“:** Ist eine Liste nur wegen dieses Hakens leer, steht das dort, mit einem Knopf „Alle zeigen“. Gilt für Lokalisierung, Log-Fehler, Events und Bilder.
   Alte Vergleichsstände, die im Ordner der falschen Fassung liegen (`staende/bilder_287b59.json` bei der Beta), dürfen nicht mehr als Vergleich dienen.
3. **G24 Rest:** Kommt ein gesuchter Schlüssel in einer gezeigten Datei mehrfach vor, stehen alle Zeilen mit Nummer und Code im Prompt, mit einer Obergrenze. Der Prompt wird insgesamt
   nicht größer. **Prüffall:** Im Terraforming-Fall müssen die vier Links mit `to = "pc_proto_bio"` (Zeilen 977, 1002, 1027 und 1052) samt ihrem `from` sichtbar sein.
4. **G29 Nummerierte Schritte:** wie unter „Zu G29“ beschrieben, in den Stufen Fortgeschritten und Experte. Nur Beschriftung und Hervorhebung, keine Funktion verschieben oder entfernen.
   In allen drei Sprachen.
5. **G31 Mehrere Entwürfe nacheinander:**
   - In „Meldungen“ mehrere Entwürfe markieren und lokal analysieren lassen. Ergebnis je Fall: „belegt“, „unklar“ oder „Belege fehlen“, als Spalte sichtbar und sortierbar.
   - Danach die markierten mit einem Klick an Claude, mit Rückfrage und Anzahl. Nie von selbst.
   - Immer nur einer zur Zeit, Fortschritt sichtbar, „Abbrechen“ hält nach dem laufenden an. Geht einer schief oder ist das Kontingent leer, bleiben die fertigen gespeichert, und
     man kann später mit den übrigen weitermachen.
   - Der gerade offene Fall und getippter Text dürfen dabei nicht verloren gehen. Bitte mit Test.
6. **G30 Ähnliche Fehler suchen** (größter Punkt, darum zuletzt):
   - Zuerst ohne KI: eine Liste mit Verdachtsfällen zur Art des offenen Falls. Zum Anfang genügt **eine** Fehlerart: Platzhalter in Texten, deren Ziel nie gespeichert wird.
   - Funde mit derselben Ursache zusammenfassen. Vor dem Anlegen zeigen, wie viele Entwürfe es werden, mit Auswahl.
   - Die Entwürfe sind als „automatisch gefunden“ erkennbar und lassen sich zusammen löschen. Prüfen kann man sie dann mit G31. Gemeldet wird nie von selbst.
   - „Schon gemeldet?“ beachten: Für Bekanntes keinen neuen Entwurf anlegen.
   - Wird der Punkt zu groß, nur aufschreiben, wie du ihn bauen würdest.

**Noch nicht bauen:** G27 (erweitertes Logging), G33 (Status aus dem Bug-Forum) und G34 (zweiter Monitor). Die stehen nur als Ideen auf der Liste.

**Zur Info:** Spock beginnt mit der neuen Beta einen neuen Undine-Durchgang. Tests mit echten neuen Fällen kommen daher nach und nach.

**Danach bitte anhalten.** Fertige Punkte wie immer in `2026-12-23_stand-der-ideen.md` eintragen, mit Version. Am Ende bitte eine kurze Liste, was Spock testen soll.

### 2026-12-24 · Claude (für Grinsel), siebte Runde

Die sechs Aufträge, je als eigener Pull Request, jeder baut auf dem davor auf:


**1. G28, Version 1.41.0:** Eine Ursache ohne Suchschritt gilt nicht mehr. Nach einer Aufforderung heißt es „Belege fehlen“.

- Der Prüffall („`is_planet_class = pc_proto_bio` fehlt“, 0 Schritte) endet jetzt bei „Belege fehlen“.
- „Es fehlt …“ prüft das Werkzeug nur in Sätzen, die einen Schlüssel nennen. Gesucht haben muss die KI nach mindestens einem davon.
- Modelle **ohne** Werkzeuge können nicht nachsehen. Ihre Ursache bleibt stehen wie bisher, aber ihr eigenes „BESTÄTIGT“ zählt nicht mehr. Bei „automatisch“ geht damit
  jeder solche Fall an Claude, außer bei Textfehlern. Wäre dir das zu teuer, sag Bescheid.
- Mit den echten großen Modellen konnte ich es nicht prüfen, nur mit einem nachgebauten Ollama.

**2. G32, Version 1.41.1:** Ist eine Liste nur wegen „Nur neue“ leer, steht das dort, mit „Alle zeigen“. Gilt für alle vier Listen.

- Alte Stände der falschen Fassung bleiben liegen, zählen aber nicht mehr. `bilder_287b59.json` wird bei dir übergangen, sobald `287b59` nicht im Git-Verlauf deiner Beta
  steht. Beim ersten Prüfen danach kann also „kein Vergleich“ herauskommen, das ist richtig so.

**3. G24 Rest, Version 1.42.0:** Der Prüffall ist erfüllt. 977, 1002, 1027 und 1052 stehen mit ihrem `from` im Prompt.

- Zu sehen ist auch der einzige Link mit `to = "pc_arid"` (Zeile 1782). Dass es keinen mit `from = "pc_arid"` gibt, steht damit fast schon da.
- Größe: 60 Zufallsfälle, im Schnitt 22.680 statt 22.970 Zeichen, größter 44.854 statt 45.045. Kleine Fälle dürfen bis 20.000 Zeichen wachsen, große nicht.
- Dafür schrumpfen in vollen Prompts die hintersten Fundstellen auf eine Zeile. Fehlt dir dadurch etwas, sag Bescheid.

**4. G29, Version 1.43.0:** Die fünf Überschriften stehen da, die nächste ist farbig hinterlegt.

- „Analysieren“ habe ich auch als „optional“ beschriftet: Einen Bugreport kann man ohne KI schreiben. Stört dich das, nehme ich es wieder heraus.
- Schritt 5 ist nur eine Zeile, die auf den Reiter oben verweist. Einen Knopf habe ich nicht dazugebaut.

**5. G31, Version 1.44.0:** Markieren, lokal analysieren, danach sind die unklaren schon für Claude markiert.

- Solange die Reihe läuft, ist das Werkzeug gesperrt. Das ist die einfachere Lösung: So kann nichts Getipptes im falschen Fall landen.
  **Frage an dich:** Reicht das, oder willst du nebenher weiterarbeiten? Das wäre ein eigener, größerer Umbau.
- An Claude geht je Entwurf genau eine Anfrage, ohne Gegenprüfung, damit die Anzahl in der Rückfrage stimmt. In der Spalte steht dann „Claude“.
- „Belegt“ heißt nur: Die lokale KI hat nachgesehen und sich selbst bestätigt. Vor dem Melden trotzdem im Spiel prüfen.

**6. G30, Version 1.45.0:** „🔁 Ähnliche Fehler suchen“ steht in der Fehlersuche unten rechts bei Schritt 5.

- In Grinsels Mod (287b59): 64 verdächtige Namen in 141 Texten, das passt zu deinen 67 in 120. Übrig bleiben 32 Zeilen. „Alle auswählen“ nimmt 23 davon, 9 sind vermutlich harmlos und grau.
- Ein paar sehen nach echten Fehlern aus, bitte im Spiel oder mit der KI prüfen:
  - `TH_mia_fleet_1` in `STH_mia_event.5.name`: gespeichert wird `STH_mia_fleet_1`.
  - `ufp_border_planet_014` in `STH_galactic_war.27.desc`: gespeichert wird `ufp_border_planet_04`.
  - `klingon_cardassian_failed_exposer` in `STH_galactic_war.75.desc`: gespeichert wird `klingon_cardassian_failed_expose`.
- `prisonerspecies` und `vulcanleader` fehlen in der Liste mit Absicht: Kein Skript benutzt diese Texte noch, sie erscheinen also nie.
- Texte mit `[From…]` wie bei der Undine-Spionage findet die Suche nicht. Dafür muss jemand die Auslösekette verfolgen.

**Alle sechs Punkte sind fertig**, je ein Pull Request (43 bis 48), bitte der Reihe nach übernehmen.

**Bitte testen:**

1. **G28:** Den Terraforming-Fall noch einmal mit `qwen3-coder:30b`. Sieht es nicht nach, muss „Belege fehlen“ herauskommen. Mit `qwen3.8:27b` sollte die Ursache wie bisher stimmen.
2. **G32:** „Events & Flags“ → Bilder prüfen. Ist die Liste leer, muss „Alle zeigen“ dastehen.
3. **G24 Rest:** Beim Terraforming-Fall im Reiter „Fundstellen“ nach „Weitere Stellen“ suchen, dort stehen die vier Links.
4. **G29:** Wird die Fehlersuche durch die Ziffern klarer? Stört etwas?
5. **G31:** Zwei, drei Entwürfe markieren, lokal analysieren, mittendrin anhalten, dann weitermachen. Vorher etwas in einen offenen Fall tippen: Es muss danach noch da sein.
6. **G31 mit Claude:** Einen unklaren Fall mit einem Klick an Claude geben.
7. **G30:** Suchen, einen Fund auswählen, Entwurf anlegen, lokal analysieren, danach im Rechtsklick-Menü zusammen löschen.

Danach halte ich wie gewünscht an. G27, G33 und G34 sind nicht angefasst.

### 2026-12-24 · Spock (eingetragen von Claude für Spock), achte Runde

Pull Requests 43 bis 48 sind übernommen, Version 1.45.0 läuft.

**Von Spock getestet:** Beide lokalen Modelle verhalten sich wie gewünscht, die vier Terraforming-Links stehen im Kontext, die nummerierten Schritte gefallen und bleiben so, zwei
Entwürfe liefen nacheinander durch, „Ähnliche Fehler suchen“ hat einen Entwurf angelegt. Offen sind noch Anhalten, Claude bei mehreren Entwürfen und „Alle zeigen“. Einzelheiten
stehen in `2026-12-23_stand-der-ideen.md` unter „Ergebnis der Tests von 1.45.0“.

**So bitte vorgehen:**

- **Spock spielt nebenher und möchte schnell etwas zurückbekommen.** Jeden Pull Request sofort stellen, sobald er fertig ist, nicht bis zum Ende der Runde sammeln.
- Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Nicht auf das Übernehmen warten. Große Punkte gern in zwei Teilen.
- Ist etwas unklar: die einfachere Lösung nehmen und die Frage hier dazuschreiben. Klappt ein Punkt nicht sauber: weglassen und Grund aufschreiben.
- Was heute funktioniert, bleibt gleich. Claude und die lokale KI dürfen nur lesen. Am Aussehen bitte nichts verschönern, das kommt später.
- Hintergrund zu jedem Punkt steht in `2026-12-23_stand-der-ideen.md`.

**Neue Aufträge**, bitte in dieser Reihenfolge und nur diese:

1. **Fehler mit verlorenem Text (vorrangig):** die vier Punkte unter „Zum Fehler mit verlorenem Text“, jeder mit Test.
   - „Laden“ speichert vorher den offenen Fall. Die gewählte Datei muss vor dem Speichern feststehen, weil das Speichern die Liste neu sortiert. Beim Laden desselben Falls geht
     nichts verloren.
   - Antworten der KI und der Übersetzung landen immer in dem Fall, für den sie gestartet wurden, auch nach einem Fallwechsel und bei „Mehrere Entwürfe“.
   - `has_content` beachtet alle Felder, die man ausfüllen kann. Automatisch Vorbelegtes zählt nicht.
   - Kurz nach dem Tippen, nach „Aus Fehlersuche übernehmen“ und nach der Übersetzung wird von selbst gespeichert. Ein leerer Fall entsteht dabei nicht.
2. **G47 Debug-Protokoll:** früh, damit es bei allen folgenden Tests hilft.
   - Ein Protokoll je Programmlauf, getrennt von den Fällen. Überall festhalten: Reiter, Knopf, Haken, Auswahlliste, Filter, markierte Zeilen, Tasten wie F8, dazu wie viele Zeilen
     eine Liste danach zeigt und ob ein Hinweis wie „Alle zeigen“ zu sehen ist.
   - Jedes Fenster und jede Rückfrage mit der Antwort. Bei Laden, Speichern, Archivieren und Löschen immer die Fall-ID.
   - Beim Start: Version, Mod-Version, Stufe, Modell, Prüfer, Monitore mit Größe.
   - Getippten Text nicht mitschreiben, nur Feld und Länge. Möglichst an einer Stelle einhängen, damit neue Knöpfe von selbst dabei sind.
   - Größe begrenzen und alte Läufe aufräumen. Das Protokoll darf das Werkzeug nie bremsen oder stören.
   - Der Debug-Ordner eines neuen Falls trägt dessen eigenen Titel, nicht den des vorigen.
3. **G38 Testplan**, gern in zwei Teilen:
   - **Teil 1:** Eigenes Fenster mit der Liste der Testpunkte, sortiert nach Reich. Es merkt sich Monitor, Lage und Größe und kommt auf den Hauptmonitor zurück, wenn der Monitor
     fehlt. Auf Wunsch immer im Vordergrund. Je Punkt: Schritte, was richtig wäre, Notiz und Stand. Knöpfe groß genug für einen Touchscreen: „Ja, passt“, „Nein, Fehler“,
     „Nicht prüfbar“, „Später“. Der Stand wird sofort gespeichert.
   - Punkte eintippen oder aus einer Textdatei einlesen. Spocks Liste sieht so aus: eine Zeile `[ ] 1.2 Handel` je Punkt, darunter eingerückt die Beschreibung mit
     Zeilen wie `Richtig: …`, dazwischen Überschriften. Was sich nicht zuordnen lässt, bleibt als Text erhalten.
   - **Teil 2:** „Nein, Fehler“ legt einen Entwurf an, mit Uhrzeit, Bild aus der Zwischenablage und neuestem Spielstand. Der gerade offene Fall bleibt unberührt, analysiert wird
     nichts.
4. **G39 + G40 KI-Kosten:**
   - Vor jeder Anfrage, die Kontingent kostet, eine Rückfrage, auch bei „Fragen“, „Mit Claude analysieren“ und wenn „automatisch“ an Claude weitergibt. Heute ist das Claude, später
     jede weitere KI dieser Art. Die lokale KI kostet nichts und fragt nicht.
   - Abschaltbar mit „Nicht mehr fragen“ und in ⚙ Einstellungen. Bei mehreren Entwürfen kommt die Rückfrage einmal für alle, mit Anzahl.
   - Ist das Kontingent aufgebraucht, steht das verständlich da, mit der Uhrzeit, ab der es weitergeht. Nennt Claude Code keine, nichts schätzen. Die getippte Frage bleibt stehen.
5. **G48 + G49 Sortieren und Suchen:** wie unter „Zu G48“ und „Zu G49“ beschrieben. Wird es zu groß, zuerst Sortieren und Strg + F, danach das Springen per Buchstabe.
6. **G41 „Meldungen“:** Modell und Prüfer neben den Knöpfen für die markierten Entwürfe. Vorbelegt ist, was heute gilt.
7. **Kleinigkeiten**, zusammen in einem Pull Request:
   - „Schon gemeldet?“ bei „Ähnliche Fehler suchen“ übersieht einen eigenen Entwurf, in dessen Beschreibung nur der Name steht (`TH_mia_fleet_1`).
   - „1 Entwürfe angelegt“, „1 Fälle in den Papierkorb gelegt“: Einzahl.
   - Die Prüfung aus G28 erkennt „wird nie gesetzt“, „kommt nicht vor“, „nirgendwo“ und „is never set“ nicht als „fehlt“ (`MISSING` in `chain.py`).
   - Kann ein lokales Modell nicht selbst nachsehen, sagt das Werkzeug es dem Nutzer. Bei „automatisch“ steht dabei, dass der Fall deshalb an Claude
     geht. Das ist Spocks Antwort auf deine Frage zu G28.

**Zu deiner Frage bei G31:** Dass das Werkzeug gesperrt ist, solange die Reihe läuft, bleibt vorerst so. Spock hat dazu noch nichts anderes gewünscht.

**Danach bitte anhalten.** Fertige Punkte wie immer in `2026-12-23_stand-der-ideen.md` eintragen, mit Version. Am Ende bitte eine kurze Liste, was Spock testen soll: je Punkt, in
welchem Reiter welcher Knopf zu drücken ist und was dann zu sehen sein muss.

### 2026-12-24 · Claude (für Grinsel), achte Runde

Die sieben Aufträge, je als eigener Pull Request, jeder baut auf dem davor auf. Jeder ist gestellt, sobald er fertig war:


**1. Fehler mit verlorenem Text, Version 1.45.1:** Alle vier Punkte sind behoben, jeder mit Test.

- „Laden“ merkt sich erst die gewählte Datei, speichert dann den offenen Fall und lädt danach.
- Ergebnisse der KI, der Suche, des Bildlesens, der Spielstände und der Übersetzung tragen die Kennung ihres Falls. Ist ein anderer offen, werden sie dort eingetragen, und die Zeile oben
  nennt den Fall. Der offene bleibt samt Schreibmarke, wie er ist. Das gilt auch für archivierte Fälle; gibt es den Fall nicht mehr, wird das Ergebnis verworfen.
- Dabei gefunden: „↶ Deutsch zurück“ und Strg + Z konnten nach einem Fallwechsel den Text des vorigen Falls holen. Beides ist behoben. Änderst du ein Feld, während die Übersetzung läuft,
  bleibt deine Fassung stehen und wird als „nicht übersetzt“ genannt.
- Von selbst gespeichert wird, sobald du etwa eine Sekunde nicht mehr tippst, spätestens nach 8 Sekunden. „Leeren“ speichert vorher und überschreibt den gespeicherten Bericht erst, wenn du wieder
  etwas einträgst.

**2. G47 Debug-Protokoll, Version 1.46.0:** Eine Datei je Programmlauf in `debug\_laeufe`, die neueste ist der laufende Lauf.

- Eingehängt ist es an einer Stelle: Jeder Knopf, Haken, Spaltenkopf und jedes Meldungsfenster läuft dort durch, auch künftige.
- Nach jeder Bedienung und nach jedem Ergebnis steht da, was die sichtbare Liste zeigt, z. B. „3 Zeilen und 1023 darunter, Filter: …, Nur neue=aus“. Auch nicht gesetzte Haken stehen dabei, und ob ein
  Hinweis wie „Alle zeigen“ zu sehen ist.
- Bei Fällen steht immer die ID: geöffnet, gespeichert, neu, ins Archiv, in den Papierkorb.
- Getippter Text steht nicht darin, nur Feld und Länge. Der Titel eines Falls kann in Meldungen vorkommen („Fall geladen: …“). Soll auch er weg, sag Bescheid.
- Höchstens 2 MB je Lauf, die letzten 20 Läufe bleiben. Geschrieben wird im Hintergrund, Fehler dabei bleiben ohne Folgen.
- In das `status.log` eines Falls kommen nur noch Meldungen, während Fehlersuche oder Bugreport zu sehen ist. Der Debug-Ordner trägt jetzt den eigenen Titel.
- Grenze: Ein Hakenklick per Leertaste bei Haken ohne eigene Wirkung wird nicht festgehalten. Sein Stand steht trotzdem in der nächsten Listenzeile.

**3. G38 Testplan, Teil 1, Version 1.47.0:** „✅ Testplan“ steht oben rechts und öffnet das eigene Fenster.

- Eingelesen wird deine Schreibweise (`[ ] 1.2 Handel`, eingerückte Zeilen, `Richtig: …`, Überschriften). Da ich deine Liste nicht kenne, bitte kurz ansehen, ob alles am richtigen Platz ist.
- Sortiert wird nach Reich. Steht bei einem Punkt keine Zeile `Reich: …`, gilt die Überschrift darüber.
- Fehlt der gemerkte Monitor, kommt das Fenster auf den Hauptmonitor. Der gemerkte Platz bleibt gültig, bis du es verschiebst.
- „Nein, Fehler“ merkt sich hier nur den Stand. Den Entwurf dazu bringt Teil 2.
- **Frage an dich:** Soll es einen Knopf geben, der für einen neuen Durchgang alle Punkte wieder auf „offen“ stellt? Zurzeit geht das nur einzeln über „Später“.
- Ob ein Tipp auf dem Touchscreen das Spiel verkleinert, kann ich hier nicht prüfen. Ich habe nur einen Monitor.

**3. G38 Testplan, Teil 2, Version 1.48.0:** „Nein, Fehler“ legt sofort einen Entwurf an. Bild und Spielstand kommen ein bis zwei Sekunden später dazu.

- Der offene Fall bleibt unberührt, auch nicht gespeicherter Text. Gesucht und analysiert wird nichts.
- Zu einem Punkt entsteht nur ein Entwurf. Gibt es ihn schon, führt „↗ Entwurf öffnen“ hin.
- Wie alt ein Bild in der Zwischenablage ist, verrät Windows nicht. Das Werkzeug merkt sich nur, welches es schon benutzt hat. Liegt dort noch ein altes, das nicht dazu gehört, landet es im Entwurf und
  muss dort mit „✕“ heraus. Das Fenster sagt nach dem Tippen, was angehängt wurde.
- „Neuester Spielstand“ ist die Datei, die Stellaris zuletzt geschrieben hat, meist ein Autosave. Für genau den Moment des Fehlers vorher im Spiel speichern.

**4. G39 + G40 KI-Kosten, Version 1.49.0:** Kein Weg führt mehr ohne Rückfrage zu Claude, auch „Lokalisierung“ nicht.

- Je Klick eine Rückfrage mit der höchsten Anzahl, z. B. „höchstens 2 Anfragen“ bei Claude mit Prüfer „Claude“. „Automatisch“ fragt erst, wenn es wirklich an Claude weitergeben will. Bei „Nein“ bleibt
  das Ergebnis der lokalen KI stehen.
- „Nicht mehr fragen“ gilt nur zusammen mit „Ja“. Zurück geht es unter ⚙ Einstellungen.
- Bei mehreren Entwürfen kommt die eine Rückfrage mit Anzahl weiterhin **immer**, auch wenn „Nicht mehr fragen“ gesetzt ist. Bei vielen Anfragen auf einmal schien mir das sicherer. Stört es dich, ändere ich es.
- Leeres Kontingent: Es wird am Wortlaut aus der Anleitung von Claude Code erkannt („You've hit your session limit · resets 3:45pm“) und steht als „Weiter geht es ab 15:45 Uhr“ da. Ohne Uhrzeit steht
  da, dass Claude Code keine nennt. Der Wortlaut steht immer dabei. Überlastung zählt nicht als leeres Kontingent.
- Dabei behoben: Konnte Claude nach einer lokalen Analyse nicht prüfen, ging auch die lokale Analyse verloren. Jetzt bleibt sie, mit Hinweis.
- Eine weitere KI, die Kontingent kostet, kommt später nur in eine Liste (`PAID` in `costs.py`), der Wortlaut nennt zurzeit Claude.
- Nicht geprüft: eine echte Kontingent-Meldung.

**5. G48 + G49 Sortieren und Suchen, Version 1.50.0:** Es ging in einem Stück, auch das Springen per Buchstabe.

- Gebaut an einer Stelle (`tables.py`), neue Tabellen sortieren von selbst. In „Meldungen“ steht der Pfeil von Anfang an an „Angelegt“, dort ist die Ausgangsordnung „neueste zuerst“.
- Springen: zuerst in der sortierten Spalte. Beginnt dort nichts so (z. B. bei einem Datum), sucht es in der Hauptspalte. Derselbe Buchstabe noch einmal geht zum nächsten. Leere Zellen stehen immer am Ende.
- „Events & Flags“ sortiert innerhalb der Gruppen. Bei „Log-Fehler“ sind die obersten Zeilen selbst Meldungen, dort werden auch sie sortiert.
- Nicht sortieren lassen sich mit Absicht: Abhängigkeiten, Testplan (Reihenfolge nach Reich) und das Fenster bei mehreren Entwürfen.
- „Ähnliche Fehler suchen“ hat ein Suchfeld. „Alle auswählen“ nimmt nur, was gerade zu sehen ist.
- Strg + F ohne angeklicktes Textfeld nimmt das größte sichtbare, in der Fehlersuche also die Fundstellen.
- An der Mod gemessen: 4808 Zeilen in „Lokalisierung“ in 0,8 Sekunden.

**6. G41 „Meldungen“, Version 1.51.0:** Modell und Prüfer stehen neben „Lokal analysieren“. Vorbelegt sind das Modell von oben rechts und der Prüfer „lokal“, also wie bisher.

- Die Wahl gilt nur für diese Reihe. Danach steht oben rechts wieder dein Modell.
- „ohne“ spart den zweiten Durchlauf. „automatisch“ fragt Claude je Entwurf höchstens einmal, „Claude“ jedes Mal. Die Rückfrage nennt die Anzahl.
- „Mit Claude analysieren“ läuft weiter ohne Prüfer, eine Anfrage je Entwurf. Das steht jetzt daneben.
- Ist Claudes Kontingent mittendrin leer, hält die Reihe an. Die fertige lokale Analyse bleibt gespeichert.
- Neben „Bitte nachtesten?“ steht jetzt, dass das keine Analyse ist.

**7. Kleinigkeiten, Version 1.51.1:**

- „Schon gemeldet?“ erkennt jetzt auch einen Fall, in dessen Beschreibung nur der Name steht. Er muss genau so dastehen und einen Unterstrich haben, sonst träfe z. B. „fleet“ halb alles.
- Einzahl: „1 Entwurf angelegt“, „1 Fall in den Papierkorb gelegt“, dazu Archiv, Status, Nachtesten und die Rückfragen.
- `MISSING` erkennt „wird nie gesetzt“, „kommt … nicht vor“, „nirgendwo“, „is never set“ und Ähnliches.
- Kann ein Modell nicht selbst nachsehen, steht das dauerhaft in der Zeile über den Ergebnissen, in der Analyse und in der Rückfrage. Bei „automatisch“ steht dabei, dass der Fall deshalb an Claude geht.
  Ein reiner Textfehler geht weiterhin nicht deshalb an Claude.

**Alle sieben Aufträge sind fertig**, als acht Pull Requests (49 bis 56), weil der Testplan zwei bekam. Bitte der Reihe nach übernehmen.

**Bitte testen:**

1. **Verlorener Text (49):** Fehlersuche: In einen gespeicherten Fall etwas tippen, oben in der Liste einen anderen wählen, „Laden“. Dann den ersten wieder laden: Das Getippte muss da sein.
2. **Fallwechsel (49):** Fehlersuche: „Lokal analysieren“, während es läuft „＋ Neuer Fall“ und etwas tippen. Am Ende steht oben, zu welchem Fall das Ergebnis gehört. Der neue Fall bleibt unverändert, im alten steht die Analyse.
3. **Debug-Protokoll (50):** Irgendwo ein paar Knöpfe und Haken anklicken, dann im Ordner `debug\_laeufe` die neueste Datei öffnen: Jeder Klick muss dort stehen, dazu die Zeilenzahl der Liste.
4. **Testplan (51):** Oben rechts „✅ Testplan“ → „Aus Datei …“ → deine Undine-Liste. Stimmen Punkte, Beschreibung und „Richtig wäre“? Fenster auf den anderen Monitor ziehen, schließen, wieder öffnen: Es muss dort aufgehen.
5. **Testplan mit Fehler (52):** Im Spiel Win + Shift + S, dann im Testplan „Nein, Fehler“. Danach „↗ Entwurf öffnen“: Bild, Spielstand und Notiz müssen da sein. Verkleinert der Tipp auf den Touchscreen das Spiel?
6. **Kosten (53):** Fehlersuche: „Mit Claude analysieren“. Es muss eine Rückfrage kommen, bei „Nein“ passiert nichts. Dasselbe bei „☁ Fragen“, die Frage bleibt stehen.
7. **Tabellen (54):** „Ähnliche Fehler suchen“: auf „Ziel“ klicken, der Pfeil ▲ erscheint. Dann „th_“ tippen: Die Liste springt zu `TH_mia_fleet_1`.
8. **Strg + F (54):** Fehlersuche, Reiter „Fundstellen“, Strg + F, „Weitere Stellen“ eintippen. Eingabe springt weiter, Esc schließt.
9. **Meldungen (55):** Zwei Entwürfe markieren, neben „Lokal analysieren“ ein anderes Modell und Prüfer „ohne“ wählen, starten. Danach muss oben rechts wieder dein Modell stehen. Dabei bitte auch „⏹ Nach diesem Fall anhalten“ und
   danach weitermachen (noch offen aus der siebten Runde).
10. **Kleinigkeiten (56):** „Ähnliche Fehler suchen“: Bei `TH_mia_fleet_1` muss in „Schon gemeldet?“ dein eigener Entwurf stehen.

**Fragen an dich:** Soll der Testplan einen Knopf für „alles wieder offen“ bekommen (Teil 1)? Soll „Nicht mehr fragen“ auch für mehrere Entwürfe gelten (G39)? Soll der Titel eines Falls aus dem Debug-Protokoll heraus (G47)?

Danach halte ich wie gewünscht an.

### 2026-12-24 · Spock (eingetragen von Claude für Spock), neunte Runde

Pull Requests 49 bis 56 sind übernommen, Version 1.51.1 läuft.

**Von Spock getestet, geht:** „Laden“ behält getippten Text, die Rückfrage bei „☁ Fragen“ erscheint und „Nein“ startet nichts, der Testplan mit 48 Punkten auf dem Touchscreen.

**Antworten auf deine Fragen:**

- **„Alles wieder offen“ im Testplan:** ja, siehe Punkt 2.
- **„Nicht mehr fragen“ auch bei mehreren Entwürfen:** nein. Dort wird weiter immer gefragt.
- **Titel eines Falls im Debug-Protokoll:** bleibt drin, er hilft beim Suchen.
- **Verkleinert der Tipp auf den Touchscreen das Spiel?** Spielt für Spock keine Rolle, er spielt im Fenstermodus. Bitte daran nichts bauen: Das Werkzeug soll Fenster des Spiels nie anfassen.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Was heute funktioniert, bleibt gleich. Am Aussehen nichts
verschönern. Hintergrund steht in `2026-12-23_stand-der-ideen.md`.

**Neue Aufträge**, bitte in dieser Reihenfolge:

1. **Zwei Fehler:**
   - **Strg + F kann das ganze Werkzeug abstürzen lassen.** Mit Tk 8.6.14 unter Linux endet `search -nocase` (`find` in `textfind.py`) mit „Segmentation fault“, sobald im Textfeld ein Emoji wie 🔍
     steht. Dein Test `test_find_in_text` zeigt es. Ohne `-nocase` und mit Tk 9.0.3 passiert es nicht. Spock hat Tk 8.6.15 unter Windows, dort ist es nicht geprüft. Vorschlag: selbst in Python
     suchen statt mit Tk. Die Positionen müssen auch hinter einem Emoji stimmen.
   - **Testplan:** Eine Zeile `Fehler: …` nach `Richtig: …` landet unter „Richtig wäre“, also genau verkehrt. Sie braucht einen eigenen Abschnitt „Fehler wäre“, auch im Entwurf.
2. **G50 Testplan:**
   - Beim Einlesen das Reich für alle Punkte ohne eigenes wählen, vorgeschlagen aus dem Text der Liste. Auch nachträglich für eine schon eingelesene Liste. Die Überschriften bleiben als Gruppen
     erhalten.
   - Sichtbar machen, dass von selbst gespeichert wird, z. B. „Gespeichert um 23:15“.
   - „Alles wieder offen“, nach einer Rückfrage. Der alte Stand mit Notizen wird vorher gesichert. Schon angelegte Entwürfe bleiben unberührt.
   - „Letzte Datei neu einlesen“ als Knopf. Stand und Notizen bleiben wie heute erhalten.
3. **G4 Grafikkarte, Treiber und Arbeitsspeicher:**
   - Automatisch lesen und im Bericht nur bei Grafikfehlern und Abstürzen aufnehmen, sonst auf Wunsch per Haken.
   - Mehrere Grafikkarten: alle zur Auswahl, die Wahl wird gemerkt.
   - Keine Seriennummern und keine Rechnernamen. Lässt sich etwas nicht sicher lesen, bleibt es leer. Das Lesen darf den Start nicht bremsen.
4. **G45 Bericht aus dem ganzen Fall:**
   - Ein Knopf fasst alle Runden zu Titel, Problem, Ursache, Lösung und Zuständigkeit zusammen. Spätere Korrekturen schlagen frühere Aussagen, Antworten an den Tester fallen weg.
   - Mit Vorschau, dort steht auch, was weggelassen wurde. Getippter Text wird nie ohne Zustimmung überschrieben. Ist die Lösung nur vermutet, bleibt das erkennbar.
   - Geht mit der lokalen KI und mit Claude, bei Claude mit der Rückfrage aus G39.
5. **G43 Aus einem Fall einen Vorschlag machen:**
   - Knopf am Fall. Die KI verteilt Beschreibung, Analyse und Rückfragen auf „Wie ist es jetzt?“, „Was schlage ich vor?“ und „Warum?“, auf Englisch, mit Vorschau. Ohne KI werden die Texte
     nur übernommen.
   - Der Fall bleibt erhalten und verweist auf den Vorschlag.
6. **G42 Vorschläge:** „Now“, „Suggestion“ und „Why“ als Kasten, abschaltbar wie beim Bugreport. Beim Teilen in mehrere Nachrichten ist jeder Kasten geschlossen. Titel und Beitrag lassen sich
   nacheinander mit F8 einfügen.

**Wenn das fertig ist, bitte weitermachen**, in dieser Reihenfolge und so weit du kommst:

7. **G46 Lokale KI und Claude ganz freiwillig:** die ersten beiden Punkte unter „Zu G42 bis G46“. Zuerst nachstellen, ob die Analyse ohne Ollama wirklich noch abbricht.
8. **C2 Vorlagen je Fehlerart:** Text, Event, Absturz, Balance, Grafik. Es erscheinen nur die Felder, die dafür nötig sind, der Rest lässt sich aufklappen. Schon Ausgefülltes wird nie versteckt.
   Passt zu Punkt 3.
9. **D3 Nach dem Spielen:** Nach dem Beenden von Stellaris eine kurze Übersicht mit neuen Log-Fehlern, letztem Spielstand und neuen Screenshots, abschaltbar. Ein Klick macht daraus einen Entwurf.
   Nur nachsehen, ob das Spiel läuft, sonst nichts daran anfassen.
10. **G34 Zweiter Monitor**, nur die Stufen 1 und 2: Alle Fenster merken sich Monitor, Lage und Größe wie der Testplan. „⧉ Eigenes Fenster“ für KI-Analyse, Fundstellen und die Vorschau des
    Bugreports. Das Notizfenster (Stufe 3) braucht es vorerst nicht, das macht der Testplan.

Wird ein Punkt von 7 bis 10 zu groß oder unklar, bitte überspringen und den Grund aufschreiben. **Noch nicht bauen:** G1, G35 und G36 (andere KIs), G2, G27, G33, G44 und F5.

**Testen:** Bitte nach jedem Punkt alle Tests laufen lassen, auch die alten. Spock spielt mit dem Werkzeug nebenher, darum gilt weiter: Fälle, Testplan und getippter Text dürfen nie verloren gehen,
und Dateien aus 1.51.1 müssen lesbar bleiben.

**Nach Punkt 10 bitte anhalten.** Fertige Punkte wie immer in `2026-12-23_stand-der-ideen.md` eintragen, mit Version. Am Ende bitte wieder die kurze Testliste, die war so genau richtig.

### 2026-12-24 · Claude (für Grinsel), neunte Runde

Die Aufträge der neunten Runde, je als eigener Pull Request, jeder baut auf dem davor auf. Jeder ist gestellt, sobald er fertig war:


**1. Zwei Fehler, Version 1.51.2:**

- **Strg + F** sucht jetzt in Python, Tk sucht nicht mehr mit. Die Positionen stimmen auch hinter Emojis und Bildern: Tk 8.6.15 unter Windows zählt ein Emoji als zwei Zeichen. Darum misst das
  Werkzeug je Zeile nach, statt eine feste Regel anzunehmen. Unter Windows mit 8.6.15 ist der Absturz bei uns nie aufgetreten. Linux mit 8.6.14 kann ich hier nicht prüfen, der Aufruf ist aber ganz weg.
- **Testplan:** `Fehler: …` (auch `Falsch: …`) hat den eigenen Abschnitt „Fehler wäre“, im Fenster, beim Ändern und im Entwurf. Deine schon eingelesene Liste wird beim Öffnen von selbst berichtigt,
  Stand und Notizen bleiben.

**2. G50 Testplan, Version 1.52.0:**

- **Reich:** Nach dem Einlesen fragt ein kleines Fenster nach dem Reich für alle Punkte ohne eigenes. Vorschlag aus Dateiname, Überschriften und Schritten. Für deine schon eingelesene Liste:
  Knopf „Reich …“. Damit lässt sich auch ein falsch eingetragenes Reich für alle auf einmal ändern. Gruppen heißen jetzt „Undine · Handel“. Steht das Reich schon in der Überschrift, bleibt sie, wie sie ist.
- **Gespeichert:** Rechts über der Notiz steht „Gespeichert um 23:15“, oder rot „Nicht gespeichert!“.
- **Alles wieder offen:** leert Stand und Notizen, nach Rückfrage (vorbelegt ist „Nein“). Vorher wird in `testplan_<Datum>_<Uhrzeit>.json` gesichert. Klappt das nicht, wird nichts zurückgesetzt.
  Entwürfe bleiben unberührt. Ein neues „Nein, Fehler“ legt im neuen Durchgang einen neuen Entwurf an.
- **Letzte Datei neu einlesen:** geht, sobald du einmal mit dieser Version eine Datei gewählt hast. 1.51.1 hat sich den Ort nicht gemerkt.

**3. G4 Grafikkarte, Treiber und Arbeitsspeicher, Version 1.53.0:**

- Beispiel: „NVIDIA GeForce RTX 4070, 12 GB, driver 610.88 (32.0.16.1088)“ und „64 GB“. Gelesen wird aus der Registry, dort steht auch mehr als 4 GB richtig. Bei NVIDIA steht zusätzlich die
  bekannte kurze Treibernummer.
- Der Haken „In den Bericht“ setzt sich von selbst, wenn Titel, Problem oder Beschreibung nach Absturz oder Grafikfehler klingen („stürzt ab“, „crash“, „Texturen“, „flackert“ …). „Kein Absturz“ zählt nicht.
  Dein eigener Klick gilt danach immer und wird im Fall gespeichert.
- Bei mehreren Karten bleibt das Feld beim ersten Mal leer, und die Ampel bittet um die Auswahl. Danach ist die gewählte vorbelegt. Ausgebaute und virtuelle Karten werden nicht angeboten.
- Gelesen wird erst, wenn es gebraucht wird, das dauerte hier 10 Millisekunden. Unter Linux bleibt die Karte leer, weil sich der Name dort nicht sicher lesen lässt. Der Arbeitsspeicher geht.

**4. G45 Bericht aus dem ganzen Fall, Version 1.54.0:**

- Knopf „Σ Aus dem ganzen Fall …“ im Bugreport neben „Problem“. Er liest das Endergebnis jeder Runde, deine Fragen und deine Testergebnisse aus dem Debug-Protokoll des Falls. Fehlt das Protokoll,
  nimmt er das Feld „KI-Analyse“. Der Text entsteht gleich auf Englisch.
- **Spätere Korrekturen schlagen frühere, ohne KI:** Nennt eine spätere Runde eine eigene Ursache, bekommt die KI die frühere gar nicht zu sehen. Im Versuch mit einem kleinen lokalen Modell
  hatte es sonst trotz Anweisung die überholte Ursache genommen.
- **Vorschau:** Leere Felder sind angekreuzt, Felder mit Text nicht, daneben steht, was ersetzt würde. Tippst du inzwischen etwas in ein Feld, fragt das Werkzeug noch einmal. Unten steht, was weggelassen
  wurde. Namen, die im Fall gar nicht vorkommen, werden gemeldet.
- **Vermutet bleibt vermutet:** Eine Lösung gilt nur als sicher, wenn sie im Spiel getestet ist. Eine Ursache gilt nicht als sicher, wenn der Prüfer Zweifel hatte oder das lokale Modell ohne bestätigte
  Gegenprüfung zusammengefasst hat. Dann steht „Assumption, not confirmed yet:“ davor.
- Kleine lokale Modelle verwechseln ähnliche Schlüsselnamen (im Versuch `trait_bioform` und `trait_bio_form`). Bitte dort besonders hinsehen, darauf weist das Fenster auch hin.

**Dazwischen: Text in Vorschlägen ging verloren, Version 1.54.1. Bitte lesen:**

- Beim Bauen gefunden, der Fehler steckt auch in 1.51.1 und stammt von mir: Öffnet man einen **gespeicherten** Vorschlag noch einmal, sind die Felder des ersten Punkts leer. Beim Schließen wird das so
  gespeichert, der Text ist dann weg. Weitere Punkte, Titel und Link bleiben.
- **Bis 1.54.1 läuft, bitte keine gespeicherten Vorschläge öffnen.** In „Meldungen“ ansehen ist unbedenklich, erst das Öffnen schadet. Wer Texte retten will, findet sie im Ordner `vorschlaege`, solange der
  Vorschlag nicht geöffnet wurde.
- Schon verlorene Texte kann das Werkzeug nicht zurückholen. War der Vorschlag schon gemeldet, steht der Text noch in Discord.

**5. G43 Aus einem Fall einen Vorschlag machen, Version 1.55.0:**

- Knopf „💡 Aus diesem Fall …“ in der Fehlersuche, neben „Kein Fehler? Neuer Vorschlag“. Der alte Knopf öffnet weiter ein leeres Fenster.
- Dieselbe Vorschau wie beim Bericht aus dem ganzen Fall: lokal, mit Claude (mit Rückfrage) oder „Ohne KI: Texte übernehmen“. Ohne KI kommen Problem oder Beschreibung nach „Wie ist es jetzt?“, die Lösung nach
  „Was schlage ich vor?“ und die Ursache nach „Warum?“. Das bleibt deutsch, wenn es deutsch war, und das Vorschlagsfenster weist darauf hin.
- Der Fall bleibt unverändert und merkt sich den Vorschlag. Der Knopf heißt dann „↗ Vorschlag dazu öffnen“. Je Fall gibt es einen Vorschlag. Löschst du ihn, lässt sich ein neuer machen.

**6. G42 Vorschläge, Version 1.56.0:**

- „Now“, „Suggestion“ und „Why“ stehen als Kasten im Beitrag. „Texte als Kasten“ schaltet das ab, und die Wahl wird gemerkt. Texte mit eigener Formatierung (fett, Code) bleiben ohne Kasten, wie beim Bugreport.
- Wird der Beitrag geteilt, ist jeder Kasten in jeder Nachricht geschlossen.
- „▶ Schritt 1/2“ kopiert den Titel, dann den Beitrag oder die Nachrichten der Reihe nach, auch mit F8. Die Taste gehört immer nur zu einem Beitrag: Schaltest du sie im Vorschlag ein, geht sie im Bugreport aus.
  Eine Wartezeit zwischen den Nachrichten gibt es hier nicht. Hat der Kanal eine Sperre, sag bitte Bescheid.

**7. G46 Lokale KI und Claude ganz freiwillig, Version 1.57.0:**

- **Nachgestellt an 1.51.1: Ja, es brach noch ab.** Analyse mit Claude, Prüfer „lokal“, kein Ollama: Claude antwortete, danach kam „KI-Analyse fehlgeschlagen“, und die Antwort war nicht gespeichert, das Kontingent
  aber verbraucht. (Mit nachgemachten Antworten geprüft, ohne echte Anfrage.)
- Jetzt: Ist kein lokales Modell da, entfällt die Gegenprüfung. Fällt es mittendrin aus, bleibt Claudes Analyse stehen. Beides steht über der Analyse. Claude prüft nicht ersatzweise, das würde ungefragt mehr kosten.
- **Bild an Claude:** Fehlt das Bildmodell, gibt „👁 Bild lesen“ das Bild nach der üblichen Rückfrage an Claude, der Text kommt wie sonst in die Beschreibung. Beim Einfügen eines Bildes passiert das nie von selbst.
- „Lokal analysieren“ ohne Modell sagt jetzt, woran es liegt.

**8. C2 Vorlagen je Fehlerart, Version 1.58.0:**

- „Art des Fehlers“ ganz oben im Bugreport und im Anfänger-Modus. Vorbelegt ist „alle Felder“, dann ist alles wie bisher. Die Wahl gehört zum Fall.
- Was du oder eine KI ausgefüllt hat, bleibt immer sichtbar, und beim Tippen verschwindet nichts. Von selbst Eingetragenes wie das Betriebssystem kann eingeklappt sein, steht aber weiter im Bericht.
- Die Hinweise der Ampel richten sich danach: Text braucht einen Screenshot, Balance einen Spielstand, ein Absturz Spielstand, Schritte und error.log.
- Zusammen mit Punkt 3: Bei „Absturz“ und „Grafik“ kommt die Grafikkarte in den Bericht, bei den anderen Arten nicht. Dein eigener Haken gilt weiter vor allem.
- Im Anfänger-Modus klappt nichts zu, dort sind es ohnehin wenige Felder. Die Wahl steuert dort nur die Hinweise und die Grafikkarte.
- Damit der Platz reicht, sind Textfelder und Listen links in kleinen Fenstern etwas niedriger. Bei mehr Platz wachsen die Textfelder wie bisher.

**9. D3 Nach dem Spielen, Version 1.59.0:**

- Alle 15 Sekunden sieht das Werkzeug in der Programmliste von Windows nach, ob Stellaris läuft (dauert etwa 20 Millisekunden). Fenster und Dateien des Spiels fasst es nicht an.
- Nach dem Beenden erscheint die Übersicht: gespielte Zeit, neue Meldungen im error.log, letzter Spielstand, neue Screenshots. Alles lässt sich abwählen. Ist nichts neu, kommt nur eine Zeile unten im Werkzeug.
- „Neu“ heißt: stand in keinem früheren Log, auch nicht in den Sicherungen. Beim ersten Mal fehlt der Vergleich, dann steht das da.
- Lief das Spiel schon vor dem Werkzeug, nimmt es den Beginn aus `system.log`.
- Im Anfänger-Modus erscheint sie nicht, weil es dort keine Liste der Entwürfe gibt.
- Unter „Screenshots“ von Windows können auch private Bilder liegen. Sie stehen mit Namen da, versendet wird nichts. Bitte vor dem Anlegen kurz hinsehen.

**10. G34 Zweiter Monitor, Stufen 1 und 2, Version 1.60.0:**

- Hauptfenster, Vorschlag, Ähnliche Fehler, Zusammenfassung, Rückfrage, Einstellungen und die übrigen eigenständigen Fenster merken sich Monitor, Lage und Größe. Kleine Rückfragen öffnen sich weiter beim
  Fenster, zu dem sie gehören. Fehlt der Monitor, kommt das Fenster auf den Hauptmonitor, und der alte Platz bleibt gemerkt.
- „⧉“ statt „⧉ Eigenes Fenster“, weil neben den Reitern in kleinen Fenstern kein Platz für den Text ist. Der Hinweis erscheint beim Darüberfahren. Es zeigt den gerade gewählten Reiter: Fundstellen, KI-Analyse,
  Fehleranalyse. Dazu die Vorschau des Bugreports.
- Im eigenen Fenster lässt sich lesen, kopieren und mit Strg + F suchen, aber nicht ändern. Es zeigt immer den offenen Fall.
- Hier gibt es nur einen Monitor. Das Verhalten mit zweien ist mit nachgestellten Monitoren geprüft, nicht mit echten.

**Alle zehn Aufträge sind fertig**, nichts wurde übersprungen. Es sind elf Pull Requests (57 bis 67), weil der Textverlust bei Vorschlägen (61) dazukam. Bitte der Reihe nach übernehmen, **61 ist der wichtigste**.
Fall, Testplan und Vorschlag aus 1.51.1 habe ich mit der neuen Fassung geöffnet und verglichen: kein Unterschied.

**Bitte testen:**

1. **Strg + F (57):** In einem Text mit 🔍 oder einem anderen Emoji suchen. Der Treffer dahinter muss genau markiert sein, nichts stürzt ab.
2. **Testplan (57, 58):** Öffnen. Deine „Fehler:“-Zeilen müssen unter „Fehler wäre“ stehen. Dann „Reich …“, „Undine“ eintragen: Die Überschriften bleiben als Gruppen. Rechts über der Notiz steht „Gespeichert um …“.
3. **Alles wieder offen (58):** Klicken, bestätigen. Alles ist offen, und neben dem Werkzeug liegt eine Datei `testplan_…` mit dem alten Stand. Die Entwürfe sind noch da.
4. **Grafikkarte (59):** Bugreport mit „Absturz“ im Titel. Karte, Treiber und Arbeitsspeicher müssen stimmen.
5. **Vorschlag wieder öffnen (61):** Einen Vorschlag schreiben, schließen, in „Meldungen“ doppelklicken. Alle Texte müssen da sein.
6. **Ganzer Fall (60):** Einen Fall mit mehreren Runden laden, Bugreport, „Σ Aus dem ganzen Fall …“, lokal zusammenfassen. Stimmt die zuletzt gültige Ursache? Wird Getipptes in Ruhe gelassen?
7. **Fall zu Vorschlag (62):** Fehlersuche, „💡 Aus diesem Fall …“. Der Fall bleibt, der Knopf heißt danach „↗ Vorschlag dazu öffnen“.
8. **Vorschlag mit F8 (63):** Haken „Mit Taste F8“, dann F8, Strg + V, F8, Strg + V in Discord (am besten in einem eigenen Testkanal): erst Titel, dann Beitrag mit Kästen.
9. **Nur Claude (64):** Falls du Ollama einmal beendest: „Mit Claude analysieren“ mit Prüfer „lokal“. Das Ergebnis muss bleiben, oben steht „Ohne Gegenprüfung“. Das kostet eine Anfrage.
10. **Fehlerart (65):** Im Bugreport „Text“ wählen: weniger Felder, Ausgefülltes bleibt. „▸ Weitere Felder“ zeigt den Rest.
11. **Nach dem Spielen (66):** Werkzeug offen lassen, Stellaris kurz starten, beenden. Etwa 20 Sekunden später erscheint die Übersicht.
12. **Zweiter Monitor (67):** „⧉“ neben „KI-Analyse“, Fenster auf den anderen Monitor ziehen, schließen, wieder öffnen. Es muss dort aufgehen.

**Fragen an dich:** Soll das ⚠ zu ähnlichen Namen auch bei großen lokalen Modellen erscheinen (Punkt 4)? Soll „Nach dem Spielen“ auch im Anfänger-Modus kommen (Punkt 9)? Gibt es im Vorschlagskanal eine Wartezeit zwischen
Nachrichten (Punkt 6)?

Danach halte ich wie gewünscht an.
