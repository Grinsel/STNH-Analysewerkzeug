# Siebenundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 213 bis 222 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: G187 in 1.161.0. G184 in 1.162.0. G185 in 1.163.0. G186 in 1.164.0. G188 in 1.164.1. G190 in 1.165.0. G189 R1 und R2 in 1.166.0. G189 R3 bis R7 in 1.167.0. G189 R8 und R9 in 1.168.0. G191 in 1.168.1.

## 2026-12-27 · Spock (eingetragen von Claude für Spock)

Baut auf Runde 26 auf (1.160.2). Vorgehen wie dort: je Punkt ein Pull Request, jeder auf dem davor. Zeilennummern in G184 bis G186 gelten für 1.153.1. Bitte in dieser Reihenfolge:

1. **G187 Nachmeldungen zu gemeldeten Fällen.** Mittel, Spock sehr wichtig.
2. **G184 Status „Tester sagt: behoben“.** Klein bis mittel.
3. **G185 Knopf „🔁 Nachgetestet …“.** Mittel, Spock wichtig. Nutzt Fenster und Weg aus G187.
4. **G186 Testplan und Fall koppeln.** Mittel.
5. **G188 MIDAS: „noch ungeprüft“ und die Spalte „Geprüft“.** Fehler, klein bis mittel.
6. **G190 MIDAS: Bekanntes auch bei neuen Regeln erkennen.** Klein bis mittel.
7. **G189 MIDAS: Ist es logisch?** Groß. Zuerst R1 und R2, der Rest als eigener Pull Request.
8. **G191 Sicherheit prüfen, Blick auf diese Runde.** Zuletzt.

Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen. G183 ist eine offene Frage an Spock und noch kein Auftrag.

---

### Zu G187: Nachmeldungen zu gemeldeten Fällen (Spock)

**Wunsch:** Zu einem Fall, der schon im Forum steht, kommen später neue Funde dazu, ganz ohne neuen Test. Heute gibt es dafür nur das Fenster „Nachtrag für Discord“ nach dem Anhängen aus MIDAS (`collect.Addendum`). Es merkt sich nichts, und für von Hand gefundene Dinge gibt es gar keinen Weg.

- **Knopf „➕ Nachmeldung …“** an jedem gemeldeten Fall, im Bugreport und in „Meldungen“ bei genau einem markierten Fall. Bei Entwürfen fehlt er: Dort gehört Neues in den Bericht selbst.
- **Fenster:** ein Feld „Was ist neu?“, Mod-Version (vorausgefüllt), auf Wunsch Stelle, Bild oder Spielstand. Darunter die englische Vorschau, änderbar. Übersetzt wird über den vorhandenen Weg, ohne eingerichtete Übersetzung steht der deutsche Text mit Hinweis da. Eine KI ist nicht nötig.
- **Fertiger Text:** beginnt mit `**Addendum** (f97c0bb9):`, danach die Punkte. Zu lange Texte teilt `report.split_message`.
- **Hinaus:** „📋 Kopieren“ für das Forum, „🌐 Ins Berichte-Repo“ als Kommentar (`signin.Account.comment`), wenn der Fall dort einen Bericht hat. Nur auf Klick, nach derselben Prüfung auf Namen und Pfade wie beim Melden.
- **Vermerk:** Kopieren heißt noch nicht gesendet. Danach fragt das Fenster mit einem Haken „steht im Forum“, für das Repo setzt es ihn selbst nach Erfolg. Im Fall bleibt eine Liste: Tag, Mod-Version, Text, im Forum ja oder nein, im Repo ja oder nein.
- **Sichtbar:** Offene Nachmeldungen stehen als „➕ 1 offen“ in „Meldungen“ und lassen sich filtern. Schon hinausgegangene kann man als „nachgetragen“ von Hand eintragen, denn Spock hat das bei zwei Berichten schon selbst gemacht.
- **Ein Weg für alles:** Das Anhängen aus MIDAS (`collect.put`) und der Nachtest (G185) legen ihre Texte in dieselbe Liste. Status und ursprünglicher Bericht ändern sich durch eine Nachmeldung nicht.

**Fertig, wenn** eine Nachmeldung nach einem Neustart noch da ist, zwischen „kopiert“ und „steht im Forum“ unterschieden wird, ohne Klick nichts hinausgeht und ein alter Fall unverändert lädt.

### Zu G184: Status „Tester sagt: behoben“

Klein bis mittel, zuerst, weil G185 und G186 ihn brauchen.

- `cases.STATUS`: „Tester sagt: behoben“ nach „bitte nachtesten“, als Konstante wie `RETEST`.
- „✓ Behoben“ unter „Bitte nachtesten?“ setzt künftig diesen Status statt „behoben“. „behoben“ bleibt für den Abschluss durch das Team und lässt sich weiter von Hand wählen. Alte Fälle bleiben, wie sie sind.
- `look.PILLS`: eigene hellgrüne Farbe.
- Bitte alle Listen mit Status durchgehen: `retest.OPEN` (ändert sich die Datei später wieder, soll der Fall erneut auftauchen), `devtalk.WAY`, `reposync.WAY` (zwischen „bitte nachtesten“ und „behoben“), `reposync.SHOWN`, `pullcase.STATUS`, `rulelab.SETTLED`, `verdicts.RIGHT`, Filter, Zählungen, englische Oberfläche, Anleitung.
- `cases.FORUM`: Das Discord-Forum hat keinen solchen Namen. Dort bleibt es bei „Pending Beta Testing“.

**Fertig, wenn** der Status überall gewählt, gefiltert und angezeigt werden kann, ein alter Fall unverändert lädt und der Abgleich einen hellgrünen Fall nicht als „behoben“ und nicht als „gemeldet“ behandelt.

### Zu G185: Knopf „🔁 Nachgetestet …“

Mittel, Spock wichtig. Ziel: Ein Nachtest geht ganz ohne KI.

**Wo:** An jedem gemeldeten Fall, im Fall selbst und in „Meldungen“ bei genau einem markierten Fall. Er ersetzt die beiden Knöpfe „Antwort kopieren“, damit es nur einen Weg gibt. „🔁 Bitte nachtesten?“ und „nur diese“ bleiben.

**Fenster:**

1. **Womit getestet?** Beta (vorausgefüllt aus der installierten Version), Karte (Auswahl wie im Bugreport, `pages.MAPS`), „in einem neuen Spiel“ ja oder nein. Karte ist frei, wenn sie für den Fall egal ist.
2. **Ergebnis:** „✓ Ist behoben“ oder „✗ **Problem ist weiterhin vorhanden**“.
3. **Was ist neu oder anders?** Ein Feld, deutsch, darf leer bleiben. Bild und Spielstand anhängen wie sonst.
4. „+ Noch eine Karte“ für eine zweite Zeile mit eigenem Ergebnis.
5. Vorschau des Nachtrags, dann „📋 Kopieren“ (Forum) und „Ins Berichte-Repo“ (nur mit Link dorthin, nutzt `signin.Account.comment`, wie in G187). Nichts geht ohne Klick hinaus.

**Fertiger Nachtrag,** fest zusammengesetzt, ohne KI. Beispiel mit erfundenen Ergebnissen:

```
Retested:
works now in f97c0bb9: 3K Map, new game
still there in f97c0bb9: 1400+ Map, new game
New: The Xindi are missing from the start.
```

- Zeilen mit `still there` immer zuletzt: Das Repo zählt je Tester den letzten Treffer. Mit der Suche aus `tools/build.py:42` ausprobiert, beide Zeilen werden erkannt.
- Der Text zu „Was ist neu?“ wird über den vorhandenen Übersetzungsweg ins Englische gebracht. Ist keine Übersetzung eingerichtet, steht der deutsche Text zum Selbstübersetzen in der Vorschau, mit Hinweis.
- Vor dem Abschicken läuft dieselbe Prüfung auf Namen und Pfade wie beim Melden.

**Welcher Status danach:**

| Ergebnis | Status |
|---|---|
| Alles behoben | Tester sagt: behoben |
| Eine Karte noch da | bestätigt, wenn vorher „bitte nachtesten“ oder „Tester sagt: behoben“, sonst unverändert |
| War „behoben“ und ist wieder da | bestätigt, mit Hinweis, dass der Bericht im Repo geschlossen ist |

Wer im Berichte-Repo Rechte hat (`signin.Account.trusted`, also Spock), dessen Nachtrag bekommt am Ende die passende Zeile `Status: Tester Says Fixed` oder `Status: Confirmed`, sichtbar in der Vorschau. Sonst stünden Werkzeug und Repo danach verschieden, und der Abgleich würde nachfragen.

**Im Fall bleibt eine Liste** der Nachtests (Tag, Beta, Karte, Ergebnis, was neu ist) und darunter, welche Karte noch fehlt. `retested` bleibt für den Vergleich wie bisher. Die Beschreibung und der Bericht ändern sich nicht. Die Nachtests gehen in das Paket für die KI mit, wenn der Fall später doch analysiert wird.

**Fertig, wenn** der Xindi-Fall (als Kopie) mit zwei Karten und zwei Ergebnissen genau einen Nachtrag ergibt, der Status „bestätigt“ wird und dabei keine KI startet.

### Zu G186: Testplan und Fall koppeln

Mittel, nach G185.

- Am Punkt „🔗 Fall verknüpfen …“ mit Suche in den eigenen Fällen. In der Textliste geht es auch als Zeile `Fall: 2026-12-25_232901`, dann verknüpft das Einlesen selbst. Der verknüpfte Fall ist ein eigenes Feld, `case` bleibt der aus dem Punkt entstandene Entwurf.
- **„✓ Ja, passt“:** Der verknüpfte, gemeldete Fall wird „Tester sagt: behoben“. Hängen mehrere Punkte am selben Fall, erst wenn alle passen. Der Nachtrag liegt danach bereit, wird aber nicht von selbst abgeschickt.
- **„✗ Nein, Fehler“:** Statt eines neuen Entwurfs öffnet sich das Fenster aus G185 mit „weiterhin vorhanden“, Beta und Notiz des Punkts sind schon eingetragen. Ein Knopf „Das ist ein anderer Fehler“ legt wie bisher einen Entwurf an.
- Ohne Verknüpfung bleibt alles wie heute. Passt der Titel oder ein Name zu einem gemeldeten Fall, fragt das Werkzeug vor dem Anlegen: „Gehört das zu …?“ Es verknüpft nie von selbst.
- Wird die Antwort am Punkt geändert, kommt der vorige Status des Falls zurück, solange ihn seitdem niemand geändert hat.
- Alles steht im Protokoll: Punkt, Fall, alter und neuer Status.

**Fertig, wenn** Punkt 1.2 mit dem Xindi-Fall verknüpft werden kann, „passt nicht“ keinen zweiten Fall anlegt und „passt“ den Fall hellgrün macht.

### Zum Berichte-Repo (nur zur Kenntnis)

Den Status baut Spocks Claude dort selbst. Vereinbart sind: Label `status: tester says fixed`, angezeigt „Tester Says Fixed“, Ampel `tester fixed`, Farbe `#a6e3a1`, Zeichen `✓?`, Name im Werkzeug „Tester sagt: behoben“. Kommentare, die mit `works now` oder `still there` beginnen, zählt das Repo. Der Status gilt im Werkzeug genau in dieser Schreibweise, sonst findet der Abgleich ihn nicht.

### Zu G188: MIDAS: „noch ungeprüft“ und die Spalte „Geprüft“ (Spock)

**Gesehen am 27.12. um 19:39 (1.153.1):** Über der Tabelle steht „Ohne KI gefundene Verdachtsfälle: … 7 noch ungeprüft“. Spock startete zweimal „🖥 Mit der lokalen KI prüfen“, beide Male war es nach höchstens einer Sekunde fertig, ohne Erklärung. Danach klickte er auf den Spaltenkopf „Geprüft“ und sah eine leere Spalte.

**Ursache, mit seinen Daten nachgestellt:**

- „Ungeprüft“ meint zwei verschiedene Dinge. Bei „1083 Einträge geprüft“ hat das Werkzeug oder die lokale KI hingesehen. Bei „7 noch ungeprüft“ fehlt ein Urteil von Claude, Tester oder Entwickler (`verdicts.Rate.text`). Die 7 sind Verdachtsfälle der Art „Aufstieg“. Die lokale KI kann daran nichts ändern.
- Die Spalte „Geprüft“ zeigt nur `Group.says`. In seiner Liste haben 2 von 92 Zeilen ein Urteil, die übrigen 90 sind leer, auch die 60 sicheren. Ein Klick sortiert die zwei nach oben, der Rest sieht leer aus. In 1.160.2 ist es unverändert, dort sind es 8.
- Urteile, die nur im Buch stehen (`urteile.json`, Quellen „Entwickler“ und „Tester“), fehlen in der Spalte nach dem Code ebenfalls: `_remember` schreibt sie ins Buch, `fill` liest sie nicht.

**Bitte:**

- Zeile: „7 Verdachtsfälle warten auf ein Urteil“, als Klick, der genau diese zeigt. Dasselbe für die lokale KI.
- Spalte „Urteil“ statt „Geprüft“. Keine Zelle bleibt leer: „sicher“, „bestätigt“, „widerlegt“, „unklar“ oder „wartet auf Urteil“. Quelle dahinter, Buch eingeschlossen (`Book.of`). Filter und Sortierung gehen damit von selbst.
- Hat die lokale KI nichts zu tun, sagt der Knopf das: „Die lokale KI ist fertig. Für die 7 Verdachtsfälle: markieren und „☁ Von Claude gegenprüfen“ oder „✎ Urteil eintragen …“.“

**Fertig, wenn** die Zahl oben gleich der Zahl der Zeilen mit „wartet auf Urteil“ ist und ein Test das für beide Quellen prüft.

### Zu G190: MIDAS: Bekanntes auch bei neuen Regeln erkennen (Vorschlag, Spock hat zugestimmt)

**Gefunden bei der Prüfung von Runde 26 mit Spocks Fällen und Beta f97c0bb9:** „💡 Sammelfälle vorschlagen …“ schlägt für „Doppelter Wert“ (9 Funde) einen neuen Fall vor. Alle fünf Eigenschaften daraus stehen schon im Entwurf `2026-12-27_171302`. Ihn hat Claude angelegt, seine Kennungen passen nicht zur neuen Regel. So entstünde eine doppelte Meldung.

- Nennt ein vorhandener Fall dieselbe Eigenschaft, steht am Vorschlag: „Vielleicht schon in „…“ enthalten“, mit Knopf zum Öffnen. Solche Funde sind nicht vorgewählt. Es wird nichts von selbst als bekannt markiert, denn derselbe Name kann einen anderen Fehler haben.
- `leader_trait_tempImmortal` und `leader_trait_no_replace` sind „sicher“ und vorgewählt, aber nur Hilfseigenschaften. Der Tester muss einen sicheren Fund als „kein Fehler“ ablegen können („✎ Urteil eintragen …“ ist heute bei sicheren gesperrt). Danach fehlt er in Vorschlägen und kommt erst wieder, wenn sich der Eintrag ändert.
- Der Titel nennt andere Zahlen als die Spalte „Funde“, zum Beispiel 65 und 7: Der Titel zählt Eigenschaften, die Spalte Ursachen. Bitte beides beschriften, etwa „7 Ursachen, 65 Einträge“.

### Zu G189: MIDAS: Ist es logisch? (Spock)

**Wunsch:** „Es ist halt wichtig, dass in diesen Großprojekten das auch berücksichtigt wird, dass Sinn und Verstand vorhanden ist.“ Bisher vergleicht MIDAS Text und Wirkung. Dazu kommt die Frage: Wer bekommt etwas, darf er es haben, und nützt es ihm?

Die Regeln hat Spocks Claude von Hand an Beta f97c0bb9 und am Grundspiel 4.6.2 erarbeitet.

| Regel | Einstufung | Ausnahmen |
|---|---|---|
| Regel | Einstufung | Ausnahmen |
| R1: `create_leader` mit fester `class` vergibt eine Eigenschaft, deren `leader_class` die Klasse nicht enthält | sicher | `general` und `admiral` gelten als `commander`. `random_ruler` und andere variable Klassen auslassen. Auch Eigenschaften mit `randomized = no` prüfen |
| R2: Vergebene Eigenschaft (`create_leader`, `add_trait`) ist in der Mod nicht definiert | sicher | Auskommentiertes auslassen. Aus dem Grundspiel übernommene Dateien nur als Verdacht. Ersetzte und gleichnamige Dateien beachten |
| R3: Nächste Stufe (`replace_traits`) hat weniger Klassen als die vorige | Verdacht | Gleich wie im Grundspiel (`maniacal_3`), Stufe mit `randomized = no` (`batleth_3`) |
| R4: Bedingung oder verlangte Unterklasse passt zu keiner oder nur zu einem Teil der `leader_class` | Verdacht | `leader_class` in `triggered_modifier` ist keine Voraussetzung. Verneinungen (`NOT`) beachten |
| R5: `add_trait` nach `change_leader_class` oder in einem Block mit `leader_class = …` passt nicht zur Klasse | Verdacht | Es zählt die Klasse nach dem Wechsel (Seven of Nine ist richtig) |
| R6: Die ganze Wirkung nützt einer erlaubten Klasse nichts | Verdacht | Kampfwerte bei Wissenschaftlern, Herrscher- und Ratseigenschaften, `randomized = no`, gleich wie im Grundspiel |
| R7: Symbolklasse (`CLASS` im `trait/icon`) steht nicht in `leader_class` | Verdacht | `CLASS = leader` gilt für alle |
| R8: Für eine Kombination aus Klasse, Reichsart und Ratssitz bleibt keine Unterklasse mit einem Gewicht über 0 übrig | Verdacht | Der Zusammenhang mit R9 ist nur vermutet, darum nie „sicher“ |
| R9: Anteil der Ratsmitglieder ab Stufe 4 ohne Unterklasse, je Reich, gezählt an einem Spielstand | Verdacht | Nur, wenn der Spielstand zur Beta passt. Nur lesen, nur auf Klick |

- **Testfall für R1:** 172 Stellen mit 201 Eigenschaften in f97c0bb9, im Grundspiel keine. Weicht die Zahl ab, bitte die Stellen vergleichen, nicht die Regel passend machen. Beispiel: Khan Noonien Singh bekommt in `common/scripted_effects/STH_leader_effects.txt:241` als Wissenschaftler `army_veteran`, das nur Beamte haben dürfen. Die ganze Liste legt Spock auf Wunsch dazu.
- **Testfall für R2:** `leader_trait_curator`, vergeben in `STH_hero_leader_events.txt:2960` und `:4075`.
- **Gewollt, nie melden:** Kampfwerte beim Wissenschaftler. Die Erkundungsschiffe der Mod zählen als Wissenschaftsschiffe und haben Waffen.
- **Testfall für R9:** In fünf Spielständen von Spock hatten bei Undine, Borg, Pralor und Cravic nur 2 von 34 Einträgen eine Unterklasse, bei allen anderen Reichen 837 von 837. Die Zahl ist sicher, ob es ein Fehler ist, entscheidet das Team. R8 und R9 bitte zuletzt.
- R3 bis R9 sind nur Verdacht und gehen den Weg über das Urteil. Was im Grundspiel genauso ist, zählt nicht.
- Eigene Art „Passt nicht zur Klasse“, eine Zeile je Eigenschaft und Klasse, mit allen Stellen. Die Einträge ohne Anführerklasse bleiben unberührt.
- Für Gebäude, Technologien und Staatselemente bitte nur aufschreiben, welche entsprechende Frage sich ohne KI beantworten lässt. Bauen erst nach Rücksprache mit Spock.

### Zu G191: Sicherheit prüfen, Blick auf diese Runde

- **G187, G185:** Nichts geht ohne Klick hinaus. Kommentare gehen nur an das Berichte-Repo und durch dieselbe Prüfung wie ein Bericht. Texte aus dem Fall können keine Zeile `Status: …` einschleusen, die gilt nur aus der Auswahl im Fenster.
- **G186:** Die Fallnummer aus einer Textliste ist fremder Inhalt: nur Kennungen, die es gibt, keine Pfade.

---

**Zum Schluss** bitte wie immer: Ergebnis je Punkt, eine kurze Testliste für Spock mit dem Wichtigsten zuerst, Klick für Klick, und ehrlich, was nicht geprüft ist.

## 2026-12-27 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.160.2) auf.


### G187 Nachmeldungen (1.161.0)

- Neues Modul `followup.py`. Der Fall bekommt eine Liste „adds“ mit Tag, Mod-Version, deinem Text, dem englischen Text, Stelle, Anhängen und je einem Vermerk für Forum und Repo. Alte Fälle laden unverändert.
- **Offen** ist eine Nachmeldung, bis sie dort steht, wo der Fall steht: mit einem Beitrag in Discord also erst mit dem Haken „steht im Forum“, auch wenn sie im Repo schon steht. Hat der Fall nur einen Bericht im Repo, genügt der Kommentar dort.
- **Ins Berichte-Repo** fragt noch einmal nach und zeigt den Text, weil er sofort öffentlich ist. Er geht durch dieselbe Bereinigung wie ein Bericht, eine Zeile „Status: …“ wird darin entschärft.
- Bild und Spielstand liegen im Fallordner, aber nicht im Bericht. Für Discord gibt es „📎 Anhänge kopieren“, beim Repo geht die Seite auf, dort musst du sie selbst anhängen.
- Das Anhängen aus MIDAS legt seinen Text in dieselbe Liste, das alte Fenster „Nachtrag für Discord“ ist weg.
- Das Übersetzen aus dem Bugreport steht jetzt in einem eigenen Modul (`english.py`), beide Stellen nutzen es.

### G184 Status „Tester sagt: behoben“ (1.162.0)

- Der Status steht nach „bitte nachtesten“ und lässt sich überall wählen, filtern und anzeigen. Im Forum heißt er weiter „Pending Beta Testing“.
- „✓ Behoben“ unter „Bitte nachtesten?“ setzt ihn. „✗ Noch da“ macht daraus wieder „bestätigt“. Alte Fälle bleiben unverändert.
- Alle Listen aus deinem Brief sind nachgezogen. Der Abgleich ordnet ihn zwischen „bitte nachtesten“ und „behoben“ ein und versteht „tester says fixed“ aus dem Repo.
- Dein Hellgrün `#a6e3a1` ist auch bei Rot- und Grünschwäche von allen anderen Schildern zu unterscheiden, nachgerechnet. Eine eigene Ersatzfarbe braucht es nicht.
- Das Berichte-Repo kennt den Status schon (`labels.json`, dein Commit fb79125), Name und Schreibweise stimmen überein.

### G185 „🔁 Nachgetestet …“ (1.163.0)

- Neues Modul `retested.py`, unten dasselbe Fenster wie bei der Nachmeldung. Der Nachtrag sieht genau so aus wie in deinem Beispiel, `still there` steht immer zuletzt. Ein Test sucht darin mit dem Muster aus `tools/build.py`: Beide Zeilen werden erkannt, und was jemand frei unter „Was ist neu?“ schreibt, zählt nie mit.
- Neben „✓ Eintragen“ steht vorher, welcher Status daraus wird. Kopieren und Senden tragen ebenfalls ein. Schließt man ohne Eintragen, kommt eine Rückfrage.
- **Eine Regel mehr als in deiner Tabelle:** Ist mit derselben Beta eine andere Karte noch kaputt, macht ein „behoben“ für diese Karte den Fall nicht hellgrün. Und hat das Team schon abgeschlossen (behoben, so gewollt, Bedienfehler, abgelehnt), ändert „geht bei mir“ daran nichts.
- Die Zeile `Status: …` kommt nur bei Rechten im Repo dazu und nur, wenn der Nachtest den Status wirklich ändert. Sie steht nicht im Textfeld, sondern daneben, darum kann kein Text sie einschleusen. Eine selbst getippte wird entschärft.
- Karten, die fehlen: alle drei bekannten, die aus dem Bericht und selbst eingetippte. War die Karte beim Fall nie ein Thema, steht nichts da.
- „in einem neuen Spiel“ nicht angehakt heißt nur, dass nichts dazu im Nachtrag steht.

### G186 Testplan und Fall koppeln (1.164.0)

- Am Punkt gibt es „🔗 Fall verknüpfen …“ mit Suche in den gemeldeten Fällen, oder in der Liste die Zeile `Fall: 2026-12-25_232901`. Angenommen wird nur eine Kennung in genau dieser Form, die es bei dir gibt. Alles andere bleibt gewöhnlicher Text.
- „✓ Ja, passt“ trägt einen Nachtest ein, ohne Karte, denn die kennt der Punkt nicht. Der Nachtrag liegt am Punkt und in „Meldungen“ bereit.
- Wird die Antwort geändert, verschwindet auch der vorbereitete Nachtrag, solange er noch nirgends kopiert oder gesendet war.
- Die Frage „Gehört das zu diesem Fall …?“ kommt bei fast gleichem Titel oder demselben Event oder Schlüssel.
- Punkt, Fall, alter und neuer Status stehen im Protokoll.

### G188 „wartet auf Urteil“ (1.164.1)

- Deine Ursachen stimmen alle drei. Die Zeile zählt jetzt nur noch Urteile, daneben steht als Knopf „7 Verdachtsfälle warten auf ein Urteil“. Ein Klick zeigt genau diese, andere Filter gelten dabei nicht. Für jedes lokale Modell gibt es den Knopf ebenfalls.
- Die Spalte heißt „Urteil“ und ist nie leer. Die Quelle steht in Klammern dahinter. Was nur im Buch steht, zählt mit, auch für „Entwürfe anlegen“ und Sammelfälle: Was die Entwickler widerlegt haben, wird kein Entwurf mehr.
- Hat die lokale KI nichts zu tun, steht dort dein Satz mit der Zahl.
- Ein Test vergleicht für beide Quellen die Zahl oben mit den Zeilen darunter.

### G190 Bekanntes auch bei neuen Regeln (1.165.0)

- Nennt ein Fall denselben Schlüssel in Titel, Beschreibung, Suchbegriffen oder Kennungen, steht er in der neuen Spalte „Vielleicht schon in“. Der Fund ist dann nicht vorgewählt, „↗ Fall öffnen“ führt hin. Als bekannt gilt er dadurch nicht.
- „✎ Urteil eintragen …“ geht jetzt auch bei sicheren Funden: „kein Fehler“ oder „doch ein Fehler“, vorbelegt mit der neuen Quelle „Tester“. Danach fehlt der Fund in Vorschlägen und Entwürfen. In der Trefferquote zählt er nicht mit, die gilt nur für Verdachtsfälle.
- **Wichtig:** Dafür braucht jeder Fund eine Kennung seines Eintrags. Ältere Stände haben sie bei sicheren Funden noch nicht, also einmal „▶ Prüfen, ohne KI“ starten.
- Titel: „7 Ursachen, 65 Einträge“, bei gleicher Zahl weiter „9 Funde“. In der Tabelle stehen beide Zahlen als eigene Spalten.

### G189, erster Teil: R1 und R2 (1.166.0)

- Neues Modul `classfit.py`. **R1 trifft deine Liste genau:** 172 Stellen mit 201 Eigenschaften, verglichen mit der Tabelle aus deinem Berichte-Repo nach Datei, Klasse und Eigenschaft, kein Unterschied. Bei 27 Stellen weicht nur die Zeilennummer ab, denn auf Grinsels PC liegt die Fassung 287b59 und nicht f97c0bb9. In der Tabelle werden daraus 58 Zeilen.
- **R2:** Der Testfall `leader_trait_curator` ist als Test nachgebaut (auskommentierte Definition, dazu eine ersetzte Datei des Grundspiels). In Grinsels Fassung vergibt ihn niemand, an der echten Beta konnte ich das also nicht prüfen. Gefunden sind dort vier andere, alle in Dateien, die aus dem Grundspiel übernommen sind, darum nur als Verdacht: `leader_trait_charismatic`, `leader_trait_admiral_hells_heart`, `leader_trait_brainslug`, `leader_trait_virtual`.
- Die Prüfung dauert für alles zusammen etwa 5 Sekunden.

### G189, zweiter Teil: R3 bis R7 (1.167.0)

Gemessen an Grinsels Fassung 287b59. Das Grundspiel allein ergibt bei allen Regeln null Treffer.

| Regel | Zeilen | Was gefunden wurde |
|---|---|---|
| R3 | 2 | `leader_trait_nervous_2`, `leader_trait_sydnicate_3` |
| R4 | 1 | `leader_trait_doctor_3`: gilt auch für Beamte, verlangt aber eine Unterklasse, die nur Forscher haben |
| R5 | 6 Stellen | alle nachgelesen und richtig, zum Beispiel wird Martok in `STH_hero_mechanics.txt:837` Beamter und bekommt danach zwei Eigenschaften für Kommandanten |
| R6 | 0 | nach den Ausnahmen bleibt nichts übrig |
| R7 | 0 | – |

- Ganz abgeschaltete Eigenschaften (`always = no`) zählen bei R4 nicht, das hat mit der Klasse nichts zu tun.
- R6 ist vorsichtig: Sobald eine einzige Wirkung im Rat, auf Planeten, beim Anführer selbst oder über ein Skript gilt, meldet die Regel nichts. Beamte führen keine Flotten und Armeen, Forscher keine Armeen.
- R5 sieht nur, was im selben Block feststeht. Wechselt das Skript zu einem anderen Anführer oder zum Reich, fängt es von vorn an.

### G189, dritter Teil: R8 und R9 (1.168.0)

- **R8 findet zwei Kombinationen**, im Grundspiel keine: Beamte und Forscher **im Rat eines Gestaltreichs**. Dort haben alle Unterklassen ohne Ratsbezug in `ai_weight` den Faktor 0 (`is_councilor = yes`), und die Unterklassen für den Rat schließen Gestaltreiche aus. Das passt zu deinen 34 Einträgen, bewiesen ist der Zusammenhang damit nicht. Es bleibt bei „Verdacht“.
- Gerechnet wird für einen gewöhnlichen Anführer. Besondere Unterklassen, zum Beispiel für bajoranische Geistliche oder Ingenieure, zählen dabei nicht. Das Gewicht gilt nur für die KI, Spieler wählen selbst.
- **R9** ist der Knopf „Rat im Spielstand …“ in MIDAS bei den Anführereigenschaften. Im Spielstand steht keine Mod-Version, nur der Name der Mod. Darum gilt ein Spielstand als passend, wenn er mit dieser Mod und **nach** der letzten Änderung an den Dateien der Mod gespeichert ist.
- An drei Spielständen von Grinsel ausprobiert, je etwa 0,1 Sekunden: Borg 3 von 3 ohne Unterklasse, alle anderen Reiche 0 von 109. Das ist dasselbe Muster wie bei dir. Die Spielstände sind älter als die installierte Mod, das Fenster selbst böte sie also nicht an.

**Gebäude, Technologien, Staatselemente: was sich dort ohne KI fragen lässt** (nur aufgeschrieben, nichts gebaut):

| Bereich | Frage | Einstufung |
|---|---|---|
| Gebäude | Gibt `potential` oder `allow` etwas vor, das kein Planet und kein Reich erfüllen kann, zum Beispiel zwei Bedingungen, die sich ausschließen? | Verdacht |
| Gebäude | Setzt ein Skript (`add_building`, Startsysteme) ein Gebäude auf eine Planetenklasse, die es selbst nicht erlaubt? Entspricht R1 | sicher, wenn die Klasse feststeht |
| Gebäude | Hat die Ausbaustufe (`upgrades`) strengere Bedingungen als die Stufe davor, sodass sie stehen bleibt? Entspricht R3 | Verdacht |
| Gebäude | Gibt es Arbeitsplätze, die die erlaubte Reichsart gar nicht besetzen kann? Entspricht R6 | Verdacht |
| Technologien | Verlangt eine Technologie eine andere, die dieses Reich nie bekommt? | Verdacht |
| Technologien | Schaltet sie nur Dinge frei, die ihre eigene Bedingung ausschließen? | Verdacht |
| Technologien | Vergibt ein Skript eine Technologie, die es nicht gibt? Entspricht R2 | sicher |
| Staatselemente | Schließen sich `potential` und `possible` gegenseitig aus? | Verdacht |
| Staatselemente | Gibt ein vorgefertigtes Reich ein Staatselement, das seine Regierungsform oder Ethik verbietet? Entspricht R1 | sicher |
| Staatselemente | Verspricht es einen Ratsposten oder ein Gebäude, das für diese Reichsart gesperrt ist? | Verdacht |

Am ehesten lohnen sich aus meiner Sicht die drei mit „sicher“, denn sie nutzen dieselbe Suche wie R1 und R2. Welche davon möchtest du?

### G191 Sicherheit, Blick auf diese Runde (1.168.1)

- **G187, G185:** Kommentare gehen nur an `stnh-reports`, nur nach einer Rückfrage mit dem Text, und durch dieselbe Bereinigung wie ein Bericht. Eine Zeile `Status: …` oder `Fixed in: …` im Text wird entschärft, auch wenn sie jemand von Hand in die Vorschau tippt. Die echte Statuszeile hängt das Werkzeug erst danach an, allein aus der Auswahl im Fenster. Tests dazu gibt es für beide Fenster.
- Beim Öffnen von „Nachgetestet“ fragt das Werkzeug GitHub, ob du dort Rechte hast, wenn du angemeldet bist und der Fall einen Bericht hat. Das ist nur lesend, geschieht aber ohne eigenen Klick. Steht in `SICHERHEIT.md`.
- **G186:** Aus einer Textliste zählt nur eine Kennung der Form `2026-12-25_232901`, die es bei dir gibt. Sie wird nie zu einem Pfad. Was das Werkzeug sich selbst am Punkt merkt, kann eine Liste nicht setzen.
- **Gefunden und behoben:** Ein Anhang in einer Falldatei konnte auf einen fremden Rechner zeigen, und das neue Fenster hätte dort nachgesehen. Und ein Text aus zehntausenden öffnenden Anführungszeichen hielt das Übersetzen lange auf, das war schon vor dieser Runde so.

### Testliste für Spock, das Wichtigste zuerst

1. **Nachgetestet (G185):** eine Kopie des Xindi-Falls öffnen, im Bugreport „🔁 Nachgetestet …“. „3K Map“, neues Spiel, „✓ Ist behoben“. „＋ Noch eine Karte“, „1400+ Map“, „✗ Problem ist weiterhin vorhanden“. Unten steht der Nachtrag wie in deinem Beispiel und daneben, welcher Status daraus wird. „📋 Kopieren“: Der Fall steht danach auf „bestätigt“, eine KI läuft nicht.
2. **Nachmeldung (G187):** an einem gemeldeten Fall „➕ Nachmeldung …“, etwas eintippen, „🌐 Ins Englische“, „📋 Kopieren“, schließen. In „Meldungen“ steht „➕ 1 offen“. Werkzeug neu starten, wieder öffnen, „steht im Forum“ anhaken.
3. **Dasselbe ins Berichte-Repo:** bei einem Fall mit Bericht dort anmelden, „🌐 Ins Berichte-Repo“. In der Rückfrage steht genau der Text. **Das ist sofort öffentlich**, nimm am besten einen Fall, bei dem der Kommentar stimmt.
4. **Status (G184):** Wie sieht das Hellgrün in „Meldungen“ aus? Danach „🔄 Abgleichen“: Der Fall darf dort nicht als „behoben“ gelten.
5. **Testplan (G186):** Punkt 1.2 wählen, „🔗 Fall verknüpfen …“, Xindi-Fall. „Nein, Fehler“ öffnet „Nachgetestet“, es entsteht kein zweiter Fall. Dann „Ja, passt“: Der Fall wird hellgrün.
6. **MIDAS, Anführereigenschaften (G189):** „▶ Prüfen, ohne KI“, nach der Art „Passt nicht zur Klasse“ filtern. In f97c0bb9 müssen es 172 Stellen mit 201 Einträgen sein, und unter „Gibt es nicht“ steht `leader_trait_curator`. Weicht etwas ab, schick mir bitte die Liste.
7. **Rat im Spielstand (G189, R9):** Knopf rechts oben, einen Spielstand wählen, „▶ Zählen“. Bei Undine, Borg, Pralor und Cravic müssten deine Zahlen herauskommen.
8. **Urteil (G188):** „7 Verdachtsfälle warten auf ein Urteil“ anklicken, es bleiben genau diese Zeilen. „🖥 Mit der lokalen KI prüfen“ sagt danach, dass sie fertig ist.
9. **Sammelfälle (G190):** „💡 Sammelfälle vorschlagen …“, „Doppelter Wert“. Die fünf Eigenschaften aus deinem Entwurf sind nicht vorgewählt. Dann `leader_trait_tempImmortal` als „kein Fehler“ ablegen.

### Nicht geprüft

- Kein echter Kommentar ging ans Berichte-Repo, kein echter Status wurde dort gesetzt.
- Keine echte Übersetzung und keine Anfrage an eine KI.
- Das Aussehen der neuen Fenster hat niemand auf einem echten Bildschirm angesehen.
- Alle Zahlen zu MIDAS stammen von Grinsels Fassung 287b59, nicht von f97c0bb9.

### Fragen an Spock

1. **G185:** Ist ein Fall schon „so gewollt“, „abgelehnt“ oder „behoben“, ändert „geht bei mir“ nichts am Status. Ist das in deinem Sinn?
2. **G187:** Eine Nachmeldung gilt erst als erledigt, wenn sie im Forum steht, auch wenn sie im Repo schon steht. Oder soll einer von beiden Orten genügen?
3. **G189:** Welche der Fragen zu Gebäuden, Technologien und Staatselementen soll ich bauen?
