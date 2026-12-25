# Elfte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 72 bis 78 der Reihe nach übernehmen, testen, danach neue Punkte freigeben)
Ergebnis: Das Verlauf-Fenster ist 1.64.1. Vorsortieren, Nachträge (G61) sind 1.65.0. Eigener Titel (G56) ist 1.66.0. Was automatisch geprüft wird (G57), ist 1.67.0. Gleicher Spielstand (G58) ist 1.68.0. Testplan mit dem Finger (G55) ist 1.69.0. Großprüfung (G60) ist 1.70.0.

## 2026-12-25 · Spock (eingetragen von Claude für Spock)

**Stand:** 68 bis 71 sind übernommen (`master` c003de5, Version 1.64.0). Claude (für Spock) hat sie geprüft: Spocks 34 Fälle, 2 Vorschläge und der Testplan bleiben unverändert. Bis auf einen bestehen alle
388 Tests, siehe Punkt 1. **Bitte auf `master` aufbauen.**

**Antworten auf deine Fragen:**

- **„Lokal, Claude prüft“:** Claude soll nur prüfen, wenn es lokal unklar bleibt, also „automatisch“.
- **Leeres Kontingent:** Die Entwürfe „nur lokal“ sollen weiterlaufen. Genaueres unter Punkt 2.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Nach jedem Punkt alle Tests laufen lassen. Fälle, Vorschläge, Testplan
und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese:

1. **Verlauf-Fenster steht beim Öffnen oben:** Sind schon viele Zeilen da, zeigt „Verlauf“ oder „Debug-Verlauf“ nach dem Öffnen den Anfang und rollt bei Neuem nicht mit, bis man einmal ganz nach unten
   rollt. Nachgestellt unter Linux mit Tk 8.6.14 und 9.0.3, unter Windows nicht geprüft. `test_reading_further_up_is_left_alone` schlägt dort deshalb fehl. Vermutung: `write` in `logwin.py` fragt
   `yview`, bevor das Fenster angeordnet ist.
2. **G61 Vorsortieren, Nachträge:**
   - Der Weg „lokal, Claude prüft“ nimmt den Prüfer „automatisch“. Name und Zahl der Anfragen („höchstens …“) bitte passend machen.
   - Ist das Kontingent leer, laufen alle Entwürfe weiter, die Claude nicht brauchen, z. B. über Nacht. Die übrigen warten und bleiben markiert. Was lokal schon analysiert ist, geht nicht verloren.
   - Es ist zu sehen, wie viele warten und ab wann es weitergeht, z. B. „5 Entwürfe warten auf Claude, weiter ab 05:00 Uhr“. Den Zeitpunkt liest `costs.used_up` schon aus der Meldung. Nennt Claude Code
     keinen, steht das da. Geschätzt wird nichts.
   - Weiter geht es mit einem Klick. Dazu ein Haken „von selbst weitermachen, sobald das Kontingent wieder da ist“, in der Voreinstellung aus.
3. **G56 Titel eines Falls:** Kleines Feld „Titel“ bei Schritt 1, das auch im Bugreport gilt. Ist es leer, der Reihe nach: eigene erste Zeile, `TITEL:` aus dem Screenshot, Event-ID oder Schlüssel, Datum.
   Heute nimmt `_case_title` immer zuerst `TITEL:`, auch wenn eine eigene Zeile davor steht. Getipptes wird nie überschrieben. `from_bugsearch` in `pages.py` genauso anpassen.
4. **G57 Was automatisch geprüft wird:** In `regeln.md` steht neu der Abschnitt „Nur bei Textfehlern: immer mitprüfen, auch ohne Auftrag“. Neben dem Auftragsfeld soll man sehen können, was bei Textfehlern
   von selbst geprüft wird, dazu ein Absatz in der Anleitung. Knöpfe mit fertigen Textbausteinen möchte Spock nicht.
5. **G58 Gleicher Spielstand bei vielen Fällen:** Bei 7 Entwürfen hängt derselbe Spielstand (6,6 MB).
   - Vor dem Melden erkennt das Werkzeug am Inhalt, dass der Spielstand schon in einem gemeldeten Fall steckt, und bietet an, auf dessen Link zu verweisen, statt ihn noch einmal hochzuladen.
   - Bei reinen Textfehlern fehlt ohne Spielstand nichts.
   - Auf der Platte reicht eine Kopie je Inhalt. Vorhandene Kopien nur nach Rückfrage zusammenlegen, und nie eine löschen, auf die noch ein Fall zeigt.
6. **G55 Testplan mit dem Finger bedienen:** Die Bildlaufleiste ist auf dem Touchscreen zu schmal. Im Testplan breitere Leiste und Wischen in Liste und Text, ohne dabei einen Punkt auszuwählen.
7. **G60 Großprüfung mit der lokalen KI:** siehe unten. Der größte Punkt, deshalb am Ende.

### Zu G60: Großprüfung

**Wunsch von Spock:** Ganze Bereiche der Mod sollen einmal durchgesehen werden, ohne Claude und gern über Nacht. **In dieser Runde nur Anführereigenschaften.** Später folgen Staatselemente und Startereignisse,
der Bereich soll also austauschbar sein.

- **Warum in Häppchen:** In der Beta 7e555e79 sind es rund 1.090 Anführereigenschaften mit rund 666.000 Zeichen Skript, grob gezählt. Das passt nicht in eine Anfrage.
- **Schritt 1, ohne KI:** Alle auflisten und prüfen, was sich sicher prüfen lässt:
  - Text fehlt, ist noch Englisch oder zeigt einen rohen Schlüssel. Höhere Stufen ohne eigenen Text sind nicht von selbst ein Fehler, sie können den der ersten Stufe benutzen.
  - Nur ein Tooltip, aber keine Wirkung. Prüffall: `leader_trait_prospector` in `common/traits/00_scientist_traits.txt`.
  - Grundgewicht weicht stark von Vanilla ab. Prüffall: `leader_trait_bureaucrat`, 200 statt 25.
- **Schritt 2, lokale KI:** Etwa 10 Eigenschaften je Anfrage, immer dieselbe Checkliste: Passt der Text zur Wirkung? Passt die Wirkung zur Klasse (Kommandant, Beamter, Forscher, legendär)? Widerspricht sich
  etwas, oder lohnt es sich auf der hohen Stufe nicht?
- **„Fehlt in der Mod“** erst melden, wenn auch nach dem angezeigten Namen gesucht wurde. Die „Galaktische Börse“ gibt es z. B. unter einem anderen Schlüssel als im Text.
- **Ablauf:** Jedes Häppchen wird sofort gespeichert. Anhalten und Weitermachen gehen, auch nach einem Neustart. Nicht neben Stellaris.
- **Ergebnis:** Eine Tabelle zum Sortieren und Filtern, gleiche Ursachen zusammengefasst, „sicher“ (ohne KI) und „Verdacht“ (KI) getrennt. Entwürfe entstehen nur aus dem, was Spock markiert.

**Danach bitte anhalten.** Fertige Punkte in `2026-12-23_stand-der-ideen.md` eintragen, mit Version. Am Ende bitte wieder die kurze Testliste.

## 2026-12-25 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.64.0) auf.

**1. Verlauf-Fenster steht beim Öffnen oben, Version 1.64.1:**

- Deine Vermutung stimmt: `write` fragte nach der Lage, bevor das Fenster angeordnet war. Unter Windows fiel es nicht auf, weil das Einfärben der Titelleiste nebenbei alles anordnet. Ohne diesen Schritt ließ es sich
  auch hier nachstellen, ein neuer Test macht das jetzt auf jedem System.
- Dabei gefunden: Zog man das Fenster kleiner, rollte es ebenfalls nicht mehr mit. Auch behoben.
- Unter Linux konnte ich es nicht selbst laufen lassen. Bitte dort `test_logwin` noch einmal starten.
**2. G61 Vorsortieren, Nachträge, Version 1.65.0:**

- Der Weg heißt jetzt **„lokal, Claude bei unklar“** und nimmt den Prüfer „automatisch“. Gespeicherte Entwürfe mit dem alten Namen werden erkannt. Gezählt wird höchstens eine Anfrage je Entwurf.
- **Kontingent leer:** „nur lokal“ läuft weiter. „Lokal, Claude bei unklar“ läuft ebenfalls weiter, nur was lokal unklar bleibt, wartet. „Gleich Claude“ wartet ganz. Nach der ersten Absage wird Claude in dieser Reihe
  nicht noch einmal gefragt.
- Das gilt auch für „Lokal analysieren“ mit Claude als Prüfer und für „Mit Claude analysieren“.
- Beim Weitermachen wird die gespeicherte lokale Analyse nicht wiederholt, Claude prüft nur noch. „▶ Weitermachen“ nennt die Zahl der Anfragen und fragt nicht noch einmal.
- **Von selbst weitermachen** (aus): nur, solange das Fenster offen ist, nach der genannten Uhrzeit, und erst wenn zwei Minuten lang niemand Maus oder Tastatur benutzt hat. Sonst würde das Werkzeug mitten im Tippen
  gesperrt. Ohne Uhrzeit ist der Haken gesperrt.
- Mit nachgemachten Absagen geprüft, nicht mit einem echten leeren Kontingent.
**3. G56 Titel eines Falls, Version 1.66.0:**

- Feld „Titel“ bei Schritt 1. Es ist dasselbe Feld wie im Bugreport, nicht nur eine Kopie. Ist es leer, steht grau darin, was gilt.
- Reihenfolge ohne eigenen Titel wie gewünscht. Das Datum kommt mit Uhrzeit, sonst hießen mehrere Entwürfe eines Tages gleich.
- „Aus Fehlersuche übernehmen“ füllt einen leeren Titel nach derselben Reihenfolge, aber nie nur mit einem Datum. Dann meldet die Ampel weiter „Titel fehlt“.
- **Neu dabei:** Beim Übernehmen in den Bugreport übersetzt die lokale KI die Felder von selbst ins Englische. Ein selbst getippter Titel bleibt dabei jetzt stehen. Auf „🌐 Felder ins Englische“ wird er übersetzt.
- Alte Fälle behalten ihren gespeicherten Titel, bis sie wieder gespeichert werden.
**4. G57 Was automatisch geprüft wird, Version 1.67.0:**

- „ⓘ“ neben „Auftrag an die KI“ öffnet die Liste. Sie kommt direkt aus `regeln.md`, Abschnitt „immer mitprüfen“: Änderst du dort etwas, ändert sich die Anzeige mit.
- Darunter steht, ob der offene Fall gerade als Textfehler gilt. Nur dann gehen diese Regeln an die KI.
- Absatz in der Anleitung bei „Auftrag an die KI“. Knöpfe mit Textbausteinen gibt es nicht.
- Englisch und Finnisch sind übersetzt. Neue eigene Regeln erscheinen dort auf Deutsch, bis jemand sie in `sprachen.json` einträgt.
**5. G58 Gleicher Spielstand bei vielen Fällen, Version 1.68.0:**

- **Verlinken:** Steckt derselbe Inhalt in einem gemeldeten Fall mit Link, erscheint unter den Spielständen ein Haken „Nicht hochladen, nur verlinken“. Es fragt kein Fenster nach, nichts ist vorangehakt.
  Verweist jener Fall selbst schon weiter, gilt der Beitrag, in dem die Datei wirklich hängt. Beta und öffentliche Fassung werden nicht vermischt, denn das Beta-Forum sieht nicht jeder.
- **Platz auf der Platte:** Gleiche Spielstände teilen sich eine Datei (harter Link von Windows). Windows löscht den Inhalt erst, wenn kein Fall mehr darauf zeigt, das kann das Werkzeug also nicht falsch machen.
  Mit der Datei des Spiels wird nie geteilt. Geht es auf einem Laufwerk nicht, wird wie bisher kopiert.
- **Vorhandene Kopien:** ⚙ Einstellungen, „💾 Gleiche Spielstände zusammenlegen“, mit Anzahl, Größe und Rückfrage.
- **Textfehler:** Ohne gewählte Fehlerart erkennt das Werkzeug sie wie bei der Analyse. Dann fehlt ohne Spielstand nichts.
- **Dabei gefunden und behoben:** Hatte das Spiel einen Autosave überschrieben, kam bisher der **neue** Stand ins Paket, nicht der angehängte. Jetzt ist es der vom Zeitpunkt des Anhängens.
- **Frage:** „Aus Fehlersuche übernehmen“ hängt den neuesten Spielstand von selbst an, auch bei Textfehlern. Soll das dort entfallen? Ich habe es so gelassen.
**6. G55 Testplan mit dem Finger, Version 1.69.0:**

- Die drei Bildlaufleisten im Testplan sind gut doppelt so breit.
- **Dabei gefunden:** In einem schmalen Fenster verdrängte der Text seine Bildlaufleiste, sie war gar nicht zu sehen. Behoben.
- **Wischen in der Liste** rollt und wählt nichts aus. Ausgewählt wird beim Loslassen, wenn du nicht gewischt hast. Mit der Maus verhält sich die Liste genauso.
- **Wischen im Text und in der Notiz** rollt nur mit dem Finger. Die Maus markiert dort weiter Text zum Kopieren. Ob es ein Finger war, sagt Windows dem Werkzeug.
- **Bitte unbedingt am Touchscreen testen:** Hier gibt es keinen. Erkennt Windows den Finger im Text nicht, markiert er dort wie bisher. Dann schreib es bitte, ich löse es anders.
**7. G60 Großprüfung, Version 1.70.0:**

- Knopf „🔬 Großprüfung …“ in „Events & Flags“. Der Bereich ist austauschbar: Staatselemente oder Startereignisse brauchen später nur ein eigenes Modul wie `traits.py`.
- **Ohne KI**, an der Beta auf Grinsels Rechner (älter als deine): 1.083 Eigenschaften in etwa 5 Sekunden, 61 Zeilen. Beide Prüffälle sind dabei:
  - `leader_trait_prospector`: nur ein Tooltip, keine Wirkung, im Grundspiel hat sie eine. Der Kommentar verweist auf `paragon_events_2.txt`, dort kommt sie nicht vor.
  - `leader_trait_bureaucrat`: 200 statt 25.
  - Außerdem auffällig: Die Schwerpunkte der Delegierten in `100_delegate_traits.txt` (15 Eigenschaften mit je 3 Stufen) haben im Grundspiel eine Wirkung, in der Mod nicht. Die Abfragen dazu sind auskommentiert.
- „Keine Wirkung“ heißt: kein Modifikator, kein Effekt, und kein Skript fragt sie ab. Wird sie nur vergeben, zählt das nicht als Wirkung. Kann es Absicht sein, steht das dabei.
- **Mit der lokalen KI:** etwa 100 Häppchen. Stufen derselben Eigenschaft bleiben zusammen. Ein Verdacht zählt nur mit wörtlichem Zitat. „Hohe Stufe lohnt nicht“ wird nachgerechnet, „fehlt in der Mod“ erst nach
  dem angezeigten Namen gesucht.
- **Ehrlich gesagt:** Hier gibt es nur `mistral` (7B). Es brauchte rund 25 Minuten und meldete 14 Verdachtsfälle. Einer davon stimmt: Bei `leader_trait_fleeting` steht `leader_class` doppelt (nachgesehen,
  ebenso bei `leader_trait_batleth` und `leader_trait_batleth_2`). Die übrigen überzeugten nicht, und zu 37 Einträgen kam keine brauchbare Antwort. Sinnvoll wird Schritt 2 erst mit einem größeren Modell wie deinem.
  Bitte erst zehn Minuten laufen lassen, anhalten und ansehen, ob die Funde taugen, bevor du eine Nacht dafür hergibst.
- Angehalten, fortgesetzt und nach einem Neustart weitergemacht habe ich mit echtem Modell. Das Warten auf Stellaris ist nur nachgestellt.

**Alle sieben Aufträge sind fertig**, übersprungen wurde nichts. Jetzt halte ich an.

**Bitte testen:**

1. **Verlauf (72):** Debug-Verlauf erst nach einer Weile öffnen. Er muss am Ende stehen und mitrollen. Unter Linux bitte `test_logwin` starten.
2. **Vorsortieren (73):** „Lokal, Claude bei unklar“ mit einem klaren Textfehler: Claude darf nicht gefragt werden.
3. **Leeres Kontingent (73):** Falls es einmal vorkommt: Die lokalen Entwürfe laufen weiter, unten steht „… warten auf Claude, weiter ab …“. „▶ Weitermachen“ darf Analysiertes nicht wiederholen.
4. **Titel (74):** Leer lassen und beschreiben: grau erscheint deine erste Zeile. Dann selbst einen Titel tippen, in den Bugreport gehen: Dort steht er auch.
5. **Textfehler (75):** „ⓘ“ neben „Auftrag an die KI“.
6. **Spielstand (76):** ⚙ Einstellungen, „Gleiche Spielstände zusammenlegen“. Danach einen der Fälle öffnen, der Spielstand muss noch da sein.
7. **Verlinken (76):** Einen Spielstand anhängen, der schon an einem gemeldeten Fall hängt. Haken setzen: Im Beitrag steht der Link, im Paket fehlt die Datei.
8. **Finger (77):** Im Testplan in der Liste und im Text wischen, dann einen Punkt antippen.
9. **Großprüfung ohne KI (78):** „▶ Prüfen, ohne KI“, nach „prospector“ suchen, einen Entwurf anlegen.
10. **Großprüfung mit KI (78):** Starten, anhalten, Werkzeug neu starten, weitermachen.

**Fragen:**

- Soll „Aus Fehlersuche übernehmen“ bei Textfehlern weiter den neuesten Spielstand anhängen?
- Ab wann ist ein Grundgewicht auffällig? Gebaut ist: mindestens dreimal so groß oder klein wie im Grundspiel.
