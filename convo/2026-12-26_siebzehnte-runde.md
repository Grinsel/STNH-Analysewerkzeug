# Siebzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: testen). Die Pull Requests sind übernommen, die Fragen am Ende sind beantwortet.
Ergebnis: Vorschlag aus „Meldungen“ (G90) ist 1.95.0. Bessere Tags (G91) sind 1.95.1. Staatselemente und Claude als Prüfer (G92) sind 1.96.0.

## 2026-12-26 · Spock (eingetragen von Claude für Spock)

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf `master` (1.94.0) auf. Nach jedem Punkt alle Tests laufen lassen. Fälle,
Vorschläge, Testplan und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G90 Aus „Meldungen“ einen Vorschlag machen:** siehe unten.
2. **G91 Tags besser vorschlagen:** siehe unten.
3. **G92 Großprüfung für weitere Bereiche, zuerst Staatselemente:** siehe unten.

### Zu G90: Aus „Meldungen“ einen Vorschlag machen

**Anlass:** Spock wollte aus einem Entwurf einen Vorschlag machen und hat in „Meldungen“ nichts dazu gefunden. Den Weg gibt es schon (G43), aber nur als Knopf „💡 Aus diesem Fall …“ in der Fehlersuche, und nur bei geöffnetem Fall.

- Im Rechtsklick-Menü von „Meldungen“ ein Eintrag „💡 Vorschlag daraus machen …“. Er öffnet den Fall und dann dieselbe Vorschau wie der vorhandene Knopf (`digest.to_suggestion`), also nichts Zweites daneben bauen.
- Gibt es zu dem Fall schon einen Vorschlag, heißt der Eintrag „↗ Vorschlag dazu öffnen“, wie beim Knopf.
- Nur bei genau einem markierten Fall. Bei Vorschlägen und während eine KI läuft ist der Eintrag grau.
- Der Fall bleibt mit allem Inhalt erhalten. Ist der Vorschlag angelegt, soll der Fall nicht weiter als offener Entwurf in der Liste stehen: Das Werkzeug fragt einmal, ob der Fall ins Archiv soll. Bei „Nein“ bleibt alles, wie es ist.
- Der offene Fall wird vorher gespeichert, wie beim normalen Öffnen.

**Prüffall:** Entwurf „Anführer bekommen beim Aufstieg unpassende Eigenschaften angeboten“. Dort steht alles in der Beschreibung, der Bugreport ist leer.

### Zu G91: Tags besser vorschlagen

**Anlass:** Bei 21 von 38 Fällen kommt nur „Bug“ und „To be Categorized“. `tag_proposal` in `pages.py` nimmt nur Dateien aus den Treffern der Fehlersuche. „Was / Wo“ zählt in `tags.suggest` nur, wenn es mit `localisation/` anfängt.

- Dateipfade aus „Was / Wo“ genauso auswerten wie die Treffer, also auch `events/…`, `map/…`, `common/…`, `interface/…` und `gfx/…`.
- Dateipfade aus dem Feld „Ursache“ ebenfalls.
- Weiter ohne KI und nur aus dem, was im Fall steht. Eigene Tags bleiben unverändert, gemeldete Fälle auch.

**Schon ausprobiert (Claude für Spock), nur nachgerechnet, nicht eingebaut:** Mit „Was / Wo“ sinkt die Zahl der Fälle mit „To be Categorized“ von 21 auf 18, mit der „Ursache“ dazu auf 11. Die Ursache bringt also am meisten. Sie nennt aber manchmal
auch Dateien am Rand: Bei „Xindi fehlen auf der Karte 1400+“ kommt neben „Generation (Map)“ auch „Event“ heraus, das passt hier. Kommt durch die Ursache zu viel zusammen, soll „Was / Wo“ Vorrang haben.

### Zu G92: Großprüfung für weitere Bereiche, zuerst Staatselemente

**Anlass:** Das nächste Großprojekt von Spock sind die Staatselemente („Regierung reformieren“), 364 Stück in `common/governments/civics` ohne Ursprünge, 57 davon fest abgeschaltet. Ein einzelner Fall schafft das nicht: Die lokale KI hört nach 12 Schritten
oder 480 Sekunden auf. Die Großprüfung (`sweep.py`) arbeitet in Häppchen und macht nach einem Neustart weiter, kennt bisher aber nur die Anführereigenschaften. Weitere Großprüfungen kommen später dazu.

- **Neuer Bereich „Staatselemente“** neben `traits.py`, gleiche Bedienung, gleiches Anhalten und Weitermachen. Anführereigenschaften bleiben, wie sie sind, ihre Ergebnisse auch.
- Der Aufbau soll so sein, dass ein weiterer Bereich später nur ein weiteres Modul ist. Steht in `sweep.py` noch etwas nur für Eigenschaften (zum Beispiel `world.traits`), bitte allgemein machen.
- Abgeschaltete Staatselemente (`always = no`) werden nicht geprüft, aber gezählt.
- **Ohne KI, sicher:** Text fehlt oder zeigt einen Schlüssel; auf Deutsch noch Englisch, auch bei den Modifikatoren, die im Tooltip erscheinen; der zugehörige Ratsposten (`common/governments/councilors`) hat fehlende Texte; der Text nennt ein Gebäude, das es
  unter diesem Schlüssel nicht gibt oder das abgeschaltet ist. Gibt es in der Mod ein Gebäude mit demselben Namen und anderem Schlüssel, bitte dazuschreiben, dann ist es meist nur ein falscher Verweis.
- **Mit der lokalen KI:** Passt der Text zur Wirkung? Hat das Staatselement überhaupt eine Wirkung? Passt es zu Star Trek, oder ist es ein Überbleibsel aus Vanilla?
- **Claude als Prüfer, nur auf Knopfdruck:** Nach dem lokalen Lauf lassen sich Zeilen mit „Verdacht“ markieren und von Claude gegenprüfen. Vorher zeigt das Werkzeug, wie viele Anfragen das werden. Das Ergebnis steht in der Zeile. Ist das Kontingent leer,
  bleibt der Rest stehen und lässt sich später fortsetzen. Von selbst fragt die Großprüfung Claude weiterhin nie. Gilt für alle Bereiche.

**Prüffälle** (Claude für Spock, im Code der Beta 7e555e79 gefunden, nicht alle im Spiel bestätigt):

- Zwölf Ratsposten ohne Text, zum Beispiel `councilor_merchant_guilds_custom_modifier_desc`
- `mod_planet_administrators_upkeep_mult` steht auf Deutsch noch auf Englisch (Effiziente Bürokratie)
- `civic_merchant_guilds` nennt `building_galactic_stock_exchange`, in der Mod heißt das Gebäude `building_galactic_exchange`

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste.

## 2026-12-26 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.94.0) auf.


**1. G90 Aus „Meldungen“ einen Vorschlag machen, Version 1.95.0:**

- Rechtsklick auf einen Fall, „💡 Vorschlag daraus machen …“. Der offene Fall wird gespeichert, der gewählte geöffnet, dann kommt die vorhandene Vorschau.
- Gibt es schon einen Vorschlag dazu, heißt der Eintrag „↗ Vorschlag dazu öffnen“ und öffnet ihn direkt. Der Fall selbst bleibt dabei, wo er ist, auch im Archiv.
- Die Frage nach dem Archiv kommt, sobald der Vorschlag angelegt ist, auch beim Knopf in der Fehlersuche. Gefragt wird nur bei Fällen, die noch nicht gemeldet sind.
- Dein Prüffall (alles in der Beschreibung, Bugreport leer) ist als Test nachgebaut. „Ohne KI: Texte übernehmen“ setzt die ganze Beschreibung in „Wie ist es jetzt?“, mit KI wird sie aufgeteilt.

**2. G91 Tags besser vorschlagen, Version 1.95.1:**

- Dateien aus „Was / Wo“ zählen jetzt wie die Treffer der Fehlersuche, auch `map/…` und `gfx/…`. Dateien aus der Ursache kommen dahinter dazu.
- Wird es zu viel (vier Tags neben „Open“), fällt zuerst weg, was nur aus der Ursache stammt. „Was / Wo“ und die Fehlersuche haben also immer Vorrang.
- Eigene Tags und gemeldete Fälle bleiben, wie sie sind. Deine Zahlen (21, 18, 11) kann ich ohne deine Fälle nicht nachrechnen, die Regeln sind als Tests nachgebaut.

**3. G92 Großprüfung für Staatselemente, Version 1.96.0:**

- „Bereich“ hat jetzt „Staatselemente“. Bei mir (Beta 287b59) sind das 364: 305 werden geprüft, 59 sind abgeschaltet und werden nur gezählt. Du hattest 57, vermutlich liegt es an der anderen Mod-Version.
- **Deine Prüffälle findet der Lauf ohne KI alle:** `mod_planet_administrators_upkeep_mult`, `building_galactic_stock_exchange` (mit dem Hinweis auf `building_galactic_exchange`) und die Ratsposten. Von den zwölf ohne Text zeigt er zehn, die anderen beiden
  gehören zu abgeschalteten Staatselementen.
- Bei Modifikatoren ohne jeden Text behauptet das Werkzeug nichts, zum Beispiel `envoys_add`: Solche Namen bildet das Spiel teilweise selbst. Ein gleicher Name auf Deutsch und Englisch zählt nur mit englischen Wörtern wie „of“, sonst stünde „Tal Shiar“ da.
- **Lokale KI:** etwa 30 Häppchen. Sie sieht auch den Ratsposten, welche Skripte nach dem Staatselement fragen, und ob es aus dem Grundspiel stammt und die Beschreibung dort gleich ist. „Keine Wirkung“ zählt nur, wenn das Werkzeug selbst auch keine findet,
  „Aus Vanilla“ nur bei Staatselementen, die es im Grundspiel gibt.
- **Claude als Prüfer:** Zeilen mit „Verdacht“ markieren, „☁ Von Claude gegenprüfen“. Die Zahl der Anfragen steht auf dem Knopf und in der Rückfrage, bis zu fünf Zeilen je Anfrage. Claude darf dabei in Mod und Grundspiel lesen. Das Urteil steht in der Spalte
  „Claude“ und später im Entwurf, der Grund unten. Ist das Kontingent leer, bleibt der Rest markiert. Gilt für beide Bereiche.
- Anführereigenschaften: an der echten Mod mit der alten Fassung verglichen, alle 1.083 Einträge und 99 Funde sind gleich. Gespeicherte Ergebnisse gelten also weiter.
- Ein weiterer Bereich ist jetzt ein Modul und eine Zeile in `sweep.AREAS`. Was es braucht, steht oben in `sweepbase.py`.

**Nicht geprüft:** Der Lauf mit einem echten lokalen Modell und mit echtem Claude über die Staatselemente. Beides ist nur mit nachgestellten Antworten getestet. Wie gut die KI „passt zu Star Trek“ beurteilt, zeigt erst dein Lauf.

**Alle drei Aufträge sind fertig.** Jetzt halte ich an.

**Bitte testen:**

1. **Vorschlag (111):** In „Meldungen“ Rechtsklick auf „Anführer bekommen beim Aufstieg …“, „💡 Vorschlag daraus machen …“, übernehmen, Frage nach dem Archiv.
2. **Tags (112):** Ein paar der 21 Fälle öffnen, die nur „To be Categorized“ hatten. Stimmt „Xindi fehlen auf der Karte 1400+“?
3. **Ohne KI (113):** Großprüfung, Bereich „Staatselemente“, „▶ Prüfen, ohne KI“. Sind unter „Gebäude“ falsche Treffer dabei?
4. **Lokale KI (113):** Ein paar Häppchen laufen lassen, anhalten, neu starten, weitermachen.
5. **Claude (113):** Zwei Zeilen mit „Verdacht“ markieren und gegenprüfen lassen. Passt die Zahl der Anfragen?

**Fragen:**

- Staatselemente ganz ohne Wirkung kann das Werkzeug auch ohne KI finden, so wie bei den Eigenschaften. Soll das als „sicher“ in die Liste, oder bleibt es wie bestellt eine Frage an die KI?
- 38 Ratsposten gehören zu keinem Staatselement (Forschung, Verteidigung und so weiter). Sollen die ein eigener Bereich werden?

## 2026-12-26 · Spock (eingetragen von Claude für Spock)

Antworten auf die zwei Fragen, der Auftrag dazu steht in `2026-12-26_achtzehnte-runde.md`:

- Staatselemente ganz ohne Wirkung: ohne KI finden, aber als „Verdacht“, nicht als „sicher“ (G93).
- Ratsposten ohne Staatselement: ja, als eigener Bereich, nach den Staatselementen (G94).
