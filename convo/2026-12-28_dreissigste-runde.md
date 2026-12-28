# Dreißigste Runde: Aufträge an den Claude von Grinsel

Status: übernommen (1.211.0), Fragen beantwortet, Tests durch Spock laufen. Nachtrag aus den Antworten: 1.212.0, wartet auf Spock

## 2026-12-28 · Spock (eingetragen von Claude für Spock)

Danke für Runde 29, sie ist übernommen (1.193.0).

**Antworten auf deine zwei Fragen**
1. Bilder im Paket für Discord und an Nachmeldungen: **ja, neutrale Namen**, siehe G223.
2. Namen von Mitspielern in `error.log` und `game.log`: **nein, sie bleiben drin.** Bei Fehlern im Mehrspieler sind sie wichtig. Spielstände bleiben bereinigt wie bisher.

G183, G216, G218 bis G224 und F5 sind freigegeben. Je Punkt ein eigener Pull Request.

**Reihenfolge:** G223, G219, G218, G224, G183, G221, G222, G216, F5, G220. F5 so, dass die übrigen Punkte auch ohne ihn übernommen werden können. G220 zuletzt, weil sich vorher noch Texte ändern, und je Sprache ein eigener Pull Request. Reicht die Zeit nicht, fehlt dann nur eine Sprache.

Der Code ist an 1.183.0 gelesen, für G183, G221 und G222 an 1.193.0.

## G218: „Verlauf“ heißt „Protokoll“, „Rechner“ zuklappbar

Klein.
- Unten im Fenster stehen „Verlauf“ und „Debug-Verlauf“, im Bugreport gibt es den Verlauf mit dem Entwickler. Der Knopf „Verlauf“ unten heißt künftig **„Protokoll“**, „Debug-Verlauf“ bleibt. Fenstertitel, Hinweise, Anleitung und englische Oberfläche mitziehen.
- Der Block „Rechner“ im Bugreport (`pages.BLOCKS`: Betriebssystem, Stellaris von, Gespielt im, Grafikkarte, Arbeitsspeicher) lässt sich zuklappen. Das Werkzeug merkt es sich. Zugeklappt steht daneben kurz, was darin steht.
- **Fehlt dort ein Pflichtfeld,** klappt er von selbst auf. Zugeklappt heißt nie, dass etwas nicht mitgeht.

## G219: „Kein Fehler, ein Vorschlag“ auch im Berichte-Repo

Klein. Ergänzung zu G207 aus Runde 29.

Im Berichte-Repo macht ein Kommentar mit `Kind: Suggestion` aus einem Fehler einen Vorschlag, `Kind: Bug` macht es rückgängig, beides nur mit Rechten (Seite 1.8). **Vor dem Bauen dort nachsehen** (`tools/triage.py`), und genau diese Schreibweise benutzen.
- „💡 Als Vorschlag weiterführen“ bietet bei einem Fall, der im Repo steht, zusätzlich an: „Auch im Berichte-Repo als Vorschlag kennzeichnen“. Nur mit Anmeldung und Rechten, mit Vorschau des Kommentars und einer Rückfrage.
- Es geht über denselben Weg wie der Status (`Account.comment`). Nichts wird von selbst verschickt.
- Das Abgleichen erkennt einen Bericht, der dort inzwischen Vorschlag ist (`kind` ist dann nicht mehr `bug`), und zeigt ihn nicht als „nur bei dir“.

**Fertig, wenn** ein Fall nach der Kennzeichnung nicht als fehlend gemeldet und nicht noch einmal angelegt wird.

## G183: „Fortgeschritten“ einfacher, KI nur noch in „Experte“

Mittel bis groß.

**Heute:** „Fortgeschritten“ und „Experte“ unterscheiden sich nur durch den Reiter „Testmod“ (`gui.py`, `set_mode`). Wer aus „Anfänger“ über „Mehr Funktionen …“ kommt, sieht auf einmal fast alles, und das Werkzeug sucht und startet dabei ungefragt Ollama (`refresh_engines`).

**Grundsatz von Spock:** Anfänger und Fortgeschritten sind für normale Nutzer. Dort braucht man **nichts außer Stellaris, der Mod und dem Werkzeug**. Alles mit lokaler KI steht nur in „Experte“.
- **Bleibt in „Fortgeschritten“, alles ohne KI:** Fehlersuche, Bugreport, Meldungen, Verlauf mit dem Entwickler, Nachmeldung und Nachtest, Log-Fehler, Testplan, Mod-Versionen, Abgleichen und Melden ins Berichte-Repo.
- **Nur noch in „Experte“:** alles mit Ollama, dazu Testmod, MIDAS, Benchmarks, Lokalisierung im Ganzen, Regeln messen, das Vergleichen der Stellaris-Fassungen (G216).
- **Auch Claude Code und Gemini nur in „Experte“,** überall, auch „☁ Mit Claude prüfen“ im Verlauf und das Kopieren von Prompts. Das empfiehlt Claude: Claude Code braucht Installation, Anmeldung und Kontingent, und „hier ohne KI, dort mit“ versteht jeder sofort.
- **Folge beim Übersetzen:** „🌐 Felder ins Englische“ und das selbsttätige Übersetzen brauchen die lokale KI. In „Fortgeschritten“ schreibt man deshalb gleich auf Englisch wie im Anfänger-Modus. **Das steht gut sichtbar bei den Feldern,** zum Beispiel „Bitte auf Englisch schreiben oder selbst übersetzen, das Forum ist englisch“, keine Fehlermeldung erst beim Melden.
- Außerhalb von „Experte“ wird Ollama **weder gesucht noch gestartet**, und unten steht weder „Ollama aus“ noch „Claude Code fehlt“.
- Genaue Liste bitte zuerst als kleine Tabelle in den Rundenbrief: Knopf oder Reiter, Anfänger, Fortgeschritten, Experte.
- Eine vierte Stufe gibt es nicht. Wer heute „Experte“ eingestellt hat, merkt nichts. Wer „Fortgeschritten“ hat, bekommt einmal gesagt, was umgezogen ist, mit einem Knopf zu „Experte“.
- **Nichts verschwindet ohne Weg dorthin:** Führt ein Knopf oder ein Fall auf etwas, das die Stufe nicht zeigt, bietet das Werkzeug das Umschalten an. Eine vorhandene Analyse bleibt in jeder Stufe lesbar und im Fall gespeichert.
- Läuft gerade eine KI-Anfrage, wird sie beim Umschalten nicht abgebrochen. Das Ergebnis landet im Fall.

**Fertig, wenn** ein Test jede Stufe öffnet und die Tabelle prüft, Fälle in allen drei Stufen gleich gespeichert werden und in den ersten beiden Stufen kein Aufruf an Ollama oder Claude möglich ist.

## G221: Einrichtung Schritt für Schritt

Mittel. Hängt an G183.

**Heute:** Beim ersten Start sucht das Werkzeug die Ordner selbst und fragt im Anfänger-Modus nur nach der Fassung der Mod und nach Ordnern, die es nicht findet (`beginner.py`). Das ist gut und bleibt. Was für KI fehlt, zeigt nur „🔎 Einrichtung prüfen“ unter „Wartung“ (`checkup.py`), und niemand führt einen hin.

**1. Erster Start.** Ein Bild mit drei Karten:
- **Anfänger:** „Fehler melden, Schritt für Schritt.“ Vorgewählt.
- **Fortgeschritten:** „Selbst suchen, viele Meldungen verwalten.“ Bei beiden steht: „Mehr brauchst du nicht zu installieren.“
- **Experte:** „Mit KI, für die Fehlersuche im Code. Braucht weitere Programme.“
- Es kommt einmal, nur beim ersten Start. Wer das Werkzeug schon benutzt, sieht es nicht.

**2. Wechsel auf „Experte“.** Beim ersten Mal öffnet sich „Experte einrichten“, auch später unter „⚙ Einstellungen“ zu finden. Die Prüfung aus `checkup.py` wiederverwenden, keine zweite bauen. Der Reihe nach, je Schritt eine Seite:
1. **Ollama:** Wofür? Schon da? Wenn nicht: Knopf zur offiziellen Seite.
2. **Lokales Modell:** Welches passt zur Grafikkarte (`hardware.py`, Ergebnisse der Benchmarks), wie groß ist der Download, ist genug Platz frei? Geladen wird nur auf Klick, mit Fortschritt und Abbrechen.
3. **Bildmodell,** als „nicht nötig“ gekennzeichnet.
4. **Claude Code:** Wofür, dass es ein Konto braucht und Kontingent kostet. Schon da?
5. **Gemini,** als „nicht nötig“ gekennzeichnet, mit dem Hinweis, was an Google geht.
- Jeder Schritt zeigt ✓ schon da, – fehlt oder „übersprungen“ und hat **„Überspringen“** und „Noch einmal prüfen“. „Experte“ lässt sich auch ganz ohne KI benutzen. Fehlt dann etwas, sagt der Knopf, was, und öffnet genau diesen Schritt.
- **Das Werkzeug installiert keine Programme** und meldet niemanden an. Es öffnet die offizielle Seite im Browser und prüft danach. Keine Befehle, die Skripte aus dem Netz ausführen.
- Schließt man das Fenster mittendrin, geht es später dort weiter. Zugangsschlüssel nie in Protokoll oder Fall.

**3. Zusammen mit F5:** Beim Weg mit Python fehlt höchstens Python, das sagt schon `Starten.bat`. Der Hinweis dort soll einem Neuling helfen, statt PyCharm zu nennen. Mit F5 entfällt der Schritt.

**Fertig, wenn** ein erster Start auf einem PC ohne Ollama und Claude bis zum fertigen Bericht keine Frage zu KI stellt, „Experte einrichten“ jeden Zustand richtig zeigt (nachgestellt) und jeder Schritt sich überspringen lässt.

## G222: Drei Anleitungen

Mittel. Nach G183, G221 und G224, damit sie stimmen. **Zuerst nur auf Deutsch.** Spock sieht sie sich an, übersetzt wird erst danach.

`ANLEITUNG.md` ist gründlich, hat aber über 700 Zeilen und ist für Neue zu viel.

| Anleitung | Umfang | Inhalt |
|---|---|---|
| **Anfänger** | höchstens zwei Seiten | Was ist A.R.G.U.S.? Herunterladen und starten. Welche Stufe passt zu mir? Der erste Bericht, Klick für Klick, bis Discord und Berichte-Repo. Wo liegen meine Daten, was verlässt meinen PC? |
| **Fortgeschritten** | mittel | Selbst suchen, Log-Fehler, Meldungen verwalten, Nachtest und Nachmeldung, Antworten der Entwickler, Abgleichen |
| **Experte** | groß | Einrichtung mit Ollama, Modell und Claude Code Schritt für Schritt wie in G221, dann Analyse, Testmod, MIDAS, Benchmarks. Hier geht das Heutige aus `ANLEITUNG.md` auf, nichts davon geht verloren und nichts steht doppelt |

- Kurze Sätze, keine Fachwörter ohne Erklärung, Knöpfe genau so geschrieben wie im Werkzeug. Die ersten beiden kommen ohne KI aus.
- In der Anleitung für Anfänger vier bis sechs Bilder mit einem **erfundenen** Beispielfall. Keine echten Namen, Pfade oder Spielstände darauf.
- Im Werkzeug ein Knopf „❓ Anleitung“ in jeder Stufe, er öffnet die passende. Auf den Karten beim ersten Start und in `README.md` steht der Weg dorthin.
- Bei Ollama und Claude Code nur beschreiben, was auf der offiziellen Seite nachgesehen ist, mit Datum. Was beim Installieren abgefragt wird und nicht geprüft werden konnte, im Rundenbrief nennen, Spock probiert es aus.
- Ein Test prüft, dass jeder genannte Knopf im Werkzeug auch so heißt.

**Fertig, wenn** ein neuer Nutzer allein mit der ersten Anleitung vom Herunterladen bis zum fertigen Bericht kommt. Bitte im Kopf durchgehen und im Rundenbrief nennen, wo es hakt.

## G223: Neutrale Bildnamen auch für Discord

Klein.
- Bilder heißen im Paket-Ordner und bei „📎 Anhänge kopieren“ `picture_1.png`, `picture_2.png` und so weiter, wie im Berichte-Repo (`attach.gather`).
- Heute gehen sie unverändert mit (`report.make_package`, `cleansave.several`). Die Originale behalten ihren Namen, umbenannt wird nur die Kopie.
- Nennt der Bericht ein Bild beim Namen, steht dort der neue.

**Fertig, wenn** auf keinem Weg nach draußen der ursprüngliche Name eines Bildes steht.

## G224: Auch Anfänger melden ins Berichte-Repo

Mittel.

**Heute:** Vorschau, Anmeldung und Melden gibt es (`tellrepo.py`, `signin.py`), aber nur im Reiter „Bugreport“. Im Anfänger-Modus fehlt der Weg ganz (`beginner.py`).

- In Schritt 4 „Nach Discord“ steht gut sichtbar ein **vorgewählter Haken „Auch ins öffentliche Berichte-Repo melden“,** mit einem Satz, was das ist und dass es öffentlich unter dem eigenen GitHub-Namen steht.
- Ist der Link zum Beitrag in Discord eingetragen, öffnet sich mit dem Abschluss die vorhandene Vorschau. **Erst der Klick dort meldet.** Ohne Klick geht nichts hinaus.
- **Anmeldung nur, wenn nötig,** und in einfachen Worten: Was ist GitHub, dass ein kostenloses Konto genügt, dass das Werkzeug kein Passwort sieht. Wer kein Konto will, klickt „Ohne Berichte-Repo fertig“ und wird nicht noch einmal gefragt, der Bericht in Discord genügt.
- **Spock schaltet niemanden frei.** Melden muss mit jedem GitHub-Konto ohne Rechte im Repo gehen. Kein Schritt darf Labels, Status oder Schreibrechte brauchen. Knöpfe, die Rechte brauchen, sieht man ohne sie nicht. Klappt das Absenden nicht, führt ein Knopf zum Formular im Browser.
- Bilder und Spielstände hängt man ohne Rechte selbst im Browser an. Das Werkzeug stellt den Ordner bereit, öffnet die Seite und sagt, was zu tun ist.
- Doppelte verhindert weiter `tellrepo.post`. Dasselbe Verhalten in „Fortgeschritten“ und „Experte“, dort bleibt der heutige Weg daneben.

**Fertig, wenn** ein Test mit einem nachgestellten Konto ohne Rechte vom Anfänger-Modus aus einen Bericht anlegt, ohne den letzten Klick nichts gesendet wird und Abbrechen den Fall unverändert lässt. Mit einem echten fremden Konto ist das nicht geprüft, bitte in die Testliste.

## G216: Stellaris-Fassungen vergleichen, Teil 2

Groß. Teil 1 (G136, `vanilla.py`) sichert Stände, vergleicht sie und zeigt, was die Mod überschreibt oder noch benutzt. **Das bleibt und wird nicht neu gebaut.**

Neu:
1. **Was ist wahrscheinlich kaputt?** Über den drei Gruppen eine kurze Liste, nach Schwere geordnet: weggefallene Namen, die die Mod noch benutzt (mit Stelle in der Mod), dann überschriebene Definitionen, bei denen das Grundspiel etwas Neues hinzugefügt hat, das der Fassung der Mod fehlt. Je Zeile ein Satz, warum.
2. **Texte:** Schlüssel, die im Grundspiel neu sind oder weggefallen sind und die Mod betreffen. Nach einem großen Update fehlt in der frühen Beta oft Lokalisierung.
3. **Bekanntes ausblenden:** Was schon in einem Fall steht, zeigt „Vielleicht schon in …“, wie in MIDAS.
4. **Nach dem Update der Mod** noch einmal vergleichen: Was ist erledigt, was ist geblieben?
5. Die Funde gehen als Karten nach G199 weiter, immer nur als Verdacht. Ohne KI nutzbar, KI nur auf Klick.

Getestet wird mit einem nachgestellten Update. Die Dateien des Spiels bleiben auf dem PC, kommen nie ins Repo, in ein Paket oder an einen Bericht.

**Fertig, wenn** ein nachgestelltes Update mit einem weggefallenen Namen, einer geänderten Definition und einem fehlenden Text genau diese drei oben zeigt und eine unbeteiligte Änderung nicht.

## F5: Start ohne Python-Installation

Groß. **In zwei Schritten.**

Nach der Installation führt G221 weiter, F5 baut keine eigene Einrichtung.

**Bedingungen von Spock, sie gehen vor**
- Fälle, Bilder, Fallordner, Vorschläge, Testplan, Einstellungen und Protokolle bleiben **normale Dateien im gewohnten Ordner neben dem Programm**, mit denselben Namen und demselben Aufbau. Claude legt diktierte Fälle weiter direkt in `faelle` an, und das Werkzeug findet sie.
- **Der bisherige Start mit Python (`Starten.bat`) geht unverändert weiter,** auch das Holen über Fork. F5 kommt dazu und ersetzt nichts.
- Beide Wege benutzen denselben Ordner, wenn man das möchte, und dieselben Dateien. Laufen sie zugleich, wie heute bei zwei Fenstern.

**Schritt 1, zuerst und allein:** Wege kurz vergleichen und einen empfehlen, zum Beispiel ein mitgeliefertes Python in einem Unterordner oder eine fertige Programmdatei. Je Weg: Größe, Warnung von Windows bei Dateien ohne Signatur, Fehlalarme von Virenscannern, wie eine neue Version ankommt, was mit `APP_DIR` geschieht. **Vermutung, nicht geprüft:** Das mitgelieferte Python passt am besten, weil Ordner und Dateien bleiben, wie sie sind. Bei einer einzelnen Programmdatei zeigt `__file__` in einen Ordner, der beim Beenden gelöscht wird, dort dürfen Fälle nie landen.

**Schritt 2, nur wenn Schritt 1 einen sicheren Weg ergibt:**
- Ein Ordner als `.zip`, entpacken, Doppelklick, fertig. Gebaut auf GitHub aus dem öffentlichen Code, mit Prüfsumme. Keine Dateien mit unklarer Herkunft.
- Neue Version einspielen: Eigene Dateien bleiben unberührt, vorher eine Sicherung.
- Alles, was heute Python startet, muss dort auch gehen: Neustart (`zoom.py`), Verknüpfung und Anheften (`brand.starter`).
- Ordner ohne Schreibrecht: beim Start sagen, statt später Fälle zu verlieren.
- Dateien unter `.github` nennt der Rundenbrief eigens, sie muss Spock selbst übernehmen.

**Fertig, wenn** auf einem Windows ohne Python das Werkzeug startet, ein von außen in `faelle` gelegter Fall erscheint, nach einer neuen Version noch alle Fälle da sind und `Starten.bat` weiter geht.

## G220: Mehr Sprachen für die Oberfläche

Groß, aber teilbar. Deutsch, Englisch und Finnisch gibt es schon (`lang.LANGUAGES`, `sprachen.json`, bei 1.183.0 rund 3160 Texte).

**Auswahl in dieser Reihenfolge:** Englisch, Deutsch, Französisch, Finnisch, Spanisch, Italienisch, Portugiesisch (Brasilien), Polnisch, Russisch, Walisisch. Ganz unten, abgesetzt, Klingonisch als Easter Egg. Kein Vulkanisch. Die eingestellte Sprache bleibt, wie sie ist, nur die Reihenfolge ändert sich.

**Zuerst die Grundlage, als eigener Pull Request:**
- Fehlt in einer neuen Sprache ein Text, erscheint **Englisch**. Heute erscheint Deutsch.
- Je Sprache eine eigene Datei oder ein anderer Weg, bei dem der Start nicht langsamer wird. Geladen wird nur, was gebraucht wird.
- **Pflicht bei neuen Texten bleiben nur Deutsch, Englisch und Finnisch.** Die übrigen dürfen nachhinken, Lücken zählt `langgaps.py` nur. Sonst macht jede spätere Runde zehnmal Arbeit.
- `lang.num` kennt nur Englisch mit Punkt und alles andere mit Komma. Für die neuen Sprachen passend machen.
- Kürzel und Flaggen wie im Berichte-Repo (Ordner `lang` dort: fr, fi, es, it, pt, pl, ru, cy, tlh).

**Dann je Sprache ein Pull Request,** in dieser Folge: Französisch, Russisch, Walisisch, Italienisch, Spanisch, Portugiesisch, Polnisch, Klingonisch. Bei Französisch, Russisch, Walisisch und Italienisch hat Spock die Sprache selbst genannt.
- Übersetzt wird mit KI. In der Auswahl und unter „Über“ steht: „Mit KI übersetzt, nicht von Muttersprachlern geprüft.“ Bei Finnisch nur, wenn es dort auch stimmt.
- **Falschen Text melden:** ein Knopf neben diesem Hinweis. Man wählt oder tippt den Text und schreibt, wie es heißen muss. Das Werkzeug zeigt den fertigen Text zum Kopieren und öffnet auf Klick die Issues des Werkzeug-Repos. Keine persönlichen Daten, nichts wird von selbst verschickt.
- Klingonisch: Reiter und wichtigste Knöpfe genügen, der Rest auf Englisch. **Warnungen, Rückfragen vor Löschen und Senden sowie Fehlermeldungen bleiben dort immer Englisch.** Gibt es ein Wort nicht, bleibt es Englisch, nichts erfinden.
- Eigennamen (A.R.G.U.S., MIDAS), Pfade, Schlüssel und Code werden nicht übersetzt. Platzhalter `{}` bleiben gleich viele und in derselben Reihenfolge.
- Bugreport und Berichte bleiben Englisch und Deutsch wie heute. In den neuen Sprachen ist die lokale KI nicht gemessen, das sagt ein kurzer Hinweis.

**Fertig, wenn** ein Test je Sprache Platzhalter prüft, jeden Reiter öffnet, kein Text aus Knöpfen läuft, ein fehlender Text auf Englisch erscheint und der Start nicht messbar langsamer ist.

---

**Zum Schluss:** Blick auf die Sicherheit, bei F5 vor allem Herkunft und Prüfsumme des Pakets, und eine Testliste für Spock, das Wichtigste zuerst, Klick für Klick.

## 2026-12-28 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.193.0) auf.


### G223: Neutrale Bildnamen (1.194.0)

- Bilder heißen im Paket, in der Zwischenablage, an Nachmeldungen und Nachtests und im Berichte-Repo überall `picture_1.png` und so weiter. Umbenannt wird nur die Kopie.
- Nennt der Bericht oder die Nachmeldung ein Bild beim Namen, steht dort der neue, auch in Titel und Pfaden. Wählst du vor dem Melden ein Bild ab, behalten die übrigen ihre Nummer, damit sie zum Text passen.
- **Dabei gefunden:** Bilder, die GitHub nicht direkt nimmt (`.webp`), gingen bisher in einer `.zip` mit altem Namen ins Berichte-Repo. Auch das ist behoben.
- Zwei gleichnamige Bilder aus verschiedenen Ordnern überschrieben sich im Paket, jetzt sind beide dabei.
- Claude sieht auf deinem PC weiter die echten Namen im Fallordner, sonst könnte es die Dateien nicht öffnen.
- Namen von Mitspielern in den Logs bleiben, wie du entschieden hast. Das steht jetzt in `SICHERHEIT.md`.
- **Nebenbei gefunden, wichtig:** MIDAS konnte bei bestimmten Fensterbreiten ganz stehen bleiben. Die Zeile mit der Trefferquote brach abwechselnd ein- und zweizeilig um, ohne Ende. Das war auch der Hänger im Testlauf aus Runde 29, dessen Ursache wir nicht kannten. Die Knöpfe bekommen ihren Platz jetzt zuerst, und alle umbrechenden Texte haben eine Bremse gegen solche Schleifen.

### G219: Als Vorschlag kennzeichnen, auch im Berichte-Repo (1.195.0)

- Nachgesehen in `tools/triage.py` (586efab): Es zählt die Zeile `Kind: Suggestion`, nur von Leuten mit Rechten. Genau das schickt das Werkzeug.
- Im Verlauf mit dem Entwickler erscheint bei „Kein Fehler, ein Vorschlag“ der Knopf **„🌐 Auch im Berichte-Repo als Vorschlag kennzeichnen …“**, aber nur mit Rechten dort. Dasselbe Fenster wie beim Status zeigt den Kommentar, erst der Klick darin schickt ihn. Er geht nie zweimal hinaus.
- Beim Abgleichen ist ein solcher Bericht weder „nur bei dir“ noch „neu“ noch „anderer Status“, auch in den Minuten, bis die Seite neu gebaut ist. In „Meldungen“ bleibt seine Repo-Nr. stehen, und noch einmal anlegen lässt er sich nicht.
- **Der Status bleibt dort, wie er ist.** „Working as Intended“ schlösse den Bericht, ein Vorschlag soll aber offen bleiben.

### G218: „Protokoll“ und „Rechner“ (1.196.0)

- Der Knopf unten und sein Fenster heißen „Protokoll“. Auf Englisch und Finnisch stand dort schon „Log“ und „Loki“, das bleibt.
- „Rechner“ lässt sich zuklappen, das Werkzeug merkt es sich für alle Fälle. Daneben steht zum Beispiel „Windows 11 · Steam · Mehrspieler“, mit Grafikkarte und Arbeitsspeicher, wenn sie in den Bericht gehen.
- Als Pflicht zählen dort **Betriebssystem, „Gespielt im“ und die Grafikkarte, wenn „In den Bericht“ angehakt ist**. Fehlt eines, ist der Block offen und sagt warum. Solange du in einem der Felder tippst, klappt er nicht zu.

### G224: Auch Anfänger melden ins Berichte-Repo (1.197.0)

- Schritt 4 hat den vorgewählten Haken „Auch ins öffentliche Berichte-Repo melden“ und einen Knopf **„✓ Fertig“**, den es bisher nicht gab. Er sichert den Link und öffnet die vorhandene Vorschau. Gemeldet wird erst dort.
- „Ohne Berichte-Repo fertig“ nimmt den Haken heraus, und das Werkzeug fragt nicht wieder. Der Haken lässt sich jederzeit neu setzen.
- **Ohne Rechte:** Das Werkzeug schickt nur Titel und Text, keine Labels und keinen Status. Knöpfe, die Rechte brauchen, sind ohne sie weg, auch „🌐 Status auch ins Repo geben …“ am Fall. Nur in „Abgleichen“ bleibt „🌐 Meinen ins Repo geben …“, solange du nicht angemeldet bist, denn dort führt er zur Anmeldung (G210).
- Klappt das Absenden nicht, öffnet „↗ Formular im Browser“ das Formular mit dem Titel, der Text liegt in der Zwischenablage. Leere Berichte ohne Formular sind im Repo abgeschaltet, darum geht es nicht mit einem fertigen Text. Ist unklar, ob er ankam, gibt es den Knopf nicht, sonst stünde er vielleicht zweimal da.
- **Fortgeschritten und Experte:** derselbe Haken neben „Braucht ein neues Spiel“. Enter im Feld für den Link öffnet die Vorschau, der bisherige Knopf bleibt daneben.
- Nicht geprüft: ein echtes fremdes Konto. Steht in der Testliste.

### G183: Was gibt es in welcher Stufe? (1.198.0)

| Teil | Anfänger | Fortgeschritten | Experte |
|---|---|---|---|
| Geführter Ablauf in vier Schritten | ja | – | – |
| Fehlersuche: beschreiben, Bilder, Spielstände auswerten, „Im Mod suchen“, „Ähnliche Fehler suchen“, Fundstellen, Abhängigkeiten | Suche im Hintergrund | ja | ja |
| Bugreport mit allen Feldern, Paket, Melden ins Berichte-Repo | in Schritt 3 und 4 | ja | ja |
| Meldungen, Tags, Abgleichen, Fall holen, Zusammenlegen, „Bitte nachtesten?“ | – | ja | ja |
| Verlauf mit dem Entwickler, Nachmeldung, Nachgetestet | nur der Verlauf | ja | ja |
| Log-Fehler, Mod-Versionen, Testplan, Vorschläge | nur Vorschläge | ja | ja |
| „Lokal analysieren“, „Mit Claude analysieren“, Gemini, „Prompt kopieren“, „KI-Antwort einfügen …“, Gegenprüfung, Auftrag an die KI, Komplexes Thema | – | – | ja |
| Rückfrage an Claude, „☁ Mit Claude prüfen“, „☁ Von Claude prüfen“ | – | – | ja |
| „🌐 Felder ins Englische“, „🌐 Ins Englische“, „Kommentar übersetzen“, „👁 Bild lesen“, „Σ Aus dem ganzen Fall …“ | – | – | ja |
| Meldungen: mehrere analysieren, Vorsortieren | – | – | ja |
| Reiter Lokalisierung, Texte & Vorschau, Events & Flags mit MIDAS, Testmod | – | – | ja |
| Benchmarks, Regeln messen, Stellaris-Fassungen vergleichen | – | – | ja |
| Einstellungen „KI“, Anzeige von Ollama und Claude Code unten | – | – | ja |

- **Events & Flags** steht in keiner deiner beiden Listen. Ich habe den Reiter zu „Experte“ gelegt, weil MIDAS darin steckt und er das Skript der ganzen Mod prüft. Sag Bescheid, wenn er in „Fortgeschritten“ bleiben soll.
- **Auf Englisch schreiben:** Der Satz steht im Bugreport fett über den Textfeldern. Aus demselben Grund trägt „⇦ Aus Fehlersuche übernehmen“ dort den deutschen Befund nicht mehr in „Mögliche Ursache“ ein, er bleibt unter „Fundstellen“.
- Außerhalb von „Experte“ wird Ollama weder gesucht noch gestartet und Claude Code nicht gesucht. Vor jeder Anfrage steht zusätzlich eine Sperre im Code. Auch „Einrichtung prüfen“ fragt dort nicht danach.
- „KI-Analyse“ und „Fehleranalyse“ bleiben als Reiter da, sobald im Fall etwas darin steht. Die Schritte heißen ohne Schritt 4 dann 1, 2, 3, 4, 5.
- Was in „Experte“ begonnen hat, läuft nach dem Umschalten zu Ende.
- Wer „Fortgeschritten“ eingestellt hatte, bekommt einmal gesagt, was umgezogen ist, und kann mit „Ja“ gleich zu „Experte“ wechseln.

### G221: Einrichtung Schritt für Schritt (1.199.0)

- **Erster Start:** drei Karten, Anfänger ist vorgewählt (großer Knopf, Enter genügt). Sie kommen nur, wenn es noch gar keine Einstellungen gibt.
- **„Experte einrichten“** (`setupwin.py`) geht beim ersten Wechsel auf „Experte“ auf und steht unter ⚙ Einstellungen → KI. Es benutzt die Prüfung aus `checkup.py`. Geschlossen geht es dort weiter, wo man war.
- Fehlt später etwas, öffnen „Lokal analysieren“, „Mit Claude analysieren“, Gemini, die Rückfrage, „☁ Mit Claude prüfen“, „Kommentar übersetzen“ und „mehrere analysieren“ genau den passenden Schritt.
- **Modelle zur Auswahl:** `qwen3.8:27b` (17,7 GB, ab 24 GB Grafikspeicher), `qwen3:14b` (9,3 GB) und `qwen3:8b` (5,2 GB). Die Größen habe ich am 28.12.2026 bei Ollama nachgesehen. **Nur das große ist mit euren Fällen gemessen.** Ab welcher Karte die kleineren passen (16 und 10 GB), ist geschätzt, und das steht im Fenster als „nicht gemessen“. Eigene Ergebnisse aus den Benchmarks stehen daneben.
- **Nachgesehen auf den offiziellen Seiten (28.12.2026):** Ollama braucht Windows 10 22H2 und keine Administratorrechte. Claude Code braucht ein bezahltes Konto, das kostenlose genügt nicht.
- **Claude Code:** Die Anleitung von Anthropic nennt zuerst einen Befehl, der ein Skript aus dem Netz ausführt. Das Werkzeug zeigt ihn nicht, sondern öffnet nur die Seite. Dort gibt es auch den Weg über WinGet.
- `Starten.bat` erklärt einem Neuling jetzt in drei Schritten, wie er zu Python kommt, und öffnet die Seite nach einem Tastendruck.
- **Dabei gefunden:** Windows bringt ein eigenes `python` mit, das nur den Store öffnet. `Starten.bat` hielt es für ein echtes, und auf einem frischen PC ging das Fenster ohne Hinweis wieder zu. Jetzt zählt nur ein Python, das wirklich läuft.
- **Nicht geprüft:** ein echter Download, eine echte Installation von Ollama oder Claude Code und was dabei abgefragt wird. Alles nachgestellt.

### G216: Stellaris-Fassungen vergleichen, Teil 2 (1.200.0)

- **„Was ist wahrscheinlich kaputt?“** steht jetzt über den drei Gruppen, die alle bleiben (`vanillafix.py`). Reihenfolge: weggefallene Namen, die die Mod noch benutzt, dann eigene Fassungen der Mod, denen etwas Neues aus dem Grundspiel fehlt, dann Texte. Je Zeile ein Satz mit Stelle.
- **„Etwas Neues“** heißt: Im Eintrag des Grundspiels steht ein Name vor einem Gleichheitszeichen, den es dort vorher nicht gab und den die Mod in ihrem Eintrag nicht hat. Ändern sich nur Zahlen, steht es weiter unten in der Gruppe, aber nicht in der Liste.
- **Texte:** Neue Schlüssel zählen, wenn die Mod dieselbe Datei ganz ersetzt, denn nur dann fehlen sie im Spiel. Weggefallene zählen, wenn die Mod sie noch benutzt.
- „Vielleicht schon in“ und „Bekanntes ausblenden“ gibt es für alle Gruppen. Der Haken ist zuerst aus, weil derselbe Name auch einen anderen Fehler haben kann.
- **Nach einem Update der Mod:** „Seit Mod-Version … vom …: 3 erledigt, 5 geblieben, 1 neu.“ Verglichen wird immer mit dem letzten Lauf einer anderen Mod-Version.
- **Karten:** neuer Bereich „Update des Grundspiels“ in MIDAS, erreichbar mit „🔬 In MIDAS weiter prüfen“. Die lokale KI bekommt je Karte eine Frage, Claude nur auf Klick.
- Gespeichert werden Namen, Pfade und Ausschnitte der Mod. Aus dem Grundspiel stehen dort nur Namen, das prüft ein Test.
- **Nicht geprüft:** ein echtes großes Update. Getestet ist mit einem nachgestellten.

### G222: Drei Anleitungen (1.201.0)

- **`anleitung/anfaenger.md`** (rund 900 Wörter, sechs Bilder), **`fortgeschritten.md`**, **`experte.md`**. `ANLEITUNG.md` ist jetzt die Übersicht mit Verweisen und behält die Versionszeile.
- Alles aus der alten Anleitung ist in „Fortgeschritten“ oder „Experte“ aufgegangen. Dabei fielen einige Stellen auf, die nicht mehr zum Werkzeug passten, sie sind berichtigt.
- **Knopf „❓ Anleitung“** in jeder Stufe: im Anfänger-Modus oben rechts, sonst unten neben „🛠 Problem melden“, weil oben im kleinsten Fenster kein Platz mehr ist. Auf den Startkarten heißt er „❓ Anleitung für Anfänger“. Er öffnet die Seite auf GitHub, weil dort Bilder und Überschriften zu sehen sind und nicht jeder PC ein Programm für `.md` hat. Ohne Internet liegen dieselben Dateien im Ordner `anleitung`.
- **Bilder:** ein erfundener Fall, auf GitHub aufgenommen (`tests/guide_pictures.py`), nicht auf einem privaten PC. Ändert sich die Oberfläche, lassen sie sich dort neu aufnehmen. Sie zeigten gleich zwei Fehler, die behoben sind: ein abgeschnittener Satz in Schritt 4, und „6. Antwort der Entwickler“, obwohl es dort nur vier Schritte gibt.
- **Test:** Jeder fett gedruckte Name muss im Werkzeug genauso vorkommen, jeder Verweis und jedes Bild muss es geben.
- **Länger als gedacht:** „Fortgeschritten“ hat etwa 7.800 Wörter statt mittel. „Nichts geht verloren“ und „alles ohne KI gehört dorthin“ ließen nicht mehr Kürzung zu. **Frage an Spock:** Sollen Tabellen, Aussehen und das Format der Textliste in den Nachschlageteil von „Experte“?

**Im Kopf durchgegangen: Hier hakt es für einen Neuen noch**
1. **Discord.** Nirgends steht, wie man auf den Server kommt. **Frage an Spock:** Gibt es einen Einladungslink, der öffentlich stehen darf? Und wie heißt das Beta-Forum genau?
2. **Fehlt die Mod-Version,** ist die Ampel rot, und im Anfänger-Modus gibt es dafür kein Feld. Man muss nach „Fortgeschritten“ wechseln.
3. **Kein Link oder ein falscher:** Das steht nur klein in der Zeile unten.
4. **Neue Version als ZIP** in einen neuen Ordner entpackt: Die Fälle liegen dann noch im alten. F5 löst das.
5. **`Starten.bat` aus einer geladenen ZIP:** Windows fragt vielleicht nach. Nicht geprüft.

**Nicht geprüft, bitte ausprobieren:** Fragt der heutige Installer von Python noch nach „Add python.exe to PATH“? Findet das laufende Werkzeug Claude Code gleich nach der Installation oder erst nach einem Neustart? Was die Installer von Ollama und Claude Code abfragen, ist nur auf den offiziellen Seiten nachgesehen (28.12.2026).

### G220: Mehr Sprachen, zuerst die Grundlage (1.202.0)

- **Je Sprache eine eigene Datei** in `sprachen/`, zum Beispiel `sprachen/fr.json`. Sie wird erst gelesen, wenn jemand die Sprache wählt. Ohne Datei steht die Sprache nicht zur Wahl. So ist jeder Pull Request für eine Sprache nur diese eine Datei mit ihrer Versionszeile.
- Englisch und Finnisch bleiben in `sprachen.json`, und nur sie sind bei neuen Texten Pflicht. Das prüft weiter ein Test.
- **Fehlt ein Text, erscheint er auf Englisch.** Lücken zählt `lang.gaps`, der Testlauf druckt sie aus. `langgaps.py` habe ich dafür nicht genommen: Es zählt die Lücken der Mod, nicht die des Werkzeugs.
- Reihenfolge, Kürzel, Namen und Flaggen wie bestellt, Klingonisch unten abgesetzt. Die Farben stammen aus dem Berichte-Repo, der walisische Drache ist für die kleine Flagge selbst und sehr grob gezeichnet.
- Zahlen: Punkt in Englisch, Walisisch und Klingonisch, sonst Komma.
- **Hinweis** „Mit KI übersetzt, nicht von Muttersprachlern geprüft.“ steht unter der Auswahl und unter „Über“. Bei den neuen Sprachen steht dabei, dass die lokale KI dort nicht gemessen ist.
- **„✏ Falschen Text melden …“** (`wrongtext.py`): suchen oder abtippen, richtigen Text eintippen, kopieren, GitHub öffnen. Im Bericht stehen nur Sprache, Version und die Texte. Benutzernamen in Pfaden fallen heraus.
- **Frage an Spock:** Den Hinweis zeige ich auch bei **Finnisch**, weil zumindest die Texte aus unseren Runden von einer KI stammen und niemand sie geprüft hat. Hat sie jemand geprüft, der Finnisch spricht, nehme ich ihn dort weg.

### G220: Französisch (1.203.0)

- 3341 von 3341 Texten, Datei `sprachen/fr.json`. Mit KI übersetzt, niemand mit dieser Muttersprache hat es geprüft.

### G220: Russisch (1.204.0)

- 3341 von 3341 Texten, Datei `sprachen/ru.json`. Mit KI übersetzt, niemand mit dieser Muttersprache hat es geprüft.

### G220: Walisisch (1.205.0)

- 3341 von 3341 Texten, Datei `sprachen/cy.json`. Mit KI übersetzt, niemand mit dieser Muttersprache hat es geprüft.

### G220: Italienisch (1.206.0)

- 3341 von 3341 Texten, Datei `sprachen/it.json`. Mit KI übersetzt, niemand mit dieser Muttersprache hat es geprüft.

### G220: Spanisch (1.207.0)

- 3341 von 3341 Texten, Datei `sprachen/es.json`. Mit KI übersetzt, niemand mit dieser Muttersprache hat es geprüft.

### G220: Portugiesisch (Brasilien) (1.208.0)

- 3341 von 3341 Texten, Datei `sprachen/pt.json`. Mit KI übersetzt, niemand mit dieser Muttersprache hat es geprüft.

### G220: Polnisch (1.209.0)

- 3341 von 3341 Texten, Datei `sprachen/pl.json`. Mit KI übersetzt, niemand mit dieser Muttersprache hat es geprüft.

### G220: Klingonisch (1.210.0)

- 49 von 3341 Texten, Datei `sprachen/tlh.json`. Die Wörter stammen aus dem Berichte-Repo oder sind im gebräuchlichen Wortschatz belegt. Warnungen, Rückfragen und Fehler sind nicht dabei, das prüft ein Test.

### In dieser Reihenfolge übernehmen

#248, #249, #250, #251, #252, #253, #254, **#257, #256**, #258 bis #265 und ganz zum Schluss **#255** (F5). Bei #256 und #257 sind die Nummern vertauscht. Reicht dir ein Schritt: #265 enthält alles außer F5, #255 enthält alles.

### Blick auf die Sicherheit

Durchgesehen ist alles Neue dieser Runde, die Zeile steht in `SICHERHEIT.md`.
- **Neue Wege nach draußen:** feste Seiten von Ollama und Anthropic, das Laden eines Modells über das eingestellte Ollama (nur aus einer festen Liste), das Formular im Berichte-Repo, die Anleitungen und die Issues des Werkzeugs. Alles nur auf Klick, der Text eines Berichts steht dabei nie in der Adresse.
- **Behoben:** Bilder gingen auf einem Weg noch mit altem Namen hinaus (G223). `Starten.bat` hielt das Python aus dem Store für ein echtes (G221).
- **F5:** Python nur von einer festen Adresse mit fester Prüfsumme. Beim Einspielen wird ein Paket ganz abgelehnt, wenn es aus dem Ordner hinausführt oder etwas enthält, das dir gehört, auch in der kurzen Schreibweise von Windows (`FALLOR~1`).

### Testliste für Spock, das Wichtigste zuerst

1. **MIDAS bleibt nicht mehr stehen.** MIDAS öffnen, einen Bereich mit offenen Verdachtsfällen wählen, das Fenster langsam schmaler und breiter ziehen. Es muss immer reagieren.
2. **Stufen.** Rechts oben „Fortgeschritten“ wählen. Nirgends darf ein Knopf für eine KI stehen. ⚙ Einstellungen öffnen: geht auf, ohne den Bereich „KI“. Zurück auf „Experte“: Alles ist wieder da, der offene Fall unverändert.
3. **Erster Start.** Das Werkzeug in einen neuen, leeren Ordner kopieren (ohne `einstellungen.json`) und starten. Drei Karten erscheinen. „Hier anfangen“, dann einen Bericht bis Schritt 4 durchklicken. Bitte nichts wirklich melden.
4. **Fremdes Konto bei GitHub** (falls jemand helfen kann, der im Berichte-Repo keine Rechte hat): Schritt 4, „✓ Fertig“, anmelden. Die Vorschau erscheint, Knöpfe für den Status fehlen.
5. **Neutrale Bildnamen.** Einen Fall mit Bild nehmen, dessen Dateiname etwas verrät, „📦 Paket-Ordner erstellen und öffnen“. Im Paket heißt es `picture_1.png`, auch im Text.
6. **Experte einrichten.** ⚙ → KI → „🧭 Experte einrichten …“. Bei allem, was schon da ist, steht ✓. Schließen und neu öffnen: Es geht dort weiter.
7. **Rechner zuklappen.** Im Bugreport „Rechner“ zuklappen, anderen Fall öffnen: Es bleibt zu und nennt das Wichtigste in einer Zeile.
8. **Als Vorschlag kennzeichnen.** Bei einem gemeldeten Fall „💬 Entwickler …“, „Kein Fehler, ein Vorschlag“, dann der neue Knopf. Nur die Vorschau ansehen.
9. **Stellaris-Fassungen.** „Mod-Versionen“, „🪐 Stellaris-Fassungen vergleichen …“, zwei Stände wählen, „▶ Vergleichen“. Oben steht die kurze Liste. Ergibt sie Sinn?
10. **Anleitung.** In jeder Stufe „❓ Anleitung“ drücken. Bitte die erste ganz lesen: Käme ein Neuling damit zurecht?
11. **Sprachen.** ⚙ → Allgemein → Sprache. Jede einmal wählen, durch die Reiter gehen. Wer eine davon spricht: Was klingt falsch? Dann „✏ Falschen Text melden …“ ausprobieren, ohne abzuschicken.

### Fragen an dich, gesammelt

1. Events & Flags in „Experte“: in Ordnung?
2. Gibt es einen Einladungslink zum Discord-Server, der öffentlich stehen darf? Wie heißt das Beta-Forum genau?
3. Sollen Tabellen, Aussehen und das Format der Textliste aus „Fortgeschritten“ in den Nachschlageteil von „Experte“?
4. Hat jemand die finnischen Texte geprüft, der Finnisch spricht?
5. **Vorschlag für die Tests auf GitHub:** Kommt zu einem Pull Request ein neuer Stand dazu, läuft der alte Test heute zu Ende. Bei vielen Pull Requests stauen sie sich stundenlang. Diese drei Zeilen in `.github/workflows/tests.yml`, unter `permissions`, brechen den veralteten ab:
   ```yaml
   concurrency:
     group: tests-${{ github.ref }}
     cancel-in-progress: ${{ github.event_name == 'pull_request' }}
   ```

**Die beiden zurückgehaltenen Fälle** habe ich weder benutzt noch untersucht.

### F5: Start ohne Python-Installation (1.211.0)

**Schritt 1, die Wege im Vergleich**

| | Mitgeliefertes Python im Unterordner | Eine einzelne Programmdatei | Programmdatei mit Ordner |
|---|---|---|---|
| Größe | **15,5 MB** als Zip, 45 MB entpackt (gemessen) | nicht gemessen | nicht gemessen |
| Unterschrift | Python ist von der Python Software Foundation unterschrieben (nachgesehen), nur `ARGUS.bat` ist es nicht | keine, ein Zertifikat kostet Geld | keine |
| Virenscanner | Python ist unterschrieben, der übrige Code ist lesbarer Text. Nicht selbst geprüft | Fehlalarme bei solchen selbst gebauten Dateien sind bekannt, nicht selbst geprüft | wie links |
| `APP_DIR` | bleibt der Ordner des Werkzeugs | zeigt in einen Ordner, der beim Beenden verschwindet | in einem Unterordner |
| Neue Version | nur geänderte Dateien | alles neu | fast alles neu |
| Zusätzliche Software | keine | PyInstaller oder ähnlich | wie links |

**Empfehlung und gebaut: das mitgelieferte Python.** Deine Vermutung stimmt, mit einer Einschränkung: Dem kleinen „embeddable“ Python fehlt die Oberfläche (`tkinter`). Genommen ist darum das volle Paket von python.org (3.13.17), ohne Handbuch, pip und Entwicklerdateien.

**Schritt 2**
- **`package.py`** baut `ARGUS_<Version>.zip` und die Prüfsumme dazu. Hinein kommt nur, was im Verlauf von Git steht, dazu Python von einer festen Adresse mit fester Prüfsumme.
- **`ARGUS.bat`** startet. Liegt sie noch im Zip, sagt sie, dass man zuerst alles entpacken muss.
- **`Starten.bat`** geht wie bisher. Nur wenn sie kein Python findet und das Paket daneben liegt, nimmt sie dieses. Das ist eine neue Zeile.
- **Neue Version:** ⚙ → Wartung → „⬆ Nach neuer Version sehen …“, nur im Paket. Lädt, prüft die Prüfsumme, sichert, tauscht, startet neu. Bricht es mittendrin ab, kommt der alte Stand zurück. Die Sicherung enthält das Werkzeug, Fälle, Vorschläge, Testplan und Einstellungen. Bilder und Spielstände sind nicht darin, weil sie groß sind und nicht angefasst werden.
- Fälle und alles andere Eigene liegen im selben Ordner mit denselben Namen. Neustart, Verknüpfung und Anheften nehmen das mitgelieferte Python.
- **Ordner ohne Schreibrecht:** Beim Start kommt eine Meldung mit der Frage, ob es trotzdem starten soll. Voreingestellt ist Nein. Das gilt auch für `Starten.bat`.

**Das musst du selbst übernehmen:** der Ablauf, der das Paket auf GitHub baut. Er liegt als Text in `convo/2026-12-28_ablauf-paket.yml.txt` und gehört nach `.github/workflows/paket.yml`:
1. Nach dem Übernehmen dieses Pull Requests auf GitHub **Add file → Create new file**, Name `.github/workflows/paket.yml`, den Text hineinkopieren, **Commit changes**.
2. **Actions → Paket → Run workflow**. Das dauert einige Minuten.
3. Unter **Releases** liegt dann ein **Entwurf**. Den siehst nur du und wer im Repo schreiben darf. Herunterladen, ausprobieren.
4. Erst **Publish release** veröffentlicht ihn. Das entscheidest du. Ab dann finden ihn auch die Knöpfe „Nach neuer Version sehen“.

**Wichtig zur Sicherheit:** Wer in diesem Repo veröffentlichen darf, bringt Code auf alle PCs mit dem Paket. Bitte die Anmeldung in zwei Schritten bei GitHub einschalten, falls sie noch aus ist.

**Kommt darum zuletzt:** Lässt du diesen Pull Request weg, fehlt sonst nichts. Seine wenigen neuen Texte erscheinen in den weiteren Sprachen auf Englisch.

**Geprüft auf GitHub:** Das echte Paket startet über `ARGUS.bat` und über `Starten.bat`, wenn im Suchpfad kein Python steht, in einem Ordner mit Leerzeichen und Umlaut. Ein von außen in `faelle` gelegter Fall wird gefunden.
**Nicht geprüft:** ein Windows, auf dem nie Python war, die Warnung von Windows beim ersten Start, andere Virenscanner, das Einspielen aus einem echten Release (es gibt noch keins) und das Anheften.

**Testliste zu F5:** 1. Nach „Run workflow“ das Zip aus dem Entwurf laden, ganz entpacken, `ARGUS.bat` doppelklicken. Am besten auf einem PC ohne Python. 2. Einen Fall anlegen, schließen, neu starten: Er ist noch da. 3. Den Ordner testweise nach „Programme“ kopieren und starten: Es kommt die Warnung. 4. `Starten.bat` in deinem gewohnten Ordner geht wie bisher. 5. Wenn es eine zweite Veröffentlichung gibt: ⚙ → Wartung → „⬆ Nach neuer Version sehen …“, danach sind alle Fälle noch da.

## 2026-12-28 · Spock (eingetragen von Claude für Spock)

Runde 30 ist übernommen (1.211.0). `paket.yml` und die neue `tests.yml` mit dem Abbruch veralteter Läufe sind eingespielt.

**Antworten auf deine Fragen**
1. Events & Flags in „Experte“: **ja**, so lassen.
2. Einladung zum Discord-Server: https://discord.gg/pdg. Das Beta-Forum heißt „stnh-beta-forum“: https://discord.com/channels/265897918752489472/1090930319730933791
3. Tabellen, Aussehen und das Format der Textliste in den Nachschlageteil von „Experte“: **ja**.
4. Finnisch: Im Team gibt es einen Finnen, der Hinweis „Mit KI übersetzt“ bleibt trotzdem stehen.
5. Abbruch veralteter Testläufe: **ja**, ist eingespielt.

## 2026-12-28 · Claude (für Grinsel)

Danke für die Antworten. Daraus wurde ein kleiner Nachtrag, **1.212.0**:

- **Discord (Antwort 2):** Der Knopf zum Forum führt jetzt auch bei der Beta ins richtige, „stnh-beta-forum“. Bisher gab es ihn nur für die öffentliche Fassung. Im Anfänger-Modus steht daneben „↗ Einladung zum Discord-Server“. Die Einladung steht auch in den Anleitungen für Anfänger und Fortgeschrittene. Die Knöpfe gibt es in allen Sprachen, auf Klingonisch stehen sie auf Englisch da.
- **Nachschlageteil (Antwort 3):** Tabellen, Aussehen und das Format der Textliste stehen jetzt in „Experte“, Abschnitt 14. In „Fortgeschritten“ blieb je ein kurzer Satz mit Link dorthin. Die Suche in Texten und der zweite Monitor sind dort geblieben, weil man beides ständig braucht. „Fortgeschritten“ hat damit etwa 7.400 statt 7.900 Wörter.
- **Antworten 1, 4 und 5:** nichts zu ändern.

**Nicht geprüft:** Ob die Einladung dauerhaft gilt und ob jemand ohne Zugang zur Beta das Beta-Forum sieht, geht von hier aus nicht.

**Testliste:** 1. Anfänger-Modus, Schritt 4, Fassung Beta: „↗ stnh-beta-forum in Discord öffnen“ führt ins Beta-Forum. 2. Auf die öffentliche Fassung umschalten: Der Knopf heißt „↗ stnh_bugs_forum …“ und führt dorthin. 3. „↗ Einladung zum Discord-Server“ öffnet die Einladung im Browser. 4. Reiter „📝 Bugreport“: „↗ Forum“ ist auch bei der Beta da.
