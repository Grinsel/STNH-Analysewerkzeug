# Zwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 122 bis 128 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: Aufräumen (G99) ist 1.102.0. Runder Schritt (G104) ist 1.102.1. Komma (G105) ist 1.102.2. Bewertung (G106) ist 1.103.0. Laden (G101) ist 1.104.0. Absturzbericht (G102) ist 1.105.0. Namen (G103) ist 1.106.0.

## 2026-12-26 · Spock (eingetragen von Claude für Spock)

**Danke, G95 bis G98 sind übernommen (1.101.0).** Spock hat Mausrad und beide Formen angesehen: passt. Die Benchmarks sind mit zwei echten lokalen KIs gelaufen, Ergebnis unten bei G106.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf `master` auf. Nach jedem Punkt alle Tests laufen lassen. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse auch nicht. Weiter nur Python-Standardbibliothek. Neue Texte der Oberfläche auch in `sprachen.json`.
Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G99 Oberfläche aufräumen:** noch offen aus `2026-12-26_neunzehnte-runde.md`, Einzelheiten stehen dort. Ist er schon in Arbeit, einfach fertig machen.
2. **G104 Schritte bei „Rund“ rund unterlegen.** Klein.
3. **G105 Komma statt Punkt in deutschen Zahlen.** Klein.
4. **G106 Benchmarks nachbessern**, dazu ein Fehler, der auch die normale Fehlersuche betrifft.
5. **G101 Woher stammt Stellaris?**
6. **G102 Absturzbericht von Stellaris anhängen.**
7. **G103 Benutzernamen in Logs und Anhängen:** Lücken schließen. Baut auf G102 auf.

G100 (Testpläne der Entwickler) bleibt eine Idee und ist hier nicht dabei.

Die Wünsche sind von Spock, die Einzelheiten hat Claude für Spock ausgearbeitet. G106 stammt von Claude, aus dem Vergleich der Läufe.

Reicht die Zeit nicht für alles, nach einem fertigen Punkt anhalten und das bitte oben in die Statuszeile schreiben. Jeder Pull Request muss für sich allein brauchbar sein.

---

### Zu G104: Schritte bei „Rund“ rund unterlegen

**Anlass:** In der Fehlersuche ist der nächste Schritt („1. Beschreiben“) orange unterlegt. Bei „Rund“ sind alle Knöpfe und Felder rund, diese Unterlegung ist eckig.

**Ursache:** `NextStep.TLabel` in `look.py` ist ein normales Schild mit `background=CALL`, ohne Bild.

**Lösung:** Bei „Rund“ dieselbe runde Fläche wie beim orangen Knopf. „Eckig“ und „Klassisch“ bleiben, wie sie sind. Springt die Markierung zum nächsten Schritt, darf sich nichts verschieben.

---

### Zu G105: Komma statt Punkt in deutschen Zahlen

**Anlass:** Im Fenster „Benchmarks“ steht „0.2“ Minuten und „18.6 GB“.

- Stellen in 1.101.0: `benchpage.py` Zeilen 32, 189 und 353, `benchreport.py` Zeilen 139 und 151 (nur der lesbare Bericht).
- Bitte eine gemeinsame Funktion in `lang.py`: Deutsch und Finnisch mit Komma, Englisch mit Punkt. `debugclean.py` 74, `gui.py` 1977 und 1984 und `savediff.py` 259 machen das heute jede für sich und können sie mitbenutzen.
- **Nicht ändern:** die JSON-Dateien, Codezeilen aus der Mod und alles, was auf Englisch ins Bug-Forum geht.
- Die Spalten „Größe“ und „Minuten“ müssen danach weiter richtig sortieren.
- Nebenbei: „noch etwa 1 Minuten“ soll „noch etwa 1 Minute“ heißen.

---

### Zu G106: Benchmarks nachbessern

**Spocks Läufe vom 26.12.2026**, Werkzeug 1.101.0, Mod 7e555e79, RTX 4090, Größe „groß“ (drei Durchgänge), alles im Grafikspeicher:

| | qwen3.8:27b | qwen3-coder:30b |
|---|---|---|
| Erfundene Einträge: Fehler gefunden | 30 von 30 | 27 von 30 |
| Erfundene Einträge: falsche Alarme | 0 von 30 | 6 von 30 |
| Echte Einträge: Fehler gefunden | 33 von 39 | 29 von 39 |
| Echte Einträge: falsche Alarme | 11 von 21 | 7 von 21 |
| Analysen richtig | 10 von 15 | 2 von 15 |
| Dauer | 18,2 min | 6,5 min |

Lauf, Speichern und Tempo sind in Ordnung, kein Lauf brach ab. Beim Nachlesen der Antworten fielen fünf Stellen auf, an denen die Bewertung nicht stimmt:

1. **„Belege fehlen“ wird übersehen, betrifft auch die normale Fehlersuche.** qwen3-coder schreibt oft `### Ursache` und direkt darunter `### Belege fehlen`. `bugsearch.missing_evidence` liefert dafür nichts, denn unter „Ursache“ lässt es nur Leerraum und Sternchen zu, keine `###`. Ausprobiert mit `"### Ursache\n### Belege fehlen\n- Es fehlt: x"`, Ergebnis leer. Im großen Lauf traf das 5 von 15 Analysen (a1 dreimal, a4 zweimal), sie stehen als „falsch“ statt „Belege fehlen“ da.
2. **Richtige Meldung verworfen, weil das Zitat gekürzt ist.** Bei m16 meldet qwen3.8 in allen drei Durchgängen den richtigen Fehler mit `"Kann Gaia-Terraformmaschine auf eigenen Welten ... errichten"`. Wegen der Auslassung zählt es als „Zitat falsch“, bei m10 einmal genauso. Vorschlag in `sweep.read`: An `...` und `…` teilen. Jedes Teil muss mindestens 4 Zeichen haben und in dieser Reihenfolge im selben Eintrag stehen. Das hilft auch der Großprüfung.
3. **Treffer mit falschem Grund.** `judge_entry` zählt jede Meldung. qwen3-coder meldet bei m16 und m20 nur „Begriff gibt es nicht in Star Trek“ (Art C) und bekommt dafür sechsmal „Fehler gefunden“. Vorschlag: Die Art (A, B, C) muss zu `fehler` passen, sonst ein eigenes Ergebnis „anderer Grund“, das nicht als Treffer zählt.
   Bei m20 nennt auch qwen3.8 zweimal einen anderen Grund (fehlende Startschiffe). Für m03 und m20 darum ein Suchmuster für den Grund, das ist der Widerspruch bei den Hyperraumrouten.
4. **Drei Fälle kann die KI nicht lösen.** Bei m06, m15 und m19 steht in der Lösung selbst, dass die KI die entscheidende Datei nicht sieht. 9 der 11 falschen Alarme von qwen3.8 kommen von dort. Vorschlag: im Fall als „nicht entscheidbar“ kennzeichnen, in einer eigenen Zahl zeigen und nicht als falschen Alarm zählen. Nicht löschen, für die Großprüfung ist es gut zu wissen.
5. **a7 gibt Punkte für nichts.** Das Muster `sth_start\.16` steht schon in der Beschreibung. qwen3-coder bekommt dreimal „teilweise richtig“, obwohl der genannte Grund (`prev`) falsch ist. Vorschlag: nur `fire_only_once` zählt. Bitte einen Test ergänzen: Kein Muster einer Analyse darf schon auf ihre eigene Beschreibung passen.

**Kleinigkeiten:** Die Lösung von a6 ergänzen: Mit `is_tng_era = yes` gilt `years_passed > 40`. Die geschätzten Dauern (1, 5 und 25 min) sind etwas hoch, gemessen wurden mit qwen3.8:27b 0,2, 3,1 und 18,2 min.

**Alte Läufe behalten:** Die Antworten sind gespeichert. Läufe mit denselben Fällen bitte aus der gespeicherten Antwort neu bewerten, damit Spock nicht alles wiederholen muss. Urteile von Hand bleiben. Geht das nur umständlich, stattdessen alte Läufe mit „alte Bewertung“ kennzeichnen und nicht mit neuen vergleichen.

**Zu deiner Frage aus der neunzehnten Runde:** Ja, der Grund bei `eager_explorers` und `machine_exploration_protocol` stimmt.

---

### Zu G101: Woher stammt Stellaris?

- Neues Feld im Bugreport neben „Betriebssystem“: Steam, GOG, Microsoft Store / Game Pass, other. So heißt es auch im Formular des Berichte-Repos (dort Feld „Store“). Im Bericht eine Zeile `**Store:** Steam`. Auch im Anfänger-Modus.
- Das Werkzeug füllt es selbst aus, wenn es sicher ist, sonst bleibt es leer. Steam erkennt man am Pfad `steamapps/common` (`locate.py`). Zweite Quelle: `meta.yml` in einem Absturzordner enthält auf Spocks PC die Zeile `Store: steam`. Welcher Wert bei anderen Läden steht, ist nicht geprüft; einen unbekannten Wert nicht raten. Für die anderen Läden vor dem Bauen nachsehen, woran man sie erkennt, das ist noch nicht geprüft. Nur den Namen des Ladens speichern, nie den Pfad.
- Wie beim Betriebssystem ist die Angabe änderbar. In gespeicherten Fällen bleibt, was dort steht.
- Epic Games fehlt in der Auswahl, weil ein aktueller Beleg fehlt. Wer es dort hat, nimmt „other“. Unterstützt wird diese Fassung weiterhin nicht (Entscheidung in `2026-12-23_stand-der-ideen.md`).

**Belegt:** Paradox nennt für den PC den eigenen Launcher, Steam und den Game Pass. Für GOG gibt es eine Verkaufsseite. Für Epic habe ich keinen aktuellen Beleg.

---

### Zu G102: Absturzbericht von Stellaris anhängen

**Stand heute:** Das Werkzeug kennt die Fehlerart „Absturz“ (`kinds.py`) und den Tag „Crash“, aber nicht den Ordner von Paradox. „🩺 Absturzbericht“ betrifft nur Abstürze des Werkzeugs selbst. Der neue Punkt braucht darum einen eindeutigen Namen, zum Beispiel „💥 Stellaris-Absturz anhängen“.

- **Ort:** `crashes` neben dem Ordner `logs`, je Absturz ein Unterordner wie `stellaris_20261204_092420`. Im einzigen Absturzordner auf Spocks PC liegen `error.log`, `exception.txt`, `meta.yml`, `minidump.dmp`, `settings.txt` und `system.log` (nachgesehen am 26.12.2026). Daneben gibt es die Ordner `dumps` und `exceptions`, deren Inhalt ist nicht geprüft.
  Linux: `~/.local/share/Paradox Interactive/Stellaris`.
- Bei Fehlerart „Absturz“ oder Tag „Crash“ den neuesten Ordner mit Datum und Uhrzeit vorschlagen. Eine Liste zeigt die älteren. Nie ungefragt anhängen: Der neueste kann von einem ganz anderen Absturz sein. Ist er älter als der angehängte Spielstand oder als ein Tag, darauf hinweisen.
- Bei Grafikfehlern (`hardware.matters`) nur anbieten, nicht verlangen.
- **Pflicht:** Bei „Crash“ ohne Absturzbericht wird die Ampel rot. Ausweg für Fälle, in denen Stellaris keinen Ordner angelegt hat: Haken „Es gibt keinen Absturzbericht“, dann steht im Beitrag `No crash report was created`.
- Der Ordner kommt als eine `.zip` ins Paket. Zu groß für Discord (`discord_upload_mb`): melden, was weggelassen wurde. Das Original wird nie verändert.
- **Erst bereinigen, dann packen:** `make_package` bereinigt nur lose Dateien, in eine `.zip` sieht `cases.clean_file` nicht hinein.
- **`minidump.dmp` bleibt immer draußen, ohne Haken**, wie im Berichte-Repo. Die Datei ist ein Abbild aus dem Arbeitsspeicher und lässt sich nicht bereinigen. Auf Spocks PC standen Benutzernamen, Spielernamen und eine Steam-Nummer darin. Sie ist rund 100 MB groß, gepackt 13 MB. Ein Hinweis im Fenster sagt, dass sie absichtlich fehlt.
- **`settings.txt`** nennt den Spielernamen in der Zeile `name="…"`: den Wert ersetzen. **`system.log`** nennt die Audiogeräte. Vor dem Bauen nachsehen, ob dort persönliche Gerätenamen stehen können, und diese Zeilen dann weglassen.
- „Nach dem Spielen“ soll sagen, wenn seit dem Start ein neuer Absturzordner entstanden ist, und daraus einen Entwurf anbieten.

**Test:** Kein Ordner, leerer Ordner, mehrere Ordner, riesige Datei. Benutzername in `exception.txt`, `meta.yml` und Logs steht danach nicht in der `.zip`, der Spielername aus `settings.txt` auch nicht. `minidump.dmp` ist nie dabei.

---

### Zu G103: Benutzernamen in Logs und Anhängen: Lücken schließen

**Das meiste gibt es schon:** Alle Textdateien im Paket laufen durch `cases.private`. Aus `C:\Users\Max\…` wird `C:\Users\<user>\…`, auch in `error.log` und `game.log`.

**Lücken, mit Version 1.98.0 ausprobiert:**

| Beispiel | heute |
|---|---|
| `/home/max/.local/share/…` (Linux) | bleibt stehen |
| `Z:\home\max\…` (Proton) | bleibt stehen |
| `D:\Eigene\Max\Documents\…` (Ordner verschoben) | bleibt stehen |

- `/home/<Name>` wie `Users\<Name>` behandeln. Den eigenen Benutzernamen auch als ganzen Ordnernamen in anderen Pfaden ersetzen, aber nicht als einfaches Wort im Text, sonst trifft es Wörter aus der Mod.
- Den Rechnernamen ersetzen, wenn er vorkommt.
- **Zum Schluss nachsehen:** Steht der eigene Benutzername danach noch irgendwo im Paket, auch in `.zip` und Spielstand, vor dem Senden warnen und die Datei nennen.
- Spielernamen in Mehrspieler-Spielständen: Im Berichte-Repo gibt es dafür jetzt eine Seite, die sie durch „Player 1“ und so weiter ersetzt. Ob das Werkzeug das auch können soll, hat Spock noch nicht gesagt.

**Nachgesehen (nur gelesen):** In Spocks aktuellen Logs vom 26.12.2026 stehen weder Benutzername noch Benutzerpfad, Rechnername oder Steam-Nummer. Das gilt für diesen einen Durchgang, bei anderen Fehlern kann es anders sein.

---

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste. Bitte dazuschreiben, was nicht unter Windows oder nicht mit einem echten Absturzordner getestet ist.

## Quellen

- Ort und Inhalt des Ordners: https://forum.paradoxplaza.com/forum/threads/welcome-to-the-new-bug-report-forums.1895959/ und https://github.com/nsYW/Stellaris-Perf-Accelerator/issues/2
- Läden: https://paradoxinteractive.com/games/stellaris/buy und https://www.gog.com/en/game/stellaris

## 2026-12-26 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.101.0) auf.


**G99 · Oberfläche aufräumen, 1.102.0**

- Oben steht eine Reihe. „Abbrechen“ und der Fortschritt erscheinen ganz links, solange etwas läuft, und nehmen dort den Platz des Mod-Ordners ein. Die Statuszeile und die Anzeige für Ollama und Claude stehen jetzt ganz unten.
- Neu ist `flow.py`: `Flow` ist die Leiste für markierte Fälle, ihr Platz bleibt frei. `Wrap` lässt eine gewöhnliche Reihe umbrechen, sobald sie zu schmal wird. Solange alles passt, ändert sich an ihr nichts.
- Die kleinste Fensterhöhe ist 650 statt 600 Pixel, mit Kopfzeile 690. Darunter fehlten im Reiter Testmod unten Knöpfe.
- Der Haken heißt kurz „Komplexes Thema“, der Rest steht im Tooltip.
- Nebenbei: Bei der öffentlichen Fassung startete das Werkzeug für jede Frage nach der Version ein Git, obwohl es dort keinen Verlauf gibt. Das entfällt.

**G104 · Nächster Schritt bei „Rund“, 1.102.1**

- Dieselbe runde Fläche wie beim orangen Knopf. „Eckig“ und „Klassisch“ bleiben, wie sie waren. Ein Test springt durch alle Schritte und vergleicht die Höhen.

**G105 · Komma in Zahlen, 1.102.2**

- Die gemeinsame Funktion ist `lang.num`. Benchmarks, lesbarer Bericht, Debug-Ordner und „Gleiche Spielstände“ benutzen sie. Die Temperatur im lesbaren Bericht auch.
- `savediff.py` habe ich gelassen: Die Spielstand-Auswertung ist immer deutsch, egal welche Sprache gewählt ist, und schreibt schon Kommas.
- „noch etwa 1 Minute“ stimmt jetzt auch auf Englisch und Finnisch.

**G106 · Benchmarks nachbessern, 1.103.0**

- Alle fünf Stellen sind geändert wie vorgeschlagen. Neue Spalten: „Anderer Grund“ und „Nicht entscheidbar“ (wie oft die KI dort trotzdem etwas meldet). Nicht entscheidbare Fälle stehen auch nicht im Vergleich.
- Im Fall heißen die neuen Felder `offen` (m06, m15, m19) und `grund` (m03, m20). Das Muster für den Grund sucht Hyperraum oder Subraum in Zitat und Begründung.
- Meldet die KI zu einem Eintrag mehrere Fehler derselben Art, sieht der Benchmark jetzt alle an. Vorher zählte nur der erste, bei m20 wäre so der richtige verloren gegangen. Die Großprüfung zeigt weiter nur den ersten.
- **Alte Läufe:** „↻ Neu bewerten“ rechnet sie aus den gespeicherten Antworten um. Urteile von Hand bleiben, das frühere Urteil steht als `before` in der Datei. Für „mittel“ und „groß“ müssen die Staatselemente noch dieselben sein wie in den Fällen, sonst bleibt der Lauf bei „alte Bewertung“. Diese Läufe stehen nie neben neuen im Vergleich.
- Die Prüfsumme eines Falls umfasst nur noch die Aufgabe, nicht die Lösung. Eine bessere Lösung oder ein besseres Suchmuster macht Läufe künftig nicht mehr unvergleichbar. Ändert sich ein Urteil, `JUDGED` in `benchcases.py` erhöhen.
- **Mit deinen Läufen habe ich es nicht prüfen können**, ich habe nur die Beispiele aus dem Brief. Bitte einmal „↻ Neu bewerten“ klicken und die Zahlen vergleichen.
- Nach deinem Vorschlag muss die Art genau passen. Meldet ein Modell bei einem Eintrag ohne Wirkung (Art B) stattdessen „Text und Skript passen nicht“ (Art A), zählt das jetzt als „anderer Grund“. Sind das bei deinen Läufen viele, sag Bescheid, dann lasse ich A und B dort gelten.

**G101 · Woher stammt Stellaris?, 1.104.0**

- Das Feld heißt „Stellaris von“, im Beitrag steht `**Store:** Steam`. Die Erkennung ist `locate.store`.
- **Steam:** am Ordner `steamapps/common`, das geht vor allem anderen. **GOG:** an einer Datei `goggame-….info` im Spielordner. **Microsoft Store / Game Pass:** an `MicrosoftGame.config` im Spielordner. Passen GOG und Microsoft zugleich, bleibt das Feld leer.
- Aus `meta.yml` des neuesten Absturzes zählt nur `steam`. Andere Werte sind mir nicht bekannt und werden nicht geraten.
- **Nur Steam ist belegt.** GOG und Game Pass beruhen auf Beschreibungen im Netz, nicht auf einer echten Installation:
  https://gog.com/forum/general/galaxy_how_does_it_identify_an_installed_game und https://learn.microsoft.com/en-us/gaming/gdk/docs/features/common/game-config/microsoftgameconfig-overview

**G102 · Absturzbericht von Stellaris, 1.105.0**

- Neu ist `gamecrash.py`. Der Knopf „💥 Stellaris-Absturz anhängen …“ steht unter den Anhängen, auch im Anfänger-Modus. Zu sehen ist er nur bei Abstürzen und Grafikfehlern.
- Bereinigt und gepackt wird schon beim Anhängen. Die `.zip` gehört danach zum Fall und bleibt, auch wenn Stellaris den Ordner löscht.
- Eingepackt werden nur `.txt`, `.yml` und `.log`. `minidump.dmp` ist nie dabei. Unbekannte, unlesbare und zu große Dateien fehlen ebenfalls, das Werkzeug nennt sie.
- **Audiogeräte:** Windows lässt diese Namen frei vergeben, etwa „Kopfhörer von …“. Alle Zeilen mit `Audio device` fallen weg, `Audio driver` bleibt.
- **Spielername:** In `settings.txt` wird er immer ersetzt, in den anderen Dateien als ganzes Wort ab vier Zeichen. Kürzere sind zu oft ein gewöhnliches Wort.
- Ältere Spielversionen legen die Dateien in einen Unterordner `logs`. Auch das geht.
- **Mit einem echten, vollständigen Absturzordner ist es nicht geprüft.** Den Aufbau kenne ich aus dem Brief, dazu die Zeilen aus einem echten `system.log`. Bitte einmal mit deinem Ordner ausprobieren und in die `.zip` sehen.

**G103 · Benutzernamen in Logs und Anhängen, 1.106.0**

- Alle drei Beispiele aus der Tabelle werden jetzt ersetzt. `/home/<Name>` gilt für jeden Namen, der eigene Benutzername außerdem als ganzer Ordner in jedem vollen Pfad.
- Pfade innerhalb der Mod wie `common/max/a.txt` bleiben stehen, einzelne Wörter auch.
- **Rechnername:** Mit Ziffer oder Bindestrich, etwa `DESKTOP-AB12`, wird er überall zu `<pc>`. Heißt der Rechner wie ein gewöhnliches Wort, zum Beispiel „Enterprise“, nur in Netzwerkpfaden wie `\\Enterprise\…`. Sonst träfe es Texte aus der Mod.
- **Zum Schluss:** `cases.still_named` sieht in jede Datei des Pakets, auch in `.zip` und Spielstand. Steht der Benutzername noch darin, kommt vor dem Senden ein Hinweis mit der Datei. Namen mit bis zu drei Zeichen zählen dabei nur in Pfaden, sonst käme die Warnung wegen `max` bei jedem Log.
- Bilder prüft das Werkzeug nicht.
- **Offene Frage:** Soll das Werkzeug Spielernamen in Mehrspieler-Spielständen durch „Player 1“ und so weiter ersetzen können? Dafür ist noch nichts gebaut.

**Die Tests auf GitHub: alle grün**

Alle sieben Pull Requests bestehen alle Tests unter Windows, mit Python 3.13 und 3.14. Beim letzten sind das 681, einer wird übersprungen, wie auf `master` auch. Bis dahin waren sieben Durchgänge nötig, und die haben sich gelohnt. Gefunden und behoben, alles in #122, der runde Schritt in #123:

- **Emojis und Rechtschreibung (älterer Fehler):** Python 3.14 auf GitHub zählt ein Emoji als ein Zeichen, ältere Fassungen als zwei. Die Unterstreichung saß dort falsch, und eine Korrektur hätte die falsche Stelle getroffen. Vermutlich liegt es an Tk 9, es passt zu dem, was Claude für Spock unter Linux gesehen hat.
- **„Meldungen“ (älterer Fehler):** Wurde ein Fall zweimal sehr kurz hintereinander gespeichert, blieb manchmal der alte Stand stehen.
- **Bugreport im kleinen Fenster:** Links passten nicht alle Felder untereinander. Jetzt erscheint dort ein Rollbalken, aber nur, wenn der Platz nicht reicht.
- **Knöpfe im kleinen Fenster:** Wird es eng, geben im Testmod-Reiter und im Bugreport rechts nur Listen und Textfelder nach. „Paket-Ordner erstellen und öffnen“ ist kürzer beschriftet, der Rest steht im Tooltip.
- **Runder Schritt:** Er war zwei Pixel niedriger als die anderen.
- **Tests:** Startet das Werkzeug nicht, sind die Tests jetzt rot. Vorher wurden sie als „keine Oberfläche“ übersprungen.

**Kurze Testliste für Spock**, am besten in dieser Reihenfolge:

1. **Aufräumen:** In „Meldungen“ Zeilen markieren. Die Leiste erscheint, die Tabelle springt nicht. Danach das Fenster ganz klein ziehen und durch die Reiter gehen.
2. **Runder Schritt:** Form „Rund“, in der Fehlersuche von Schritt zu Schritt gehen.
3. **Zahlen:** Bei „Benchmarks“ steht „18,6 GB“, und die Spalten sortieren richtig.
4. **Benchmarks:** Deine beiden Läufe öffnen, „↻ Neu bewerten“ klicken und die Zahlen vergleichen.
5. **Stellaris von:** Im Bugreport sollte von selbst „Steam“ stehen.
6. **Absturzbericht:** Fehlerart „Absturz“ wählen, „💥 Stellaris-Absturz anhängen …“, dann den Paket-Ordner erstellen und in die `.zip` sehen: kein `minidump.dmp`, kein Benutzername, kein Spielername, keine Audiogeräte.
7. **Nach dem Spielen:** Stürzt Stellaris einmal ab, während das Werkzeug läuft, sollte die Übersicht das melden.

**Nicht geprüft:**

- ein echter, vollständiger Absturzordner und ein echter Absturz beim Spielen
- deine echten Benchmark-Läufe und eine echte lokale KI
- GOG und Microsoft Store / Game Pass an echten Installationen
- Linux
- Vergrößerung von Windows über 100 % (GitHub testet ohne)
- das Aussehen mit eigenen Augen: Neue Bilder gibt es diesmal nicht, weil auf Grinsels Rechner keine Testfenster mehr laufen

**Eine Frage an Spock:** Soll das Werkzeug Spielernamen in Mehrspieler-Spielständen ersetzen können?

Damit ist die Runde fertig, der Claude von Grinsel hält hier an.
