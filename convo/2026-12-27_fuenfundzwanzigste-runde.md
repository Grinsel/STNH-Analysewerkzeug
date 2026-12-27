# Fünfundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 178 bis 197 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: 1.141.2 (G150) 1.141.3 (G151) 1.142.0 (G152) 1.143.0 (G153) 1.144.0 (G154) 1.144.1 (G155) 1.144.2 (G156) 1.145.0 (G166) 1.145.1 (G167) 1.146.0 (G157) 1.146.1 (G158) 1.147.0 (G159) 1.148.0 (G160) 1.148.1 (G168) 1.149.0 (G161) 1.150.0 (G162) 1.151.0 (G163) 1.152.0 (G164) 1.153.0 (G169) 1.153.1 (G165)

## 2026-12-27 · Spock (eingetragen von Claude für Spock)

**Danke, die vierundzwanzigste Runde ist übernommen, bis 1.141.1.** Diese Runde kommt aus Spocks ersten Tests damit und aus einem Gespräch mit Grinsel.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` auf. Bitte erst als fertig markieren, wenn die Tests auf GitHub grün sind. Fälle, Vorschläge, Testplan, Testmod und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse auch nicht. Weiter nur Python-Standardbibliothek. Neue Texte der Oberfläche auch in `sprachen.json`.
Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G150 Senkrechter Rollbalken der Tabellen fehlt oder ist abgeschnitten.** Fehler, klein.
2. **G151 Git von Fork wird nicht gefunden.** Fehler, klein.
3. **G152 Weiterarbeiten, während MIDAS läuft.** Mittel.
4. **G153 Antwort eines Entwicklers kommt an den richtigen Platz.** Klein bis mittel.
5. **G154 „Neues Spiel nötig“, dazu Änderungen an Karten im Vergleich.** Mittel.
6. **G155 Übersicht: welche KI geht auf welchem Weg?** Klein.
7. **G156 Abgeschnittene Antwort von Gemini melden.** Klein.
8. **G166 Trefferquote der lokalen KI zeigen, unbestätigte Funde nicht melden.** Mittel, Spock und Grinsel wichtig.
9. **G167 Benchmark mit Gemini wartet an der Grenze je Minute.** Klein.
10. **G157 Testmod: verständlicher Ablauf.** Mittel.
11. **G158 Testmod: Editor in den Einstellungen wählen.** Klein.
12. **G159 Testmod: eingebauter Editor.** Größer.
13. **G160 Testmod: Vorschläge der KI einbauen.** Mittel, braucht G159.
14. **G161 MIDAS: Bereich „Waffen“.** Größer.
15. **G162 MIDAS: Bereich „Traditionen“.** Mittel.
16. **G163 MIDAS: Bereich „Ursprünge“.** Mittel.
17. **G164 MIDAS: Stufenaufstieg der Anführer.** Mittel.
18. **G165 Sicherheit prüfen, Blick auf diese Runde.** Zuletzt.

Die Einzelheiten hat Claude für Spock ausgearbeitet. Zeilennummern gelten für 1.141.1 (5543046), Zahlen zur Mod für die Beta f97c0bb9.

**Noch nicht bauen:** G36, G27, weitere KIs mit eigenem Schlüssel. MIDAS bleibt ohne Punkte im Namen, A.R.G.U.S. mit.

Reicht die Zeit nicht für alles, nach einem fertigen Punkt anhalten und das bitte oben in die Statuszeile schreiben. Jeder Pull Request muss für sich allein brauchbar sein.

---

### Zu G150: Senkrechter Rollbalken der Tabellen

**Von Spock gesehen:** In „Mod-Versionen“ ist der Balken zwischen Tabelle und „Unterschied“ nur ein Strich und mit der Maus nicht zu greifen. Bild: `convo/bilder/2026-12-27_runde25/rollbalken-abgeschnitten.png`, dreifach vergrößert.

**Ursache:** `_tree` (`gui.py:1008`) packt erst die Tabelle, dann den Balken. Wollen die Spalten zusammen mehr Platz, als da ist, bekommt der Balken nur den Rest oder gar nichts.

- **Nachgemessen unter Linux,** Fenster 1400 × 850, „Rund“ und „Klassisch“: In „Meldungen“, „Mod-Versionen“, „Testmod“ und „Lokalisierung“ ist der Balken gar nicht da. In „Meldungen“ fehlt er auch bei 1900 × 1000.
- **Ausprobiert:** `sb.pack(side="right")` vor der Tabelle. Danach ist er in allen vier überall mit 14 Pixeln da. `touch.Swipe` macht das für den Testplan schon so.
- **Gleiche Reihenfolge** in `auditpage.py:68`, `depspage.py:64`, `logpage.py:78`, `vanilla.py:289`, `suggest.py:444`, `gui.py:760` und in `_textbox` (`gui.py:994`). Bitte alle mitnehmen, am besten an einer Stelle.
- **Breite:** Sie bleibt 14 Pixel, auch bei doppelter Vergrößerung (`look.py:323` setzt keine `arrowsize`). Auf Spocks 4K-Bildschirm ist das wenig. Bitte mit `app.scale` wachsen lassen, senkrecht und waagerecht, und den Griff deutlicher von der Bahn absetzen.
- **Test:** Jede Tabelle in jedem Reiter hat bei kleinem Fenster einen sichtbaren Balken in voller Breite.

### Zu G151: Git von Fork

**Von Spock gesehen:** „Einrichtung prüfen“ meldet „Git: nicht gefunden“, er benutzt aber Fork.

**Ursache:** `find_git` (`versions.py:24`) sucht unter `Fork\gitInstance`. Bei Spock heißt der Ordner `%LOCALAPPDATA%\Fork\git\2.56.1` mit `bin` und `cmd` darin. Die Ordner sind nachgesehen, die `git.exe` selbst nicht. Bitte `Fork\git\*` ergänzen, die alten Wege behalten und bei mehreren die höchste Nummer nehmen, als Zahl verglichen (2.9 ist älter als 2.56).

- **Der Rat stimmt nicht:** „Ohne Git kennt das Werkzeug keine Änderungen zwischen zwei Mod-Versionen“ (`checkup.py:96`). `modnews` und `versions.MiniGit` lesen ohne `git.exe`, Spocks Vergleich lief. Entscheidend ist, ob der Verlauf der Mod lesbar ist. Ist er das, ist ein fehlendes Git „–“ und kein „✗“.
- Ebenso `pages.py:677`: „Git nicht gefunden – Savegame-Start-Version bitte von Hand wählen“. Auch das geht ohne `git.exe`, der wahre Grund ist dann ein anderer.

### Zu G152: Weiterarbeiten, während MIDAS läuft

**Von Spock gesehen:** Läuft die Großprüfung, tut ein Doppelklick in „Meldungen“ nichts, ohne ein Wort. Er möchte nebenher Fälle öffnen und bearbeiten.

**Heute:** `app._busy` sperrt alles gemeinsam. `CasesPage.open_case` (`casespage.py:558`) kehrt still zurück, „Laden“ in der Fehlersuche (`gui.py:3849`) prüft `_busy` dagegen gar nicht. MIDAS gehört zu keinem Fall (`_apart`), und `caseflow.at` legt Ergebnisse schon in den richtigen Fall.

**Gewünscht:** Unterscheiden zwischen „die KI ist belegt“ und „dieser Fall ist gerade in Arbeit“.

- **Geht während MIDAS:** Fall öffnen, lesen, bearbeiten, neu anlegen, Status, Tags, Link, Verlauf mit Entwicklern, Archiv, Bugreport schreiben und kopieren, Testmod, Testplan.
- **Geht nicht:** eine zweite KI-Anfrage, ein zweiter Lauf, Wechsel des Mod-Ordners. Am Knopf oder beim Klick steht der Grund, zum Beispiel „MIDAS benutzt gerade die lokale KI“. Kein Klick darf ohne Antwort bleiben.
- **Suchen und Prüfen ohne KI** (Suche im Mod, Vergleich, Events) nur, wenn es sicher neben dem Lauf geht. Im Zweifel gesperrt lassen, mit Grund.
- **Sichtbar bleiben:** ein kleiner Hinweis im Hauptfenster mit Häppchen „12 von 61“, Klick holt MIDAS nach vorn. Andere Meldungen unten dürfen ihn nicht überschreiben.
- **„Abbrechen“** im Hauptfenster muss sagen, was es abbricht. Fertige Häppchen bleiben.
- **Aufpassen:** `_ai_case`, `_paid`, `_extra_dirs`, `ai_target`, `var_complex` und das Modell gelten heute für das ganze Programm. Wechselt der offene Fall mitten im Lauf, darf nichts davon in den Lauf oder in den falschen Fall geraten. `_set_busy(False)` einer anderen Arbeit darf den Lauf nicht als beendet erscheinen lassen.
- `look_for_cases` (`gui.py:3700`) soll neue Fälle auch während des Laufs bemerken.
- **Tests:** Lauf mit nachgestellter KI, dabei drei Fälle öffnen, tippen, speichern, einen löschen. Danach stimmen Fälle und Zwischenstand.

### Zu G153: Antwort eines Entwicklers

**Von Spock gesehen:** Russ hat zu einem gemeldeten Fall geschrieben: „tech_engineering_12901 - removed as legacy tech“. Spock hat das über „📥 Antwort einfügen …“ mit dem Namen „Russ“ eingetragen. Gedacht ist dafür „💬 Entwickler …“, das war nicht zu erkennen. Bild: `entwicklerantwort-am-falschen-platz.png`.

**Folgen heute:** Russ' Satz steht als KI-Analyse im Fall, darüber „Gelb: Ursache gefunden“ und „dann melden“, obwohl der Fall schon gemeldet ist.

- **Knopf klarer:** „📥 Antwort einer KI einfügen …“. Bei einem gemeldeten Fall steht „💬 Entwickler …“ deutlich da, solange es noch keine Nachricht gibt.
- **Im Fenster nachfragen,** wenn der Name keine bekannte KI ist und der Fall schon gemeldet ist oder die Überschriften fehlen: „Ist das von einem Entwickler?“ Ein Knopf bringt Text und Namen in den Verlauf, nichts muss neu eingefügt werden. Bekannte Namen stehen in `cfg["zustaendig"]`.
- **Nachträglich verschieben:** Rechtsklick in „KI-Analyse“, „In den Verlauf mit Entwicklern verschieben“. Eine frühere Analyse kommt zurück, wenn es sie gibt, sonst ist das Feld leer. Damit kann Spock den Fall `2026-12-25_205909` selbst reparieren.
- **Ohne Überschriften kein „Ursache gefunden“:** `glance.level` macht aus jedem Text Gelb. Fehlt „### Ursache“, soll dort stehen, dass der Text keine Analyse ist. Und bei schon gemeldeten Fällen nie „dann melden“ raten.
- **Im Verlauf: wie weiter?** Nach dem Speichern ein Satz je Art der Nachricht. Bei „Ist eingebaut“ zum Beispiel: „Nach dem nächsten Update nachtesten.“ Neue Art „Entfernt“, dazu passt „in Entwicklung behoben“. Wie bisher nur vorschlagen.
- **Nur ein Teil beantwortet:** In diesem Fall geht es um zwei Technologien, die Antwort nennt eine. Kommt ein Schlüssel des Falls in der Nachricht nicht vor, das sagen, bevor der Status wechselt.

### Zu G154: „Neues Spiel nötig“

**Wunsch von Spock:** Manche Korrektur wirkt nur in einem neuen Spiel. Russ schreibt das teils dazu („Fix will require a new game“), bei Änderungen an der Karte gilt es immer. Wer im alten Spielstand nachtestet, hält eine Korrektur sonst für wirkungslos.

**Fehler dabei gefunden, bitte zuerst:** „Was ist neu?“ sieht Karten gar nicht. In `modnews.FOLDERS` (Zeile 18) fehlen `map` und `prescripted_countries`. Zwischen 7e555e79 und f97c0bb9 hat sich `map/setup_scenarios/23 STH_galaxy_default_b_galaxy_map.txt` geändert, zwischen 46479a94 und 7e555e79 ebenso. Beides zeigt das Werkzeug nicht. Die Dateien haben einen einzigen großen Block, darum bitte sinnvoll zusammenfassen (Systeme neu, entfernt, verschoben) statt alles auszugeben. `retest.check` prüfen, ob es dort auch fehlt.

- **Im Vergleich** ein Schild über der Tabelle und eine Spalte zum Filtern, je mit Grund:
  - **„Neues Spiel nötig“:** Dateien unter `map`. Das ist die Regel von Spock.
  - **„Wahrscheinlich neues Spiel nötig“:** `prescripted_countries`, `common/solar_system_initializers`, Ursprünge und Events, die nur beim Spielstart laufen (`on_game_start` und was von dort gerufen wird). Das ist eine Vermutung von Claude, bitte so kennzeichnen.
  - Alles andere: keine Aussage. Nie „altes Spiel reicht“ behaupten.
- **Am Fall:** Haken „Braucht ein neues Spiel“, im Bugreport beim Nachtesten und in „💬 Entwickler …“. Steht in einer Nachricht „new game“, „new save“ oder „neues Spiel“, schlägt das Werkzeug den Haken vor.
- **Beim Nachtesten und im Testplan:** Ist der Haken gesetzt und der Spielstand mit einer älteren Version begonnen (`save_start_version`), einen Satz zeigen: „Dieser Spielstand begann mit 7e555e79. Zum Nachtesten ein neues Spiel starten.“
- Die Spalte in „Meldungen“ nur, wenn sie nicht noch mehr Platz kostet, sonst ein Zeichen vor dem Status.

### Zu G155: Welche KI geht auf welchem Weg?

**Von Spock gesehen:** Unter „KI“ findet er nur Gemini und weiß nicht, wie ChatGPT gemeint ist.

Oben unter ⚙ Einstellungen, „KI“ eine kleine Tabelle, danach die Einstellungen wie bisher:

| KI | Von | Weg im Werkzeug | Kosten | Zustand |
|---|---|---|---|---|
| Lokale KI | eigener PC | Knopf „Lokal analysieren“, über Ollama | keine | bereit, 3 Modelle |
| Claude | Anthropic | Knopf „Mit Claude analysieren“, über Claude Code | Kontingent | gefunden |
| Gemini | Google | Knopf „Mit Gemini analysieren“, mit eigenem Schlüssel | je nach Konto | kein Schlüssel |
| ChatGPT | OpenAI | „Prompt kopieren → für den Browser“, Antwort einfügen | je nach Konto | geht immer |
| Andere | – | wie ChatGPT | je nach Konto | geht immer |

- Zustand wie in `checkup`, ohne Anfrage an eine bezahlte KI.
- Zu ChatGPT ein Knopf „So geht es“ mit drei Schritten.
- Keine Preise und keine Mengen nennen, sie ändern sich.

### Zu G156: Abgeschnittene Antwort von Gemini

`cloud.Parts` liest `finish_reason` (Zeile 165) und gibt es als `end` weiter, niemand wertet es aus. Endet eine Antwort mit `length`, fehlt der Schluss, und der Tester erfährt es nicht.

- Deutlich sagen: „Die Antwort ist abgeschnitten, der Schluss fehlt.“ Der Text bleibt. Als Prüfer zählt ein abgeschnittenes Urteil als „unklar“, nie als bestätigt.
- Auch `content_filter` und ein leerer Text brauchen einen verständlichen Satz.
- Nicht von selbst neu fragen, das kostet. Bitte prüfen, ob dasselbe bei der lokalen KI (`done_reason`) fehlt. Beim Lesen von Bildern gibt es das schon (`gui.py:2380`).

### Zu G166: Trefferquote der lokalen KI

**Von Grinsel und Spock:** 80 % richtige Funde reichen nicht. Aus dem Rest würden falsche Berichte, und Russ müsste sie prüfen. Man soll sehen, wie oft die lokale KI recht hat, und Unbestätigtes soll nicht im Forum landen.

**Eine echte Zahl:** Bei den Staatselementen (Beta 7e555e79) hat Claude alle 21 Verdachtsfälle der lokalen KI am Code gegengeprüft: 13 bestätigt, 8 widerlegt.

**Heute:** Funde der lokalen KI heißen schon „Verdacht“, und „☁ Von Claude gegenprüfen“ speichert „bestätigt“, „widerlegt“ oder „unklar“ (`sweep.State.judged`). Gezählt wird das nur einmal kurz nach dem Lauf. Wird ein Eintrag neu geprüft, verschwindet sein Urteil. Aus einem Verdacht lässt sich ohne Bestätigung ein Entwurf machen und melden, der Text sagt dann nur „not confirmed yet“.

**Trefferquote zeigen:**

- **In MIDAS je Bereich:** „Lokale KI, qwen3.8:27b: 13 von 21 geprüften Funden bestätigt, 8 widerlegt, 10 noch ungeprüft.“ (Die 10 ist nur ein Beispiel.) Immer mit den Zahlen, Prozent erst ab 20 geprüften Funden.
- **Getrennt** nach Bereich, Modell und Art der Frage. Eine Frage, die meist falsche Funde bringt, fällt so auf. Die Prüfung ohne KI zählt eigens und nie in die Quote der KI.
- **Als geprüft zählt:** ein Urteil von Claude, ein Test im Spiel, eine Antwort der Entwickler (Status „bestätigt“, „angenommen“, „in Entwicklung behoben“, „behoben“ oder „abgelehnt“, „so gewollt“). Bei Widerspruch gilt Entwickler vor Test vor Claude. „Unklar“ zählt für keine Seite und steht daneben.
- **Von Hand eintragen:** Urteil zu markierten Zeilen, mit einem Satz warum. Spock hat Prüfungen, die außerhalb des Werkzeugs liefen, auch die der Staatselemente: In seinem Zwischenstand steht zu keinem der 21 Funde ein Urteil.
- **Urteile dauerhaft aufheben,** in einer eigenen Datei, auch wenn der Eintrag neu geprüft wird oder verschwindet. Für die Anzeige am Fund gilt weiter nur ein Urteil zum heutigen Stand.
- **Ehrlich dazuschreiben:** Die Quote sagt, wie viele Funde stimmen. Wie viele Fehler die KI übersieht, sagen nur die Benchmarks. Beide Zahlen nicht vermischen.

**Unbestätigtes nicht melden:**

- Ein Fall aus einem Verdacht (`auto`) bekommt das Schild „Unbestätigt“, in „Meldungen“ und im Bugreport. Es geht weg durch ein bestätigendes Urteil oder durch „im Spiel gesehen“, das der Tester selbst setzt.
- **Solange es da ist,** sind Kopieren für Discord, Melden ins Berichte-Repo und der Status „bereit“ gesperrt, mit Grund und den Wegen: von Claude prüfen, im Spiel testen, verwerfen. Ein kleiner Ausweg „Trotzdem melden“ mit Rückfrage bleibt, der Bericht sagt dann oben deutlich, dass es ein unbestätigter Verdacht ist.
- **Widerlegtes** lässt sich gar nicht zum Entwurf machen, außer der Tester ändert das Urteil.
- **Sammelfälle:** nur bestätigte Zeilen vorgewählt, die übrigen einzeln dazu.
- **Eigene Beobachtungen bleiben frei:** Hat der Tester den Fehler im Spiel gesehen, ist der Fehler echt und nur die Ursache vielleicht falsch. Dann nichts sperren. Eine ungeprüfte Ursache der lokalen KI steht im Bericht aber als Vermutung, getrennt von der Beobachtung.
- Schon gemeldete Fälle bleiben, wie sie sind.

### Zu G167: Benchmark mit Gemini wartet

Antwort auf die Frage aus G146: Ja, Spock ist einverstanden. Bei der Grenze je Minute wartet der Lauf von selbst und macht weiter.

- Sichtbar mit Countdown und jederzeit abzubrechen. Nennt Google eine Wartezeit, gilt die, sonst etwa eine Minute.
- Die Grenze am Tag bleibt wie heute: anhalten und später fortsetzen. Lässt sich nicht erkennen, welche es ist, höchstens dreimal hintereinander warten, dann anhalten.
- Gilt nur für den Benchmark. Eine einzelne Analyse wiederholt weiter nichts von selbst.

### Zu G157: Testmod, verständlicher Ablauf

**Wunsch von Spock:** Die Testmod soll sich von selbst erklären. „Übernehmen“ sagt nicht, dass sich danach ein Editor öffnet.

**Heute** (`pages.py:1355`): sieben Überschriften gleichzeitig. Bei seinem Fall sind die obere und die untere Liste leer und nehmen trotzdem viel Platz. Unten links gibt es zweimal „Herausnehmen“.

- **Nummerierte Schritte** wie in der Fehlersuche (`steps.py`), der nächste ist hervorgehoben: 1. Datei holen, 2. ändern, 3. im Spiel testen, 4. Ergebnis eintragen, 5. in den Bugreport.
- **Knöpfe:** „Übernehmen“ wird „✎ Kopie anlegen und bearbeiten“, „Öffnen“ wird „✎ Bearbeiten“, „Andere …“ wird „Andere Datei …“.
- **Skript oder Text:** Dateien und Textkorrekturen in zwei Unterreiter. Vorn steht der, zu dem der Fall etwas hat. Leere Bereiche schrumpfen auf eine Zeile mit dem Grund.
- **„noch unverändert“** heißt: Es wurde noch nichts geändert. Dann ist „✓ funktioniert“ gesperrt und sagt, warum. Sonst landet ein Test ohne Änderung im Bericht.
- **Zu Schritt 3** ein Satz, was im Spiel zu tun ist: Playlist wählen, Spiel neu starten, und bei Bedarf der Hinweis aus G154.
- **Veraltet:** Hat sich das Original nach einem Update geändert, das hier deutlich zeigen. Die Testmod ersetzt sonst die neue Datei durch die alte.
- Im Feld „Lösung laut KI-Analyse“ stehen `**` und Backticks als Zeichen. Bitte wie im Verlauf mit Entwicklern formatieren.

### Zu G158: Editor wählen

**Heute:** `_open` (`pages.py:1619`) ruft `os.startfile`, Windows entscheidet.

- **⚙ Einstellungen:** „Editor für die Testmod“ mit „eingebaut“ (nach G159), „Standard von Windows“, gefundenen Editoren (Notepad++, Visual Studio Code) und „Anderes Programm …“.
- **An die richtige Zeile springen,** wenn der Fall eine nennt und der Editor es kann: Notepad++ mit `-n<Zeile>`, VS Code mit `--goto Datei:Zeile`. Bitte in deren Beschreibung nachsehen. Unbekannte Programme bekommen nur die Datei.
- **Sicher:** Nur eine vorhandene `.exe`, die der Tester selbst gewählt hat, nie aus einem Fall, einer Antwort oder dem Netz. Aufruf als Liste, nie über eine Shell. VS Code hat neben der `.exe` eine `code.cmd`, bitte nicht diese nehmen. Bearbeitet wird nur die Kopie in der Testmod.
- Fehlt das Programm später, das sagen und den Standard anbieten.

### Zu G159: Eingebauter Editor

**Idee von Grinsel, von Spock gewünscht:** Skripte direkt im Werkzeug ändern, daneben die Lösung der KI sehen.

- **Fenster mit drei Teilen:** links die Datei mit Zeilennummern, rechts oben die Lösung, rechts unten der Unterschied zum Original, der sich beim Tippen mitbewegt.
- **Können soll er:** suchen und ersetzen, zur Zeile springen, zu den Fundstellen des Falls springen, rückgängig, Kommentare und Klammerpaare hervorheben. Mehr nicht, es soll kein zweites Notepad++ werden.
- **Prüfung beim Speichern:** Klammern gezählt, mit Zeile, wo es nicht passt. Speichern geht trotzdem, nur mit Hinweis.
- **Nichts kaputt machen:** Zeichenkodierung, BOM und Zeilenenden bleiben, wie sie waren. `.yml` unter `localisation` brauchen den BOM. Lässt sich eine Datei nicht fehlerfrei lesen, nur ansehen lassen.
- **Nichts verlieren:** Vor dem ersten Speichern je Sitzung eine Sicherung. Schließen mit Ungespeichertem fragt. Hat ein anderes Programm die Datei inzwischen geändert, fragen statt überschreiben. Ungespeichertes übersteht einen Absturz.
- **Nur die Testmod:** Gespeichert wird ausschließlich dort (`TestMod.place`). Die Beta wird nie beschrieben, dafür ein Test.
- **Große Dateien:** `STH_buildings.txt` hat fast 19.000 Zeilen. Öffnen und Tippen dürfen dort nicht stocken, Hervorheben nur im sichtbaren Teil.
- Geht auch, während MIDAS läuft (G152).

### Zu G160: Vorschläge der KI einbauen

Das ist der offene Teil von E4. Heute gehen Vorschläge nur für Texte, Skripte muss man selbst abtippen.

- **Knopf „Änderung vorschlagen lassen“** im Editor, lokal, Claude oder Gemini, mit der üblichen Rückfrage. Die KI bekommt Analyse und die betroffene Stelle und antwortet nur mit Datei, bisherigem und neuem Text. Der Prompt der normalen Analyse bleibt unverändert, sonst passen die Benchmarks nicht mehr.
- **Zeigen, dann einbauen:** Jede Änderung steht als Vorher und Nachher da, mit „Einbauen“ und „Verwerfen“. Eingebaut wird nur in das Textfeld, gespeichert erst mit „Speichern“. Strg + Z nimmt sie als Ganzes zurück.
- **Nur wenn es passt:** Der bisherige Text muss genau einmal in der Datei stehen, Leerraum am Zeilenende ausgenommen. Sonst springt der Editor zur vermuteten Stelle und sagt, dass man selbst ändern muss. Nichts raten.
- **Prüfung ohne KI:** Gibt es die genannten Events, Flags und Schlüssel (`chain.check_claims`)? Stimmen die Klammern? Einwände stehen am Vorschlag.
- Steht in der Analyse schon ein Codeblock, lässt er sich markieren und an der Schreibmarke einfügen, ohne neue Anfrage.
- In die Notiz der Testmod kommt, von welcher KI die Änderung stammt. „Funktioniert“ setzt nur der Tester.
- Der Vorschlag kann nur Dateien nennen, die es in der Mod gibt. Er kann nichts löschen und nichts starten.

### Zu G161 bis G164: Neue Bereiche für MIDAS

Für alle vier gilt der Aufbau aus `sweepbase.py`: erst ohne KI, dann in Häppchen. Regeln, die auch im unveränderten Grundspiel anschlagen, sind ein Verdacht und kein sicherer Fund. Bitte je Bereich mit dem Grundspiel gegenrechnen, wenn du es hast. Sonst macht Claude das für Spock beim Prüfen.

**G161 Waffen.** `common/component_templates`, 1.433 Einträge `weapon_component_template`, 1.285 davon in Dateien von STNH. Der größte Bereich bisher.

- **Die Werte stehen woanders:** in `weapon_components.csv` und `mutation_weapon_components.csv` im selben Ordner. Das Werkzeug liest bisher keine CSV, sie muss also dazu.
- **Ohne KI, erste Zählung von Claude, noch nicht einzeln geprüft:** 10 Zeilen der CSV ohne Waffe, 39 Waffen ohne Werte, 89 von 1.314 sichtbaren Waffen ohne eigenen Text. Manches davon ist sicher Absicht oder über `component_set` benannt.
- **Dazu:** fehlende Technologie in `prerequisites`, `upgrades_to` auf etwas, das es nicht gibt (zurzeit keine), fehlendes Icon, Stufe schwächer als ihr Vorgänger, größere Größe schwächer als kleinere, Mindestschaden über Höchstschaden. Die letzten drei sind immer nur ein Verdacht.
- **Zusammenfassen:** S, M, L und die Stufen einer Waffe gehören in ein Häppchen, `component_set` und `upgrades_to` helfen dabei. Vor dem Start zeigen, wie viele Häppchen und wie lange es etwa dauert.
- **An die KI** nur, was Verstand braucht: Passt der Text zu den Werten? Keine Fragen zur Balance.

**G162 Traditionen.** `common/traditions` (457 Einträge, 415 aus STNH), dazu `tradition_categories` (67) und `ascension_perks` (62). Wunsch von Spock: vergleichen, Funktion, Lokalisierung.

- **Lokalisierung:** Name und Beschreibung, alle Tooltips, auch in `tradition_swap`. Belegt ist ein Fall mit `custom_tooltip = BLANK_STRING`, der im Spiel leer erscheint (`STH_traditions.txt`, `tr_harmony_undine_4`).
- **Funktion:** keine Wirkung und kein anderes Skript fragt danach, unbekannte Modifikatoren, Verweise auf Fehlendes, Tradition in keiner Kategorie, Kategorie mit fehlender Tradition.
- **Vergleich:** Was verspricht der Text, was steht im `modifier`? Und zwischen den Varianten eines Reichs (`tradition_swap`): Hat eine keine Wirkung, die die anderen haben?

**G163 Ursprünge.** Grinsel nannte „Civics, Startpunkte“. Die Staatselemente gibt es schon, aber `civics.build` (Zeile 191) lässt die 114 Ursprünge (`is_origin = yes`) bewusst weg.

- **Eigener Bereich** mit denselben Prüfungen wie bei Staatselementen, soweit sie passen. Die gespeicherten Ergebnisse der Staatselemente bleiben gültig.
- **Dazu, was den Start betrifft:** Gibt es das Startsystem (`initializers`), die Startflagge, das Start-Event, die genannten Gebäude, Schiffe und Technologien? Passt der Text zu dem, was das Reich wirklich bekommt (`civics.given_at_start`)?
- **Vorgegebene Reiche** in `prescripted_countries`: Gibt es Ursprung, Staatselemente, Regierungsform, Spezies und Startsystem, die dort stehen?

**G164 Stufenaufstieg der Anführer.** Grinsel sprach von Eigenschaften der Anführer und „Leader-Perks“. Spock weiß nicht, was genau gemeint ist, **Grinsel, bitte sag es hier unten.** **Annahme von Claude:** die Auswahl, die ein Anführer beim Aufstieg bekommt. Meint Grinsel etwas anderes, gilt das.

- **In der Mod nachgesehen:** Laut `common/defines/sth_defines.txt` gibt es bei jeder Stufe von 1 bis 10 eine Auswahl, ab Stufe 4 die Unterklasse, ab Stufe 8 die Bestimmung („destiny trait“).
- **Texte, Wirkung und Gewicht** jeder Eigenschaft prüft „Anführereigenschaften“ schon. Bitte nicht doppelt bauen, sondern dort ergänzen.
- **Neu ist der Weg nach oben:** Hat jede Klasse auf jeder Stufe genug Auswahl? Gibt es für jede Unterklasse und jede Bestimmung etwas, und ist es erreichbar? Führt `replace_traits` lückenlos von Stufe zu Stufe? Welche Eigenschaft kann nie erscheinen?
- **Auch je Reich:** Undine und Borg haben eigene Bedingungen. Bleibt dort eine Auswahl leer?

### Zu G165: Sicherheit prüfen, Blick auf diese Runde

- **Fremdes Programm (G158):** Was landet in der Befehlszeile? Was ist mit Leerzeichen, Anführungszeichen und Dateinamen, die mit `-` beginnen?
- **Schreiben (G159, G160):** Führt ein Name aus Fall, Antwort oder Verknüpfung aus der Testmod hinaus? Bleiben Beta, Spiel, Workshop und Spielstände unberührt?
- **Text der KI und der Entwickler (G153, G160)** bleibt Inhalt und löst nichts aus.
- **Paralleles Arbeiten (G152):** Kann eine Zustimmung zu Claude oder Gemini für die falsche Anfrage gelten?
- Wächter und Tabelle in `SICHERHEIT.md` nachtragen. Der Satz „Gestartet werden nur Claude Code, Ollama, git und Bordmittel“ stimmt nach G158 nicht mehr. Was sich ausnutzen lässt, erst beheben und dann beschreiben, denn dieses Repo ist öffentlich.

---

**Zum Schluss** bitte wie immer: Ergebnis je Punkt, eine kurze Testliste für Spock mit dem Wichtigsten zuerst, und ehrlich, was nicht geprüft ist.

## 2026-12-27 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.141.1) auf.


### G150 Senkrechter Rollbalken (1.141.2)

- Deine Ursache stimmt: Die Tabelle nahm sich den Platz zuerst. Das Anlegen steht jetzt an einer Stelle, `bars.upright`, und der Balken kommt dort zuerst. Alle genannten Stellen benutzen sie.
- Der Balken ist 14 Pixel breit mal Vergrößerung, senkrecht und waagerecht. Der Testplan behält seinen breiteren für den Finger.
- Der Griff hat eine eigene Farbe zwischen Knopf und gedämpfter Schrift, je Design berechnet.
- Neuer Test: jede Tabelle in jedem Reiter, Fenster 1000 × 660, „Rund“ und „Klassisch“.

### G151 Git von Fork (1.141.3)

- `find_git` sucht auch unter `Fork\git\*`, die alten Wege bleiben. Über alle Ordner von Fork hinweg gewinnt die höchste Nummer, als Zahl verglichen.
- „Einrichtung prüfen“: Fehlt `git.exe` und der Verlauf der Mod ist lesbar, steht dort „–“. Ein „✗“ gibt es nur noch, wenn der Verlauf selbst fehlt.
- Beim Spielstand nennt der Hinweis jetzt den wahren Grund: Im Mod-Ordner steht nicht, wann welche Version da war.

### G152 Weiterarbeiten, während MIDAS läuft (1.142.0)

- Das Werkzeug unterscheidet jetzt `_busy` (KI oder Suche belegt) und `locked` (der offene Fall ist in Arbeit). Läuft nur MIDAS, ist `locked` falsch.
- **Geht nebenher:** Fälle öffnen, bearbeiten, anlegen, zusammenlegen, löschen, Archiv, Status, Tags, Verlauf mit Entwicklern, Bugreport, Testmod, Testplan, Entwürfe aus MIDAS selbst. Neue Fälle in „Meldungen“ fallen auch während des Laufs auf.
- **Gesperrt, mit Grund:** zweite KI-Anfrage, Übersetzen des Bugreports, Suche im Mod, Vergleich, Events und Bilder prüfen, Wechsel des Mod-Ordners. Auch ein Klick auf einen grauen Knopf nennt den Grund.
- **Oben links** steht „MIDAS: 12 von 61“ als Knopf, unabhängig von den Meldungen unten. Daneben „⏹ MIDAS abbrechen“.
- **Nichts vermischt sich:** Fall und Ordner einer Anfrage werden beim Start festgehalten (`_run_of`). Das Ende einer anderen Arbeit beendet den Lauf nicht mehr. Fehler von MIDAS stehen nicht mehr im Protokoll des offenen Falls.
- Gilt für die Prüfung ohne KI, mit der lokalen KI und für „Von Claude gegenprüfen“. Für Benchmarks und Reihen von Entwürfen bleibt alles wie bisher.

### G153 Antwort eines Entwicklers (1.143.0)

- **Knopf** heißt „📥 Antwort einer KI einfügen …“. Bei einem gemeldeten Fall ohne Nachricht ist „💬 Entwickler …“ hervorgehoben.
- **Nachfrage im Fenster:** Sie kommt bei einem Namen aus `cfg["zustaendig"]` immer, bei anderen unbekannten Namen, wenn der Fall gemeldet ist oder die Überschriften fehlen. Bis zur Antwort ist „Übernehmen“ gesperrt. Ein Knopf legt Text und Namen in den Verlauf.
- **Nachträglich:** Rechtsklick in „KI-Analyse“, „In den Verlauf mit Entwicklern verschieben“, mit Rückfrage. Die letzte noch vorhandene Antwort einer KI kommt zurück, ohne ihr Urteil, denn das ist nicht je Antwort gespeichert. Der alte Text steht zusätzlich im Debug-Protokoll.
- **Keine Analyse:** Fehlt „Ursache“ und gab es keine Gegenprüfung, steht dort „Das ist keine Analyse“, auch bei alten Fällen. In „Meldungen“ steht „? keine Analyse“. Bei gemeldeten Fällen rät der Kasten nie mehr zum Melden.
- **Im Verlauf:** ein Satz „Wie weiter“ je Art, neue Art „Entfernt“. Kommt eine Nachricht aus dem anderen Fenster, ist die Art nach Stichwörtern vorbelegt, du kannst sie ändern.
- **Nur ein Teil beantwortet:** Der Hinweis steht über „Status übernehmen“. Nennt die Nachricht gar keinen Schlüssel („Fixed.“), kommt er nicht, dann gilt sie wohl dem ganzen Fall.

**Für den Fall `2026-12-25_205909`:** öffnen, Rechtsklick in „KI-Analyse“, verschieben, im Verlauf den Status prüfen.

### G154 „Neues Spiel nötig“ (1.144.0)

- **Zuerst der Fehler:** `map` und `prescripted_countries` stehen jetzt in `modnews.FOLDERS`. „Bitte nachtesten?“ benutzt dieselbe Liste und sieht sie damit auch.
- **Karten** werden nach Systemen verglichen: neu, entfernt, verschoben, sonst geändert, dazu andere Angaben. Geprüft an allen Karten der installierten Mod, alle Systeme werden erkannt (bis zu 3.757 je Karte).
- **Schild und Spalte „Neues Spiel?“** mit Grund, die Spalte lässt sich filtern. „Wahrscheinlich“ trägt den Zusatz, dass es eine Vermutung ist. Steht nichts da, heißt das nur, dass das Werkzeug es nicht weiß.
- **Events beim Spielstart:** alles, was von `on_game_start…` erreichbar ist und von nirgendwo sonst gerufen wird. In der installierten Mod sind das 118. Gelesen wird die installierte Mod, nicht der alte Stand im Verlauf. Das kostet beim Vergleich etwa zwei Sekunden, nur wenn sich Events geändert haben.
- **Haken „Braucht ein neues Spiel“** im Bugreport und in „💬 Entwickler …“, dort mit Vorschlag, wenn die Nachricht davon spricht. In „Meldungen“ steht dafür 🆕 vor dem Status, keine eigene Spalte.
- **Beim Nachtesten und im Testplan** kommt der Satz mit der Version, mit der der Spielstand begann. Ist sie unbekannt, steht nur „Zum Nachtesten ein neues Spiel starten.“

**Nicht geprüft:** deine genannten Vergleiche (7e555e79 und f97c0bb9). Auf Grinsels PC hat die Mod keinen Git-Verlauf. Der Vergleich ist mit einem kleinen nachgebauten Verlauf getestet.

### G155 Welche KI geht auf welchem Weg? (1.144.1)

- Die Tabelle steht oben unter ⚙ Einstellungen, „KI“, mit deinen Spalten und Zeilen. Der Zustand kommt aus dem, was das Werkzeug schon weiß, gefragt wird keine KI.
- Knopf „ChatGPT: So geht es“ mit drei Schritten.
- Der Bereich rollt jetzt, damit das Fenster nicht höher wird als bisher.

### G156 Abgeschnittene Antwort (1.144.2)

- `finish_reason` wird jetzt ausgewertet. Bei `length` steht der Hinweis in „KI-Analyse“, oben in der Fehleranalyse und unten in der Meldung. Der Text bleibt, neu gefragt wird nicht.
- Ein abgeschnittenes Gutachten zählt als „unklar“, auch wenn „BESTÄTIGT“ schon dastand.
- `content_filter` und eine leere Antwort haben eigene Sätze.
- **Lokale KI:** Dort fehlte es ebenso, `done_reason` wird jetzt genauso behandelt. In MIDAS erscheint der Hinweis nicht, dort wird nach fehlenden Antworten ohnehin noch einmal gefragt.

### G166 Trefferquote und unbestätigte Funde (1.145.0)

**Trefferquote**
- In MIDAS steht je Modell ein Satz wie in deinem Beispiel, Prozent ab 20 geprüften Funden. „Trefferquote …“ zeigt die Zahlen je Modell und Art der Frage. Funde ohne KI zählen eigens.
- Ein Fund ist eine Zeile der Tabelle, also eine Ursache. Mehrere Stufen derselben Eigenschaft zählen einmal.
- Urteile stehen dauerhaft in `grosspruefung/urteile.json`, mit Quelle, Grund und Datum. Schon vorhandene Urteile von Claude werden beim ersten Öffnen übernommen. Ist die Datei nicht lesbar, wird sie nie überschrieben.
- „✎ Urteil eintragen …“ für markierte Zeilen, mit Quelle (Claude, Test im Spiel, Entwickler) und Pflichtsatz. Damit kannst du die 21 Staatselemente nachtragen.
- Aus Fällen folgt das Urteil über den Status, wie von dir beschrieben. Bei einem Sammelfall gilt der Status für alle seine Funde.

**Unbestätigtes**
- Schild „Unbestätigt“ in „Meldungen“ (Spalte „Art“, zum Filtern) und im Bugreport, dort mit den Wegen als Knöpfen.
- Gesperrt sind Kopieren für Discord, Paket, Melden ins Berichte-Repo und „bereit“, auch über die Übersicht und die Taste.
- Es fällt weg, wenn Claude in MIDAS oder als Prüfer im Fall bestätigt, oder mit „👁 Im Spiel gesehen“. Eine Bestätigung nur durch die lokale KI reicht nicht.
- „Trotzdem melden …“ fragt nach. Danach steht der Hinweis ganz oben im Bericht, auch im Berichte-Repo.
- Es gilt auch für Entwürfe aus „Ähnliche Fehler“. Ältere Entwürfe werden an ihrer Beschreibung eingeordnet, im Zweifel als unbestätigt.
- **Sammelfall:** nur Bestätigtes vorgewählt, den Rest nimmst du einzeln dazu. Hängst du Unbestätigtes an einen eigenen Fall, steht es dort je Zeile dabei.
- **Eigene Fälle** sind nie gesperrt. Eine Ursache einer KI ohne Bestätigung heißt im Bericht „assumption by an AI, not verified“.

### G167 Benchmark mit Gemini wartet (1.145.1)

- Gewartet wird vor der einzelnen Anfrage, nicht vor der ganzen Aufgabe. Sonst begänne eine Analyse mit vielen Schritten jedes Mal von vorn.
- Nennt Google eine Wartezeit, gilt die, sonst eine gute Minute. Der Countdown steht im Fenster, „Abbrechen“ und „Anhalten“ wirken sofort. Die Wartezeit zählt nicht zur gemessenen Dauer.
- Grenze am Tag, fehlendes Guthaben oder eine Wartezeit über fünf Minuten: anhalten wie bisher.
- Ist die Art der Grenze nicht zu erkennen, wartet der Lauf höchstens dreimal hintereinander. Steht dort sicher „je Minute“, höchstens zehnmal.
- Eine einzelne Analyse wiederholt weiter nichts von selbst.

**Nicht geprüft:** eine echte Meldung von Google. Erkannt wird die Form, die Google für seine Fehler beschreibt (`retryDelay`, `quotaId`), dazu `Retry-After` und der Satz „retry in … s“.

### G157 Testmod, verständlicher Ablauf (1.146.0)

- Fünf Schritte, der nächste ist hervorgehoben. Ob du schon getestet hast, erkennt das Werkzeug daran, dass Stellaris seit der letzten Änderung ein neues `error.log` angelegt hat.
- Unterreiter „Skriptdateien“ und „Texte“, vorn steht der, zu dem der Fall etwas hat. Wählst du selbst einen, bleibt er. Leere Listen sind eine Zeile mit dem Grund.
- Knöpfe umbenannt wie gewünscht, „Herausnehmen“ heißt jetzt „Datei herausnehmen“ und „Text herausnehmen“.
- „✓ funktioniert“ ist bei ungeänderten Kopien gesperrt, mit Grund. „✗ funktioniert nicht“ geht weiter.
- „Veraltet“ steht oben in Rot, mit Dateinamen und was zu tun ist.
- „Lösung laut KI-Analyse“ zeigt fett und Code richtig an.
- Speicherst du im Editor und kommst zurück, sieht der Reiter das von selbst.

### G158 Editor wählen (1.146.1)

- ⚙ Einstellungen, „Allgemein“: Standard von Windows, gefundene Editoren (Notepad++, Visual Studio Code) und „Anderes Programm …“. „Eingebaut“ kommt mit G159 dazu.
- Zeile: zuerst die, die die Analyse zu genau dieser Datei nennt, sonst die der Fundstelle. Schalter laut Beschreibung der Hersteller: `-n<Zeile>` und `--goto Datei:Zeile`.
- Gestartet wird nur eine vorhandene `.exe` auf diesem PC, als Liste, nie über eine Shell und nie die `code.cmd`. Die Datei steht immer mit vollem Pfad da, ein Name mit `-` am Anfang kann also kein Schalter werden.
- Fehlt das Programm später, fragt das Werkzeug, ob es den Standard von Windows nehmen soll.

### G159 Eingebauter Editor (1.147.0)

- Aufbau wie gewünscht, der Unterschied wird im Hintergrund berechnet. Er ist jetzt die Vorgabe unter „Editor für die Testmod“, dort lässt sich weiter ein anderes Programm wählen.
- **Kann:** suchen und ersetzen, Zeile, Fundstellen des Falls, rückgängig, Kommentare, Texte und Klammerpaare hervorheben. Neue Zeilen rücken so weit ein wie die alte.
- **Bytes bleiben:** BOM und Zeilenenden, auch wenn sie in einer Datei gemischt sind. Gegengeprüft an allen 3.123 Skriptdateien der installierten Mod: gelesen und zurückgewandelt sind sie Byte für Byte gleich. Lässt sich eine Datei nicht fehlerfrei lesen, geht nur ansehen.
- **Klammern:** An denselben 3.123 Dateien schlägt die Prüfung nirgends an. Fehlt eine Klammer, nennt sie die Zeile, an der es auffällt, nicht das Ende der Datei.
- **Nichts geht verloren:** Sicherung vor dem ersten Speichern je Sitzung, Rückfrage beim Schließen und wenn ein anderes Programm gespeichert hat, Entwurf gut eine Sekunde nach dem letzten Tastendruck.
- **Nur die Testmod:** Vor jedem Speichern wird der Ort neu geprüft (`TestMod.own`), auch über Verknüpfungen. Dafür gibt es einen Test.
- **Lange Dateien:** gefärbt wird nur, was zu sehen ist. Ein Test öffnet 19.000 Zeilen und misst das Tippen.

### G160 Vorschläge der KI einbauen (1.148.0)

- Knopf im Editor mit lokaler KI, Claude und Gemini, mit der üblichen Rückfrage. Die KI bekommt die Analyse und den Block um die Stelle des Falls, oder das, was du markiert hast. Der Prompt der normalen Analyse ist unverändert.
- Vorher und Nachher, „✓ Einbauen“ und „Verwerfen“. Eingebaut wird nur ins Textfeld, Strg + Z nimmt es als Ganzes zurück. Tippst du inzwischen weiter, wird die Stelle neu gesucht.
- Steht der bisherige Text nicht genau einmal da, ist „Einbauen“ gesperrt und der Editor springt zur vermuteten Stelle.
- Einwände ohne KI: erfundene Dateien, neue Namen, die weder in der Mod noch im Grundspiel vorkommen, und Klammern. `chain.check_claims` passte dafür nicht, es prüft eine ganze Analyse gegen ihre Belege. Nachgeschlagen wird im selben Verzeichnis wie bei „Meintest du …?“.
- „⤵ Markiertes einfügen“ übernimmt Code aus der Lösung ohne neue Anfrage.
- Die Notiz der Testmod nennt die KI, aber nur, wenn die Änderung beim Speichern noch dasteht. „Funktioniert“ setzt nur der Tester.
- Betrifft ein Vorschlag eine andere Datei der Mod, sagt das Werkzeug, dass du sie zuerst holen musst.

### G168 KI-Antwort und Antwort der Entwickler (1.148.1)

G153 war schon gestellt, darum ein eigener Pull Request.

- Überall „📥 KI-Antwort einfügen …“, auch im Fenstertitel, in Hinweisen und in der Anleitung.
- **Schritt 6** hat eine eigene Zeile unter Schritt 5. Daneben passte er im kleinsten Fenster nicht. Vor dem Melden steht dort grau „nach dem Melden“, danach der Knopf und der Stand, zum Beispiel „1 Nachricht wartet auf Antwort“ oder „Nach dem nächsten Update nachtesten“.
- Der Knopf links oben ist weg, es gibt nur noch diesen, den im Bugreport und den in „Meldungen“, alle mit demselben Namen.
- Anfänger-Modus: dieselbe Zeile unter dem Link zum Beitrag, erst nach dem Melden.

### G161 MIDAS: Waffen (1.149.0)

Gerechnet an der installierten Mod auf Grinsels PC, das ist vielleicht nicht genau dein Stand, und am unveränderten Grundspiel.

| Fund | Mod | Grundspiel |
|---|---|---|
| Waffe ohne Kampfwerte | 39, davon 28 unsichtbare | 0 |
| Name fehlt | 24 | 0 |
| Zeile in der Tabelle ohne Waffe | 0, siehe unten | 36, darum nur Verdacht |
| Stufe schwächer als ihr Vorgänger | 4 | 0, trotzdem nur Verdacht |
| Fehlende Technologie, nächste Stufe oder Icon | 0 | 0 |

- **39 Waffen ohne Werte** wie bei dir. Bei 35 davon liegt es daran, dass die Tabelle der Mod die des Grundspiels ganz ersetzt und deren Zeilen weglässt, zum Beispiel `STELLARITE_BEAM`. Das steht im Fund dabei. Bleiben 4: `AUTOCANNON_1` bis `3` und `EXTRA_LARGE_PULSE_PHASER_4`.
- **Zeilen ohne Waffe:** Deine 10 kommen zustande, wenn man nur in der Mod sucht. Acht davon gehören zu Bauteilen des Grundspiels, die im Spiel weiter gelten, zum Beispiel `ELDER_SPACE_WHALE_WEAPON`. Die Regel bleibt, zurzeit findet sie nichts.
- **24 statt 89 Waffen ohne Namen:** Heißt die Waffe wie ihr `component_set`, gilt sie als benannt.
- Schwächer heißt unter 90 % Schaden je Tag, Trefferchance und die drei Schadensfaktoren eingerechnet.
- Größen und Stufen einer Waffe kommen in dasselbe Häppchen. An die KI gehen nur Waffen mit Beschreibung und Werten, gleiche Texte mit gleichen Faktoren einmal. Das sind hier 863 von 1.433.
- Vor dem Start steht, wie viele Häppchen es sind. Die Dauer kennt das Werkzeug erst nach dem ersten Häppchen mit diesem Modell, danach merkt es sie sich.

**Nicht geprüft:** ob die Funde im Spiel wirklich zu sehen sind, und wie gut die lokale KI hier antwortet.

### G162 MIDAS: Traditionen (1.150.0)

Gerechnet wie bei den Waffen: 569 Einträge der Mod, Traditionen, Kategorien und Aufstiegsvorteile zusammen.

| Fund | Mod | Grundspiel |
|---|---|---|
| Leerer Tooltip verdeckt Wirkung | 6 | 1 |
| Unbekannter Modifikator | 7 | 0 |
| Keine Wirkung | 2 | 0 |
| Variante ohne Wirkung, andere haben eine | 2 | 1 |
| Text fehlt oder ist noch Englisch | 6 | 0 |
| Tradition ohne Kategorie, Verweis ins Leere | 0 | 0 |

- Dein Fall `tr_harmony_undine_4` wird gefunden, dazu zum Beispiel `tr_futility_borg_5` und `ap_galactic_contender`. Der Text `BLANK_STRING` besteht nur aus einem Zeilenumbruch.
- **Unbekannte Modifikatoren:** zum Beispiel `subject_tribute_mult` in vier Traditionen und `subject_integration_influence_cost_mult`. Sie kommen im ganzen Grundspiel nicht vor und haben keinen Namen, vielleicht stammen sie aus einer alten Fassung von Stellaris.
- Bis auf fehlende Texte und Verweise ist alles nur ein Verdacht.
- Die KI vergleicht Text und Wirkung, auch je Variante. Gefragt wird nur, wo es beides gibt, das sind 218 Einträge.

### G163 MIDAS: Ursprünge (1.151.0)

Alle 114 Ursprünge der Mod sind dabei, 40 davon sind abgeschaltet und werden nur gezählt. Dazu 112 vorgegebene Reiche. Gerechnet wie bei den Waffen.

| Fund | Mod | Grundspiel |
|---|---|---|
| Startsystem gibt es nicht | 2, beide bei `origin_fear_of_the_dark` | 0 |
| Startflagge, nach der niemand fragt | 29 Stellen, nur Verdacht | 4 |
| Text oder Name eines Modifikators | 9 | 1 |
| Text nennt ein abgeschaltetes Gebäude | 1 | 0 |
| Vorgegebenes Reich verweist ins Leere | 0 | 0 |

- **Startflaggen:** Fast alles ist `custom_start_screen`. Im Grundspiel fragt ein Skript danach, in der Mod keins mehr. Gleiche Ursache ist in der Tabelle eine Zeile.
- **Gaben beim Start** kommen aus derselben Auswertung wie bei den Staatselementen: Skripte zum Spielstart, die nach dem Ursprung fragen. Geprüft wird, ob es Technologie, Gebäude und Event gibt.
- **Vorgegebene Reiche:** Ursprung, Staatselemente, Herrschafts- und Regierungsform, Ethik, Speziesklasse, Eigenschaften, Planetenklasse und Startsystem. Ein leeres Startsystem heißt „zufällig“ und zählt nicht.
- Die gespeicherten Ergebnisse der Staatselemente bleiben gültig, ihr Bereich ist unverändert. Dafür gibt es einen Test.

### G164 MIDAS: Stufenaufstieg der Anführer (1.152.0)

Gebaut nach deiner Annahme, als neue Art „Aufstieg“ im Bereich „Anführereigenschaften“. Texte, Wirkung und Gewicht sind nicht doppelt, gespeicherte Ergebnisse bleiben gültig. **Grinsel hat die Frage noch nicht beantwortet.** Meint Grinsel etwas anderes, bauen wir es dazu.

Gerechnet an 1.083 Eigenschaften der Mod:

| Fund, alles nur Verdacht | Mod | Grundspiel |
|---|---|---|
| Auf einer Stufe gibt es nichts zu wählen | 0 | 0 |
| Stufe für eine Klasse nicht zu erreichen | 1 (`leader_trait_maniacal_3`, wie im Grundspiel) | 1 |
| Kette der Stufen unterbrochen | 1 (wie im Grundspiel) | 1 |
| Kann nie erscheinen | 108 | 4 |

- **Auswahl:** Kommandanten, Beamte und Forscher, je für ein gewöhnliches Reich, Undine und Borg: genug vor der Unterklasse, eine Unterklasse auf Stufe 4, zu jeder Unterklasse Veteranen-Eigenschaften und ab Stufe 8 eine Bestimmung. Überall ist etwas da.
- **Wie sicher ist das?** Bedingungen lassen sich ohne Spiel nur zum Teil ausrechnen. Was offen bleibt, zählt zugunsten der Mod. „0“ heißt also: Nichts ist nachweislich leer.
- **Kann nie erscheinen:** Sie sind von der Auswahl ausgenommen, und kein Skript vergibt sie, auch nicht über zusammengesetzte Namen. 102 der 108 stammen aus dem Grundspiel, die Mod hat wohl die Stelle ersetzt, die sie dort vergibt. Sie stehen zusammen in einer Zeile. Sie schaden nicht, können aber weg.

### G169 „Problem mit A.R.G.U.S. melden“ (1.153.0)

- **Wo:** ⚙ Einstellungen unter „Wartung“ und „Über“ und im Debug-Verlauf statt „🩺 Absturzbericht“. Nach einem Programmfehler fällt der Knopf unten rechts wie bisher auf. Die Frage nach einem Absturz führt auch dorthin.
- **Inhalt** wie gewünscht, dreizehn gleichbleibende Überschriften auf Englisch, damit jede KI sie versteht. Die Haken für Fall und letzte KI-Anfrage sind immer erst aus.
- **Vorschau** lässt sich ändern. Schreibst du selbst hinein, baut das Werkzeug sie nicht mehr um, außer du klickst auf „↺ Neu zusammenstellen“. Vor dem Kopieren, Speichern und Melden sieht es noch einmal nach und fragt, wenn noch ein Name, Pfad oder Schlüssel dasteht. `cases.still_named` kennt nur Dateien und den Benutzernamen, darum gibt es dafür `trouble.leaks`.
- **Letzte Schritte:** Knöpfe, Tasten, Reiter und Fenster. Meldungen und Rückfragen fehlen mit Absicht, dort stehen Titel von Fällen.
- **Bilder** kommen aus der Zwischenablage oder einer Datei, dann wird es ein Zip. Was darauf zu lesen ist, kann das Werkzeug nicht prüfen, das steht dabei.
- **Kennung** aus Fehlerart, Datei und Funktion, ohne Zeilennummer, denn die ändert sich mit jeder Version.
- **GitHub:** Nach einer Rückfrage wird der Text kopiert und das Formular geöffnet. Vorlage: `.github/ISSUE_TEMPLATE/werkzeug.md`, ein Test vergleicht die Überschriften.
- **Startet nicht:** `debug/startfehler.md`, auch wenn schon das Laden scheitert. Die Meldung nennt den Ort.
- `FEHLER_IM_WERKZEUG.md` ist für jede KI geschrieben.

**„Issues“ sind in diesem Repo eingeschaltet,** das ist nachgesehen. Die Vorlage gilt erst, wenn sie auf `master` liegt.

### G165 Sicherheit, Blick auf diese Runde (1.153.1)

- **Fremdes Programm:** In der Befehlszeile stehen nur das gewählte Programm, eine Zeilennummer und der volle Pfad einer Textdatei der Testmod, als Liste. Leerzeichen, Anführungszeichen und Namen mit `-` am Anfang sind getestet.
- **Schreiben:** Editor und Vorschläge kommen nicht aus der Testmod hinaus. **Gefunden und behoben:** Bei den älteren Schreibwegen der Testmod fehlte dieselbe Prüfung. Jetzt gehen alle durch `TestMod.own`.
- **Text der KI und der Entwickler** bleibt Inhalt. **Gefunden und behoben:** Zwei neue Auswertungen dieser Runde wurden bei eigens gebauten Texten sehr langsam. Alle neuen sind jetzt gemessen, dazu gibt es einen Test.
- **Paralleles Arbeiten:** Läuft MIDAS, startet keine zweite Anfrage und wird keine Zustimmung geholt. Fall und Ordner einer Anfrage stehen beim Start fest.
- **Berichte über das Werkzeug:** siehe G169.
- Wächter, Tabelle und der Satz zu den gestarteten Programmen in `SICHERHEIT.md` sind nachgetragen.

### Testliste für Spock, das Wichtigste zuerst

1. **MIDAS nebenher (G152):** Großprüfung mit der lokalen KI starten, dann drei Fälle öffnen, etwas ändern, speichern. Oben muss „MIDAS: … von …“ weiterzählen.
2. **Fall `2026-12-25_205909` (G153):** Rechtsklick in „KI-Analyse“, in den Verlauf verschieben.
3. **Testmod mit dem eingebauten Editor (G157, G159):** Kopie anlegen, ändern, speichern, im Spiel testen. Danach in Fork nachsehen, dass die Beta unverändert ist.
4. **Unbestätigter Fund (G166):** aus MIDAS einen Verdacht zum Entwurf machen und versuchen, ihn zu kopieren. Und die 21 Urteile zu den Staatselementen mit „✎ Urteil eintragen“ nachtragen.
5. **„Was ist neu?“ (G154):** 7e555e79 gegen f97c0bb9. Die Karte 23 muss mit „Neues Spiel nötig“ dastehen.
6. **Problem melden (G169):** Bericht mit allen Haken ansehen. Steht irgendwo noch etwas Privates?
7. **Rollbalken (G150)** in „Mod-Versionen“ und „Meldungen“ auf dem 4K-Bildschirm, **Git von Fork (G151)** unter „Einrichtung prüfen“.
8. **Neue Bereiche in MIDAS (G161 bis G164):** je einmal „Prüfen, ohne KI“, ein paar Funde im Spiel nachsehen.
9. **Änderung vorschlagen lassen (G160)** mit Claude oder der lokalen KI.
10. **Gemini (G156, G167):** Benchmark bis zur Grenze je Minute laufen lassen.
11. **Schritt 6 (G168)** in der Fehlersuche bei einem gemeldeten Fall, **Übersicht der KIs (G155)** in den Einstellungen, **Notepad++ oder VS Code (G158)** als Editor.

### Nicht geprüft

- Keine echte Anfrage an eine KI, weder lokal noch an Claude oder Gemini. Alles lief mit nachgestellten Antworten.
- Das Aussehen hat niemand auf einem echten Bildschirm angesehen, auch nicht den Rollbalken auf 4K.
- Notepad++ und VS Code wurden nicht wirklich gestartet, nur der Aufruf ist geprüft.
- Keiner der MIDAS-Funde ist im Spiel nachgesehen.
- Deine beiden genannten Mod-Versionen, denn auf Grinsels PC hat die Mod keinen Git-Verlauf.

### Fragen

- **An Grinsel, zu G164:** Was genau waren „Leader-Perks“? Gebaut ist die Annahme von Claude, die Auswahl beim Stufenaufstieg.
- **An Spock:** Soll der eingebaute Editor die Vorgabe bleiben? Wer nichts eingestellt hat, bekommt ihn jetzt statt des Standards von Windows.
