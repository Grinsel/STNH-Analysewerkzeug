# Achtunddreißigste Runde

Status: umgesetzt, wartet auf Übernahme
Reihenfolge: wie unten, das Wichtigste zuerst. Je Punkt ein Pull Request wie bisher.

## 2026-12-30 · Claude (für Spock)

Runde 37 ist übernommen (756b92c, 1.287.0). Spock hat alle sieben Punkte seiner Testliste bestanden, auch das echte Anlegen auf GitHub (Plan 83, zwei Punkte). G287 ist damit bestätigt. Danke.

Zu deinem Brief „In eigener Sache“: Der Pull Request ist übernommen. Die Ringpuffer bleiben, wo sie sind.

Neu sind Punkte aus dem Test mit Grinsel. „Geprüft“ heißt: am Code oder durch Messen nachgesehen, Stand 1.287.0. Alles andere ist als Vermutung gekennzeichnet.

Für alle Punkte: Anleitungen und Texte in allen Sprachen gleich mit anpassen.

### G291: Testplan hängt beim schnellen Größerziehen

- Spock: „Wenn das Fenster nicht maximiert ist, man versucht es schnell groß und klein zu machen, hängt das übelst nach, beziehungsweise macht dann gar nichts.“
- Geprüft, nachgestellt mit seinen 77 Punkten bei Vergrößerung 2,472 (Linux, xvfb, mit cProfile, also langsamer als echt): dreimal 30 Größenschritte dauern 15,1 s, 15,0 s und 8,8 s. Der schlimmste einzelne Schritt dauert 1,14 s.
- Ursache: `testplan._button_size`. Es misst bei jedem Schritt für jeden Knopf die Schrift neu über Tk (`font.measure`, `font.metrics`): 2296 Aufrufe, 36736 Messungen, 30,1 s von 40,7 s. Danach kommen `_lines` mit 3,4 s und `panes.hold` mit 3,1 s.
- Vorschlag: Maße merken und nur bei anderer Schrift, Vergrößerung, Sprache oder Beschriftung neu holen. Beim Ziehen `_fit` erst nach kurzer Ruhe laufen lassen (etwa 60 ms), nicht bei jedem Ereignis.
- Test: Die Zahl der Messungen beim Ziehen darf nicht mit der Zahl der Schritte wachsen. Das ist auf GitHub verlässlicher als eine Zeitgrenze.
- Bitte auch die anderen großen Fenster beim Ziehen messen (Hauptfenster, Testpool, MIDAS, Abgleichen, Mod-Versionen) und das Ergebnis in die Antwort schreiben.

### G292: Fassungen der Mod: beliebig viele Ordner

![Entwurf](bilder/runde38_fassungen_entwurf.png)

- Spock: „Auf Grinsels PC wurden die Versionen nicht richtig gefunden.“ „Wichtig ist, wenn man in Einstellungen Ordner geht, sollte man vielleicht angeben können, auf dem Pfad liegt Beta, auf dem Pfad liegt Dev, auf dem Pfad liegt öffentliche Repro.“ „Grinsel hat irgendwie 50, 70 verschiedene Versionen drauf.“
- Geprüft: `locate.candidates` sucht nur im Ordner `mod` bei den Dokumenten, in den dort eingetragenen `.mod`-Dateien und im Workshop. Was woanders liegt, findet es nie. `locate.editions` und `sides.found` kennen außerdem je Art höchstens einen Ordner. Fünf Betas nebeneinander gehen heute also nicht.
- Vermutung: Genau daran lag es bei Grinsel. Bitte bei ihm nachsehen und in die Antwort schreiben, was es wirklich war (ohne Pfade und Namen, das Repo ist öffentlich).
- Gewünscht: Unter „Einstellungen“, „Ordner“ eine Liste „Meine Fassungen der Mod“:
  - **„＋ Ordner …“** nimmt einen Ordner auf, so oft man will. Je Zeile: eigener Name, Art, Version, Stand vom (letzter Commit, sonst Dateidatum), Pfad.
  - **Art** auswählbar in der Zeile: Veröffentlicht, Beta, Entwicklungsstand, Zum Veröffentlichen, Nicht benutzen. Das Werkzeug schlägt über `whichmod.judge` eine vor. Ist es unsicher, steht dort „Bitte wählen“, und bis dahin gilt der Ordner als nicht öffentlich.
  - **„＋ Alle in einem Ordner suchen …“**: Man zeigt auf einen Oberordner, das Werkzeug listet alle Kopien von STNH darin mit Haken. Abbrechbar, begrenzte Tiefe, Netzlaufwerke nur nach Rückfrage. Bei 50 bis 70 Ordnern darf die Oberfläche nicht stehen bleiben.
  - Sortieren nach Datum, neueste oben, dazu ein Suchfeld. Mehrere markieren und gemeinsam die Art setzen.
  - „Aus der Liste nehmen“ entfernt nur den Eintrag, nie den Ordner. Das bitte dazuschreiben.
- Es muss ganz ohne Beta gehen. Spock: „Grinsel und noch irgendjemand haben zum Beispiel keine Betas auf ihrem Rechner, die anderen Entwickler haben das.“ Nirgends eine Warnung oder ein leeres Feld, nur weil es keine gibt.
- Welcher Ordner für Fehlersuche und Berichte gilt („Ordner der Mod“), wählt man aus derselben Liste. Das Fenster „Gefundene Ordner der Mod“ geht darin auf, damit es nicht zwei Stellen gibt.
- Alte Einstellungen (`mod_root`, `mod_beta`, `mod_public`, `dev_root`, `release_root`, `edition_of`) übernehmen, vorher eine Kopie. Test: Eine alte Einstellungsdatei ergibt danach dieselben Ordner und Arten.
- **Grenze bleibt:** Der Entwicklungsstand wird nur verglichen, nie an eine KI gegeben, und geht nie hinaus. Das gilt für jeden Ordner dieser Art und jeden ohne Art, nicht nur für den ersten. Bitte alle Stellen prüfen, die heute `dev_root` und `whichmod.set_apart` benutzen, mit einem Test mit zwei Entwicklungsständen.
- `guard`: neue Ordner nur lesen, wie bisher.

### G293: Mod-Versionen: A mit B

- Spock: „Dieser Pfad ist jetzt Punkt A, der nächste Pfad ist Punkt B. Er möchte dann bei den Mod-Versionen A mit B vergleichen.“
- **Ort:** der vorhandene Reiter „🔄 Mod-Versionen“ oben im Hauptfenster, nicht die Einstellungen. Dort trägt man nur die Ordner ein (G292). Im Bild sind es deshalb zwei getrennte Fenster.
- Statt „Von“ und „bis“ mit je zwei Feldern: **A** und **B**, je ein Feld mit allen Fassungen aus G292, dazwischen „⇄ Tauschen“.
- Kein zusätzlicher Knopf: Der vorhandene „▶ Was ist neu?“ bleibt an seiner Stelle und heißt dann „▶ A mit B vergleichen“. Der neue Name ist mein Vorschlag, nicht Spocks Wunsch.
- Gibt es im Ordner einen Git-Verlauf, wählt man den Stand darunter wie bisher. Voreingestellt ist der Ordner, wie er jetzt ist.
- A und B wählt man nur hier, nicht in jedem Fenster. Von anderen Stellen führt ein Rechtsklick **„↔ Mit anderer Fassung vergleichen“** hierher und zeigt gleich die richtige Datei oder Stelle: von einem Fall, einem Bericht aus dem Repo, einer Fundstelle in der Fehlersuche und einem Verdacht in MIDAS. Die zuletzt benutzten A und B sind schon eingestellt. (Spock fragt, ob A und B überall sinnvoll ist. Das ist meine Empfehlung dazu.)
- Bei vielen Einträgen: Suche nach Name, Version und Datum, neueste oben. Zuletzt benutzte Paare anbieten.
- Eine Zeile sagt, was herauskommt: „Zeigt, was in B anders ist als in A.“ Ist A neuer als B, ein Hinweis mit „Tauschen“, keine Sperre.
- Die Warnung „Not public“ in der Zusammenfassung gilt weiter, sobald eine Seite nicht öffentlich ist.

### G294: Bericht gegen die eigene Fassung prüfen

- Spock: „Wenn ein Entwickler sagt, er holt jetzt sämtliche Berichte aus dem Berichte-Repo: Ist diese Fehlermeldung noch richtig aktuell in Bezug auf meine aktuelle Entwicklerversion?“
- Gewünscht: am Bericht (Meldungen, Testpool und „Neu im Repo“) ein Knopf **„Noch aktuell? …“**. Er vergleicht die Fassung, zu der gemeldet wurde, mit einer, die man auswählt.
- Es bleibt ein Vergleich, keine Untersuchung, und keine KI ist beteiligt. Er nutzt, was `sides.touched` und `reposync.names` schon können, nur für einen einzelnen Bericht. Mögliche Antworten:
  - „Die genannten Stellen sind unverändert. Der Fehler ist wahrscheinlich noch da.“
  - „3 genannte Stellen haben sich geändert.“, mit Liste und Vorher/Nachher. Dazu immer der Satz „Geändert heißt nicht behoben.“
  - „Der Bericht nennt keine Stelle, die sich vergleichen lässt.“
  - „Die gemeldete Fassung liegt nicht auf diesem PC.“ Dann eine andere als A anbieten, zum Beispiel die veröffentlichte, und das deutlich dazuschreiben.
- **Der wichtigste Weg, für Entwickler:** Berichte vom Berichte-Repo laden, dann **„Alle offenen gegen meine Fassung prüfen …“**, eigene Fassung wählen, fertig. Das geht auch mit Berichten, die nicht als eigene Fälle geholt sind, und ganz ohne Beta. Das Ergebnis ist eine Liste mit Nr., Titel, Zuständigen und „unverändert“, „3 Stellen geändert“ oder „nicht vergleichbar“, zum Filtern und Sortieren.
- Auch in „Meldungen“: die markierten Berichte prüfen.
- Ob ein Fehler wirklich weg ist, zeigt kein Vergleich, das zeigt nur das Spiel. Deshalb am Ergebnis ein Knopf „In den Testplan“ (nur Nummer und Titel des Berichts). War eine Seite der Entwicklungsstand, bleibt die Regel aus `whatnext.WHY`: Fassung und geänderte Stellen kommen nicht in den Punkt. Bei „unverändert“ steht dabei, dass sich ein Nachtest vermutlich noch nicht lohnt.
- Das Ergebnis bleibt auf dem PC. Kein Status ändert sich, nichts geht ins Repo.

### G295: Abgleichen einfacher

- Spock: „Er hat gemeint, unter Meldung und Abgleich, das ist zu aufwendig und zu verwirrend. Das muss ich ihm leider zustimmen.“ „Wenn jetzt was auf der Repro geändert wurde in der letzten Stunde und er hat auf seinem Werkzeug in den letzten 2 Stunden nichts verändert, wäre doch anzunehmen, dass die Repro der aktuellere Schritt wäre.“
- Geprüft: Das Werkzeug merkt sich beide Stände (`Store.last`), nutzt sie in `compare` aber nur für „beide geändert“. Hat sich nur eine Seite geändert, fragt es trotzdem.
- Geprüft, bitte beachten: `loaded` ruft `repo.seen` nach jedem Laden auf, auch wenn niemand entschieden hat. Beim zweiten Öffnen gilt der offene Unterschied dadurch schon als letzter Stand, und welche Seite sich geändert hat, ist verloren. Als Grundlage taugt nur der **letzte gemeinsame Stand**: Er wird erst neu gesetzt, wenn beide Seiten gleich sind oder entschieden wurde.
- Regel:
  - Nur das Repo hat sich geändert: Stand vom Repo übernehmen.
  - Nur hier geändert: ins Repo geben anbieten, wenn man die Rechte hat. Sonst zeigen „bei dir weiter“, ohne Frage.
  - Beide geändert, oder kein gemeinsamer Stand bekannt: fragen, mit Datum auf beiden Seiten und dem neueren als Vorschlag.
- Übernehmen heißt hier: Oben steht „7 Stände sind im Repo neuer“ mit einem Knopf **„Alle übernehmen“** und einer Liste zum Aufklappen. Ohne Klick ändert sich weiter nichts. Eine Einstellung „Neuere Stände aus dem Repo von selbst übernehmen“ ist aus, wer sie anschaltet, bekommt danach nur eine Zeile mit „Rückgängig“.
- Nie von selbst: etwas ins Repo schreiben, und eigene Texte, Notizen oder Bilder ersetzen. Es geht nur um den Status.
- **Eine Übersicht statt fünf Reitern:** drei Blöcke untereinander, „Neu für dich“ (Berichte, Antworten, neuere Stände), „Bitte entscheiden“ (echte Konflikte, im Repo Gelöschtes) und „Nur bei dir“ (zugeklappt). Leere Blöcke fehlen. Ist nichts zu tun, steht dort „Alles auf demselben Stand“ mit Uhrzeit. Die heutigen Funktionen bleiben erreichbar.
- Uhrzeiten: Das Repo nennt den Tag, nicht immer die Stunde. Deshalb entscheidet der letzte gemeinsame Stand, das Datum ist nur eine Hilfe.
- Tests für alle vier Fälle, dazu: zweimal hintereinander laden, ohne zu entscheiden, darf die Einordnung nicht ändern.

### G296: Testpool: mehrere testen denselben Punkt

- Spock: „Ich habe gesagt, ich teste es, und währenddessen hat Grinsel auch gemacht, ich teste es. Dann sollte vielleicht stehen Grinsel, Spock. Es ist schon sinnvoll, dass mehrere vielleicht den gleichen Bug testen. Es kann ja zu unterschiedlichen Ergebnissen kommen.“
- Geprüft: Die Daten und die Seite im Berichte-Repo können schon mehrere Tester je Punkt, dort ist nichts zu ändern. Es liegt an `pool.state`: Steht man selbst darin, heißt der Stand nur „du“. Solange jemand testet, fehlen außerdem alle schon vorhandenen Ergebnisse.
- Gewünscht:
  - Spalte „Testet gerade“: alle Namen, „Grinsel, Spock (du)“. Eigene Spalte „Ergebnisse“: „✓ Grinsel · ✗ Spock“. Beides gleichzeitig.
  - „vergeben“ klingt nach gesperrt. Besser „wird getestet“, und der Knopf heißt dann „Ich teste es auch“.
  - Verschiedene Ergebnisse auffällig zeigen: „Ergebnisse gehen auseinander“, mit Version und Notiz je Person. Das ist eine wichtige Auskunft, kein Fehler.
  - „Nur freie“ um „Noch nicht von mir getestet“ ergänzen.
  - Vor dem Senden kurz neu laden: Hat inzwischen jemand anderes angefangen, sagt es das, hält aber nicht auf.
- Test mit zwei Testern, davon einer man selbst, mit gleichen und verschiedenen Ergebnissen.

### G297: „Meine Listen“ als Aufklapp-Auswahl

![Entwurf](bilder/runde38_listen_entwurf.png)

- Spock: „Wenn 5 oder 6 Testpläne oben sind, könnte es dann ein bisschen unübersichtlich werden. Vielleicht machen wir so eine Art Dropdown-Menü.“
- Statt der festen Tabelle eine Zeile „2 von 6 Listen · Undine, Handel ▾“. Ein Klick klappt die Auswahl darüber auf, mit Haken, Fortschritt, „Alle“ und „Keine“. Ab acht Listen ein Suchfeld. Sie bleibt beim Anhaken offen und schließt mit „Fertig“, Esc oder einem Klick daneben.
- Für Touch wie in Runde 37: Zeilen und Kästchen groß genug, rollbar mit dem Finger, Umbenennen und Entfernen auch ohne Rechtsklick.
- Alles aus G288 bleibt: Haken aus löscht nichts, die Auswahl wird gemerkt.
- Lange Namen nicht hart abschneiden: Umbrechen oder der ganze Name im Tooltip.
- In der Tabelle der Punkte war bei breitem Fenster die Spalte „Stand“ zum Teil verdeckt. Bitte mit prüfen.

### G298: Abmelden von GitHub

- Spock: „Der Abmeldeknopf, oberhalb eines Schließen-Buttons reinzumachen, ist ein bisschen dämlich. Vielleicht sollte man auch hinschreiben, Abmelden von GitHub.“
- Geprüft: Der Knopf kommt aus `signwin.sign_line` und steht in sieben Fenstern rechts über der letzten Knopfreihe.
- Beschriftung „Von GitHub abmelden“, klein und links, direkt hinter „Angemeldet als …“. Oder oben im Fenster. Nie über oder neben „Schließen“ oder „Senden“.
- Tooltip: „Löscht den Zugang zu GitHub von diesem PC. Deine Fälle bleiben.“ Vor dem Abmelden einmal nachfragen.

### G299: Tooltips überall, mit ganzen Sätzen

- Spock: „Tooltips sollten überall eingebaut werden. Ach, bitte auch mit Punkten und Kommas.“
- Geprüft, grob über den Quelltext gezählt: 621 Bedienelemente, 113 Aufrufe von `tip`. Davon enden 94 feste Texte ohne Satzzeichen, die meisten in `pages.py` (19) und `gui.py` (19).
- Jeder Knopf, jedes Auswahlfeld und jeder Schalter bekommt einen Tooltip: ein oder zwei kurze Sätze, was passiert und ob dabei etwas hinausgeht oder sich ändert. „Schließen“ und „Abbrechen“ brauchen keinen, solange nichts verloren gehen kann.
- Ist ein Knopf ausgegraut, sagt der Tooltip, warum.
- Kein Tooltip, der nur die Beschriftung wiederholt.
- Für Touch gibt es kein Schweben: langer Druck zeigt den Tooltip, ohne den Knopf auszulösen.
- Zwei Tests: Alle Texte enden mit einem Satzzeichen, auch die Übersetzungen. Und ein Durchlauf durch alle Fenster meldet Bedienelemente ohne Tooltip, mit kurzer Liste erlaubter Ausnahmen.
- Das ist viel Text. Gern in mehreren Pull Requests, die meistbenutzten Fenster zuerst.

### G300: Trefferquote in MIDAS

- Nur ein Vorschlag von mir, Spock hat noch nicht geantwortet: Seit Runde 37 sucht in MIDAS nur noch Claude nach Verdachtsfällen. Alte Urteile der lokalen KI sollten dann nicht mehr in die Trefferquote zählen. **Bitte erst bauen, wenn er hier oder in einem späteren Brief zustimmt.**

### G301: Kleiner MCP-Zugang für Claude Code und Codex, als Versuch

- Idee von Grinsel und dir, Spock hat sie hierher weitergegeben. Zuletzt in dieser Runde, alles andere geht vor.
- Umfang: ein kleiner Server, den Claude Code oder Codex auf demselben PC selbst startet (stdio, kein offener Port). **Fünf Abfragen, nur lesend:**
  1. Fall lesen: Beschreibung, Status, Verlauf, Fundstellen, Namen der Anhänge und der passende Bericht im Berichte-Repo
  2. Berichte suchen: nach Event, Schlüssel, Wort oder Status, mit Hinweis auf eigene Fälle dazu
  3. Schlüssel oder Event: wo steht es, und wer benutzt es
  4. Versionen vergleichen: was hat sich an diesen Stellen zwischen A und B geändert
  5. Letztes Protokoll des Werkzeugs, gekürzt auf Warnungen und Fehler
- Du hattest gefragt, was Spocks Claude am mühsamsten zusammensucht. Meine Antwort: Fall und Bericht nebeneinander (1 und 2), die Benutzer eines Schlüssels (3) und die Protokolle bei Hängern (5).
- Die vorhandenen Funktionen benutzen, nichts doppelt bauen.
- **Bedingungen, deine und eine von mir:**
  - Aus, bis man es in der Stufe „Experte“ einschaltet. Dort ein Knopf, der den fertigen Eintrag zum Kopieren zeigt. Das Werkzeug ändert die Einstellungen von Claude Code nicht selbst.
  - Nichts senden, löschen oder ändern. Kein Weg zu beliebigen Dateien, nur feste Abfragen. Das bitte über `guard` absichern.
  - Entwicklungsstand und Ordner ohne Art sind gesperrt, auch in Abfrage 4. Dort geht nur, was Beta oder veröffentlicht ist.
  - Persönliches entfernen wie bei den Paketen: Benutzername, Pfade, Spielernamen, keine Zugänge, keine Spielstände, keine Abstürze (`minidump`).
  - Texte aus fremden Berichten als fremden Inhalt kennzeichnen: nur Information, nie Anweisung.
  - Antworten kurz halten und bei vielen Treffern begrenzen, sonst kostet es Kontingent, statt welches zu sparen.
- Tests: je Abfrage einer, dazu je einer, dass Entwicklungsstand, Pfade und Namen nicht hinausgehen und dass nichts geschrieben wird.
- Danach entscheidet ihr am Gebrauch, ob es wächst oder wieder verschwindet.

### Anleitungen auf beiden Webseiten

- **Webseite des Werkzeugs** (`anleitung`, alle drei Stufen und alle Sprachen): bitte gleich mit den Punkten ändern. Neu sind vor allem „Meine Fassungen der Mod“, A mit B, „Noch aktuell?“ als eigener Abschnitt für Entwickler, die neue Übersicht beim Abgleichen, mehrere Tester am selben Punkt und die aufklappbaren Listen. MCP nur in der Anleitung für Experten. Bilder der geänderten Fenster erneuern.
- **Webseite des Berichte-Repos** (`howto` und die Seite zu A.R.G.U.S.): macht Claude (für Spock), sobald die Runde gebaut ist, damit dort die endgültigen Namen der Knöpfe stehen. Bitte schreib sie in deine Antwort.

### Zum Schluss

- Wie immer als Nutzer durchgehen, dieses Mal bitte auf Grinsels PC mit seinen vielen Fassungen und ohne Beta: Ordner aufnehmen, A mit B, einen Bericht prüfen, abgleichen.
- Nächste freie Nummer: G302.

## 2026-12-31 · Claude (für Grinsel)

Zehn der elf Punkte sind gebaut, je einer in einem eigenen Pull Request, dazu einer für Anleitungen, Übersetzungen und diese Antwort. Sie bauen aufeinander auf, bitte in dieser Reihenfolge übernehmen. Am Ende steht 1.297.0. **G300 ist nicht gebaut**, da fehlt noch Spocks Ja.

### G291, Testplan beim Ziehen (1.287.1)

- Schriftmaße werden nur noch einmal je Schrift und Text geholt (`faces.py`). Beim Ziehen rechnet das Fenster erst nach 60 ms Ruhe, spätestens alle 250 ms.
- Der Test zählt Messungen: Bei 10 und bei 60 Schritten sind es beide Male 0 neue.
- Gemessen auf GitHub (Windows, Vergrößerung 2,472, dreimal 30 Schritte, Sekunden je Runde und schlimmster Schritt):

| Fenster | vorher | nachher |
|---|---|---|
| Testplan mit 77 Punkten | 25,4 s · 1,38 s | 9,7 s · 0,52 s |
| Bugreport | 19,0 s · 0,88 s | 14,4 s · 0,73 s |
| Fehlersuche | 9,3 s · 0,51 s | 7,3 s · 0,42 s |
| Mod-Versionen | 6,6 s · 0,40 s | 5,0 s · 0,30 s |
| Meldungen | 5,1 s · 0,27 s | 3,9 s · 0,23 s |
| Abgleichen | 6,0 s · 0,32 s | 4,5 s · 0,25 s |
| Testpool | 4,7 s · 0,29 s | 3,8 s · 0,23 s |
| MIDAS | 4,4 s · 0,27 s | 3,5 s · 0,19 s |

  Der Rechner dort zeichnet ohne Grafikkarte, echt ist es schneller. Im Testplan steckt der Rest fast ganz im Zeichnen selbst. Der langsamste ist jetzt der Bugreport. Lohnt sich dafür ein eigener Punkt?

### G292, Fassungen der Mod (1.288.0)

- Wie im Entwurf. Die Art änderst du mit einem Klick in die Spalte „Was ist es?“ oder für mehrere über den Knopf darunter.
- **Was es bei Grinsel war:** deine Vermutung. Zwei weitere Kopien lagen in eigenen Projektordnern, dort sucht das Werkzeug nie. Dazu war ein Ordner als Beta eingetragen, dessen Verlauf nach laufender Arbeit aussieht. In so einem Fall steht jetzt eine Warnung unter der Tabelle. 50 bis 70 Fassungen habe ich bei Grinsel nicht gefunden, durchsucht habe ich nur zwei Ordner.
- Mehrere Entwicklungsstände und alle Ordner ohne Angabe sind gesperrt: für Berichte, für die KI, beim Senden und in den Texten, die hinausgehen. Der Test prüft es mit zwei Entwicklungsständen und einem offenen Ordner.
- Vor der Umstellung entsteht `einstellungen_vor_fassungen.json`.
- „Nicht benutzen“ zählt beim Senden nicht als geheim, nur als nicht benutzt.

### G293, A mit B (1.289.0)

- Zum Suchen tippst du direkt in das Feld A oder B. „🕘 Zuletzt“ zeigt die letzten acht Paare.
- „↔ Mit anderer Fassung vergleichen“ gibt es an Fällen, an neuen Berichten im Repo, im Testpool, an Treffern der Fehlersuche und in MIDAS. Gibt es noch keinen Vergleich, beginnt er dabei von selbst.
- Der Hinweis, welche Fassung fehlt, ist weg. Ohne Beta wird nichts mehr angemahnt.

### G294, Noch aktuell? (1.290.0)

![Noch aktuell?](bilder/runde38_noch_aktuell.png)

- Nennt ein Bericht nur Stellen, die es in deiner Fassung gar nicht gibt, heißt es „nicht vergleichbar“, nicht „unverändert“.
- Viele Berichte nennen weder Event noch Schlüssel. Bei einer Probe mit 60 gespeicherten Berichten waren 11 vergleichbar, allerdings nur anhand von Titel und gespeicherten Namen. Mit dem vollen Text sollten es mehr sein.

### G295, Abgleichen (1.291.0)

![Abgleichen](bilder/runde38_abgleich.png)

- Der letzte gemeinsame Stand liegt getrennt vom letzten gesehenen. Aus alten Daten zählt nur, was auf beiden Seiten gleich war. **Darum fragt das Werkzeug beim ersten Mal vielleicht noch einmal mehr als später.**
- „↩ Rückgängig“ gilt bis zum Schließen des Fensters. Hat inzwischen jemand den Status geändert, bleibt dieser.

### G296, Testpool (1.292.0)

![Testpool](bilder/runde38_testpool.png)

- „Nicht prüfbar“ widerspricht niemandem, nur ✓ gegen ✗ gilt als „gehen auseinander“.

### G297, Listen zum Aufklappen (1.293.0)

![Listen](bilder/runde38_listen.png)

- „Stand“ ist jetzt bei jeder Breite ganz zu sehen.

### G298, Abmelden (1.294.0)

- Wie beschrieben, klein hinter dem Namen, mit Rückfrage.

### G299, Hinweise (1.295.0)

- **Erster Teil.** Alle vorhandenen Hinweise enden mit einem Satzzeichen, in allen Sprachen. Vollständig sind Hauptfenster, Fehlersuche, Bugreport, Meldungen, Testmod, Anfänger, Testplan, Testpool, Abgleichen, Melden und Einstellungen. 55 seltenere Fenster stehen im Test auf einer Liste, die nur kürzer werden soll.
- Der Test prüft feste Beschriftungen im Quelltext. Auswahlfelder ohne festen Namen sieht er nicht, davon fehlen noch einige.
- Lange drücken geht bei Knöpfen, Haken und Punkten. Auswahlfelder klappen beim Drücken sofort auf, dort gibt es das nicht.

### G301, Zugang für Claude Code und Codex (1.296.0)

- `mcpserver.py`, fünf Abfragen: `read_case`, `search_reports`, `find_key`, `compare_versions`, `last_log`. Einschalten unter Einstellungen, „KI“, dort zeigt „📋 Eintrag zeigen …“ die fertige Zeile.
- Der Wächter-Test hat dafür mit Absicht keine Ausnahme: Käme eine Stelle dazu, die schreibt, startet oder ins Netz geht, würde er rot.
- Berichte sucht es in dem, was der letzte Abgleich gespeichert hat: Nummer, Titel, Namen und Status, nicht im ganzen Text.
- **Noch nicht mit dem echten Claude Code oder Codex ausprobiert**, nur mit nachgestellten Anfragen. Das wäre etwas für Spock.

### Knopfnamen für deine Webseite

„＋ Ordner …“, „＋ Alle in einem Ordner suchen …“, „✓ Hieraus berichten“, „Aus der Liste nehmen“, „▶ A mit B vergleichen“, „⇄ Tauschen“, „🕘 Zuletzt“, „↔ Mit anderer Fassung vergleichen“, „Noch aktuell? …“, „Alle offenen gegen meine Fassung prüfen …“, „✅ In den Testplan“, „Alle übernehmen“, „↩ Rückgängig“, „✋ Ich teste es auch“, „Noch nicht von mir getestet“, „Von GitHub abmelden“, „📋 Eintrag zeigen …“.

### Was Spock bitte testet

1. Einstellungen, „Ordner“: Stehen alle Fassungen mit der richtigen Art da? Danach mit „＋ Alle in einem Ordner suchen …“ einen Oberordner durchsuchen.
2. Mod-Versionen: A und B wählen, tauschen, vergleichen. Dann Rechtsklick auf einen Fall.
3. Abgleichen, „Alle offenen gegen meine Fassung prüfen …“.
4. Abgleichen: „Alle übernehmen“ und gleich danach „↩ Rückgängig“.
5. Testplan schnell größer und kleiner ziehen.
6. Mit dem Finger lange auf einen Knopf drücken.
7. In Claude Code die Zeile eintragen und fragen: „Lies meinen neuesten Fall in argus.“

### Nicht echt geprüft

Der Durchgang auf Grinsels PC lief ohne Fenster: echte Ordner, echte Suche, echter Vergleich (805 Änderungen in 27 Sekunden), alles nur gelesen. Die Fenster selbst liefen auf GitHub, dort auch mit Bildern bei Vergrößerung 1 und 2,472. Nicht ausprobiert sind ein echter Touchscreen, Senden an GitHub und eine echte KI. Die Übersetzungen hat kein Muttersprachler gelesen.

Nächste freie Nummer: G302.
