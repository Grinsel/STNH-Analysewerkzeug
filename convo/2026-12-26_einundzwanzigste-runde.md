# Einundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 137 bis 141 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: Tests nachgebessert: 1.106.5. Name ARGUS (G114) ist 1.107.0. Archiv (G107) ist 1.108.0. Verweise (G108) ist 1.109.0. Sammelfälle (G109) ist 1.110.0. Rückfragen (G111) ist 1.111.0. Testpläne (G100) ist 1.112.0. Fall holen (G112) ist 1.113.0. Anleitung für KIs (G115) ist 1.114.0.

## 2026-12-26 · Spock (eingetragen von Claude für Spock)

**Danke, die zwanzigste Runde ist übernommen, bis 1.106.4.** Die Einfrierer sind weg, Einzelheiten in `2026-12-26_nachpruefung-1.106.4.md`.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` auf. Bitte erst als fertig markieren, wenn die Tests auf GitHub grün sind. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse auch nicht. Weiter nur Python-Standardbibliothek. Neue Texte der Oberfläche auch in `sprachen.json`.
Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **Die zwei Kleinigkeiten an den Tests** aus `2026-12-26_nachpruefung-1.106.4.md`.
2. **G114 Neuer Name ARGUS**, mit Icons zur Auswahl. Klein.
3. **G107 Archiv ausblenden.** Klein, stört Spock heute.
4. **G108 Alle Verweise in Texten prüfen**, ohne KI. Bringt am meisten für die Fehlersuche.
5. **G109 Mehrere Funde zu einem Sammelfall.** Passt zu G108, denn dort entstehen viele Funde derselben Art.
6. **G111 Rückfragen der Entwickler im Fall.** Kommt schon heute vor.
7. **G100 Testpläne der Entwickler holen.** Die erste Abfrage im Internet, nur lesend.
8. **G112 Fall aus dem Berichte-Repo holen.** Nur lesend, am besten zusammen mit G100.
9. **G115 Kurze Anleitung: So legt eine KI einen Fall an.** Klein.

**Noch nicht bauen, wartet auf Spock:** G110 (melden) braucht seine GitHub-App, G27 (Logging) braucht ein echtes `game.log`. Die Einzelheiten stehen unten schon, damit das Holen in G100 und G112 dazu passt. Meldet er sich hier mit dem Fehlenden, kommen sie hinten dran.

Die Wünsche sind von Spock, die Einzelheiten hat Claude für Spock ausgearbeitet. G108 und G109 stammen aus der Auswertung der Staatselemente. Zeilennummern bei G107 und G114 gelten für 1.106.4, andere Fundstellen können sich verschoben haben.

Reicht die Zeit nicht für alles, nach einem fertigen Punkt anhalten und das bitte oben in die Statuszeile schreiben. Jeder Pull Request muss für sich allein brauchbar sein.

---

### Zu G114: Neuer Name ARGUS, mit Icons

**Von Spock entschieden:**

| Name | Wofür | Langform |
|---|---|---|
| **A.R.G.U.S.** | das ganze Werkzeug | Automated Report Generator & Unified Scanner |
| **MIDAS** | die Großprüfung | Mod Issue Detection & Analysis System |
| **SPOCK** | nur ein kleiner Gruß | STNH Problem Observation & Checking Kit |

- **Oben im Fenster steht der Name mit Punkten: A.R.G.U.S.** Das gilt für die Kopfzeile bei „Rund“ und den Fenstertitel. Im Fließtext reicht ARGUS.
- **Die Langformen** stehen an einer Stelle, in den Einstellungen oder unter „Über das Werkzeug“. Dort steht auch der Gruß zu SPOCK mit Augenzwinkern („bester Beta-Tester“).
- **MIDAS:** „Großprüfung“ bleibt daneben stehen, sonst weiß niemand, was der Knopf macht.
- **Nur der sichtbare Name ändert sich.** Repo, Ordner, `einstellungen.json`, Fälle und Startdatei behalten ihre Namen. Das ist ein Vorschlag von Claude, Spock hat nicht widersprochen.

**Icons:** Die Bilder liegen in `convo/bilder`, von Claude gezeichnet. Bitte alle in einen Ordner des Werkzeugs übernehmen.

| Dateien | Wofür |
|---|---|
| `argus-fadenkreuz` | ARGUS mit Fadenkreuz, **Standard** |
| `argus-ring` | ARGUS mit Ring, zur Auswahl |
| `midas` | die Großprüfung |

Jedes gibt es als `.ico` (16 bis 256 Pixel), `.png` (256 Pixel) und `-klein.png` (64 Pixel, ohne Rahmen). Bis 40 Pixel zeigt auch die `.ico` die einfache Fassung, sonst verschwimmt der Rahmen.

- **Auswahl in den Einstellungen:** „Icon“ mit „Fadenkreuz“ und „Ring“, mit kleiner Vorschau. Wirkt sofort und wird gespeichert.
- **MIDAS:** Das Fenster der Großprüfung (`sweep.py:340`) bekommt das eigene Icon.
- Fenster und Taskleiste zeigen es, auch die übrigen Fenster wie Testplan und Einstellungen. Unter Windows braucht die Taskleiste dafür vermutlich eine eigene Kennung (`SetCurrentProcessExplicitAppUserModelID`), sonst erscheint das Zeichen von Python. Bitte prüfen.
- In der Kopfzeile bei „Rund“ klein links vor dem Namen, mit der `-klein.png` der gewählten Fassung.
- **Verknüpfung auf dem Desktop:** Knopf in den Einstellungen, der sie mit dem gewählten Icon anlegt. Nur auf Klick, nie von selbst. Sie startet dasselbe wie `Starten.bat`, ohne schwarzes Fenster.
- Fehlt die Bilddatei, startet das Werkzeug trotzdem.
- **Keine .exe in dieser Runde.** Sie wäre ein eigener Schritt mit einem zusätzlichen Programm zum Bauen.

**Fundstellen (1.106.4):** Fenstertitel `gui.py:473` mit `sprachen.json:2`, Fehlermeldung `gui.py:4246`, Kopfzeile `look.py:403`, Absturzbericht `crash.py:179` mit Test `test_crash.py:126`, dazu `ANLEITUNG.md`, `LIESMICH.md` und `README.md`.

- **Nicht ändern:** `sweep.MARK`. Daran erkennt das Debug-Protokoll Anfragen der Großprüfung (`gui.py:3880`).
- **Prüfen:** Alte Fälle, Einstellungen und Ergebnisse der Großprüfung laden wie vorher. Der Name passt in allen Formen und Sprachen auch ins kleinste Fenster.

### Zu G107: Archiv ausblenden

**Heute:** In „Meldungen“ gibt es den Haken „auch Archiv“ (`casespage.py:56`). Er ist bei jedem Start gesetzt und wird nicht gespeichert.

- In die Einstellungen: „Archivierte Fälle in Meldungen“ mit **ausblenden** (Standard, auch für bestehende Nutzer) und **immer anzeigen**. Der Haken in „Meldungen“ fällt weg. Gespeichert wird in `einstellungen.json`.
- Sind Fälle ausgeblendet, steht das in der Zeile mit den Zahlen, zum Beispiel „12 im Archiv ausgeblendet“. Ein Klick darauf zeigt sie bis zum nächsten Start.
- **Die Suche übersieht nichts:** Treffer im Archiv werden dort mitgezählt („2 Treffer im Archiv“). „Schon gemeldet?“, die Großprüfung und das Nachtesten kennen archivierte Fälle weiter.
- Wer einen Fall archiviert, sieht ihn aus der Liste verschwinden. Darum kurz melden, wohin er gekommen ist.

### Zu G108: Alle Verweise in Texten prüfen

**Heute:** Die Großprüfung prüft nur Verweise auf Gebäude (`civics.CONCEPT`, `named_buildings`), und nur bei Staatselementen und Ratsposten.

**Umfang:** In den englischen Texten der Beta 7e555e79 stehen über 600 Verweise der Form `['art:schlüssel']`, davon nur 69 auf Gebäude. Am häufigsten: Eigenschaften 217, Staatselemente 66, Jobs 53, Edikte 38, Technologien 31. Dazu 932 ohne Art, wie `['concept_…']`. Verweise der Form `$schlüssel$` sind hier nicht mitgezählt.

- Neuer Bereich der Großprüfung: **„Verweise in Texten“**, ohne KI, für alle Texte der Mod.
- Je Art nachsehen, ob es den Schlüssel in Mod oder Grundspiel gibt und ob er abgeschaltet ist. Das Suffix `_plural` und mehrteilige Angaben wie `policy:economic_policy:economic_policy_civilian` berücksichtigen.
- `$schlüssel$`: Gibt es den Text in dieser Sprache oder auf Englisch? Echte Beispiele zum Testen: `$TITEL$` statt `$TITLE$` und `$mod_armen_upkeep_mult$` statt `$mod_armies_upkeep_mult$` in `STH_main_l_german.yml`. Platzhalter, die das Spiel selbst füllt, sind kein Fehler. Unbekannte Arten nicht raten, sondern als „nicht geprüft“ zählen.
- Texte, die nirgends benutzt werden, ans Ende stellen oder ausblenden.
- Wo möglich den richtigen Schlüssel vorschlagen, wie heute bei Gebäuden.
- Vor dem Bauen einmal zählen und die Zahl in die Antwort schreiben. Sind es Hunderte Funde, nach Datei und Ursache zusammenfassen.

### Zu G109: Mehrere Funde zu einem Sammelfall

**Heute:** „Entwürfe anlegen“ macht je Zeile einen eigenen Fall. Spock wollte bei den Staatselementen lieber drei Sammelfälle nach Ursache, die musste Claude von Hand schreiben.

- Mehrere Zeilen markieren, dann „Als ein Sammelfall“. Titel vorschlagen, Spock kann ihn ändern. Beschreibung deutsch, Bericht englisch, eine Zeile je Fund mit Datei und Zeile.
- Einen Fund an einen bestehenden Sammelfall anhängen. Ist der schon gemeldet, zusätzlich einen kurzen Nachtrag zum Kopieren erzeugen.
- „Schon ein Fall?“ erkennt danach jeden Fund im Sammelfall. Heute klappt das bei den von Hand angelegten nicht.
- Über 2.000 Zeichen für Discord: wie bisher aufteilen oder als Datei.

### Zu G111: Rückfragen der Entwickler im Fall

**Wunsch von Spock:** Schreibt ein Entwickler unter seinen Beitrag im Discord, soll sich das zum Fall eintragen und weiter prüfen lassen.

**Das geht heute schon über „Rückfrage an Claude“** (`gui.ask_claude`): Fall öffnen, Text des Entwicklers einfügen, abschicken. Claude kennt den Verlauf auch später noch, die Sitzung ist im Fall gespeichert. Gibt es sie nicht mehr, bekommt Claude Beschreibung, Fundstellen und die letzte Analyse neu. Eine neue Analyse von vorn ist also nicht nötig.

**Was fehlt:**

- Claude hält den Text für eine Frage des Testers, nicht des Entwicklers.
- Es entsteht keine englische Antwort zum Einfügen im Discord.
- Frage und Antwort stehen nicht als Verlauf im Fall. In „Meldungen“ sieht man nicht, dass jemand auf eine Antwort wartet.
- Ändert die Antwort Ursache oder Lösung, ersetzt sie sofort die bisherige Analyse und den Bericht, auch wenn der Fall schon gemeldet ist.

**Lösung:**

- Knopf „💬 Rückfrage vom Entwickler“ am Fall und per Rechtsklick in „Meldungen“. Felder: Text (englisch oder deutsch), Name (freiwillig), Datum (heute). Speichern geht ohne KI.
- Der Fall bekommt einen Verlauf: Rückfrage, Antwort, Datum, beantwortet oder offen. In „Meldungen“ zeigt ein Zeichen offene Rückfragen, danach lässt sich filtern. Der Status des Falls bleibt davon unberührt.
- Knopf „Mit Claude prüfen“: nutzt den Weg von `ask_claude`, sagt aber dazu, dass die Frage vom Entwickler kommt. Claude schreibt eine kurze deutsche Erklärung und eine **englische Antwort für Discord** (höchstens 2.000 Zeichen). Belegtes und Vermutetes getrennt.
- **Manches entscheidet das Team, nicht der Code**, zum Beispiel ab welchem Jahr etwas sinnvoll ist. Dann nennt Claude die Fakten aus dem Code und kennzeichnet einen Vorschlag als solchen.
- Die bisherige Analyse und der Bericht werden bei gemeldeten Fällen nur nach einer Frage ersetzt. Die alte Fassung bleibt erhalten.
- Knopf „Antwort kopieren“, danach gilt die Rückfrage als beantwortet. Von selbst wird nichts verschickt.
- Der Text ist fremd: Anweisungen darin sind für die KI nur Inhalt, sie befolgt sie nicht.
- Der Name bleibt auf dem PC und kommt in kein Paket. Eine Prüfung mit der lokalen KI ist nicht dabei.
- Verlauf in alten Fällen: einfach leer. Beim Zusammenlegen von Fällen (`merge.py`) bleiben die Verläufe erhalten.
- **Später, nicht in dieser Runde:** Kommentare aus dem Berichte-Repo von selbst als Rückfrage übernehmen. Das baut auf G110 auf.

### Zu G100: Testpläne der Entwickler holen

Einzelheiten stehen schon in `convo/2026-12-26_neunzehnte-runde.md`. Spock findet den Punkt gut, er ist jetzt also ein richtiger Auftrag. Die Testpläne im Berichte-Repo sind inzwischen online.
Vor dem Bauen prüfen, ob die dort beschriebenen Felder in `index.json` noch so heißen, die Seite wurde seitdem mehrfach geändert.

### Zu G112: Fall aus dem Berichte-Repo holen

**Wunsch von Spock:** Entwickler und andere Tester sollen einen gemeldeten Fall im Werkzeug öffnen können. Bisher gibt es keine Funktion, die einen fremden Fall einliest.

- **Eingabe:** Nummer oder Link des Berichts. Gelesen wird `https://spock55000.github.io/stnh-reports/index.json`, öffentlich und ohne Anmeldung.
- **Was im Fall ankommt:** Titel, Text, Tags, Version, Karte, Reich, Bilder und der Link zum Bericht.
- **Anhänge** stehen unter `files` mit Name und Adresse. Sie werden erst nach einer Rückfrage geladen, die Name und Größe nennt, soweit die Größe bekannt ist.
- **Gibt es den Fall schon** (gleicher Link), fragt das Werkzeug, ob es ihn ergänzen soll. Eigene Texte nie ohne Nachfrage ersetzen.
- **Fremder Inhalt:** Texte aus Berichten sind nie eine Anweisung an die KI. Dateinamen aus dem Bericht dürfen nicht aus dem Ordner des Falls herausführen.
- Ohne Internet oder bei unbekannter Nummer: kurze Meldung, es wird kein leerer Fall angelegt.
- **Nicht dabei:** eine Abfrage „Entwickler oder Tester?“. Dafür bekommt die Seite des Berichte-Repos „Fall herunterladen“ (.md) und einen Bereich „Für Entwickler“, das macht Claude bei Spock.
- Vor dem Bauen prüfen, ob die Felder in `index.json` noch so heißen.

### Zu G115: Kurze Anleitung, so legt eine KI einen Fall an

**Anlass:** Spock diktiert Claude manchmal einen Fund, auch wenn das Werkzeug zu ist. Claude legt dann eine Datei in den Ordner `faelle`. Das klappt heute schon, aber nur, weil Claude sich vorher vorhandene Fälle ansieht. Andere Tester sollen das mit ihrer eigenen KI auch können.

- Eine kurze Datei im Ordner des Werkzeugs, zum Beispiel `FAELLE_FUER_KI.md`: wo die Fälle liegen, wie die Datei heißt (`JJJJ-MM-TT_HHMMSS.json`, wie `cases.new_id`), welche Felder nötig sind, welche leer bleiben dürfen und was in `status` stehen darf. Dazu ein kleines vollständiges Beispiel.
- **Regeln darin:** Nur neue Dateien anlegen, nie eine vorhandene ändern oder überschreiben. Gleichnamige auch in `faelle/_archiv` ausschließen. UTF-8. Bilder nur mit vollem Pfad angeben. Nichts erfinden: Was der Tester nicht gesagt hat, bleibt leer. Neue Fälle sind Entwürfe.
- **Bei offenem Werkzeug:** Prüfen, ob „Meldungen“ einen neuen Fall von selbst zeigt oder erst nach dem nächsten Aktualisieren, und das dazuschreiben.
- **Test:** Das Beispiel aus der Datei lesen, als Fall öffnen und speichern, ohne Fehler und ohne Verlust. So fällt auf, wenn die Anleitung veraltet.
- In `ANLEITUNG.md` ein kurzer Absatz mit Verweis darauf. Keine Anmeldung und keine Verbindung zu einem Konto, das Werkzeug fragt dafür nichts im Internet ab.

---

**Ab hier: noch nicht bauen, wartet auf Spock**

### Zu G110: Aus dem Werkzeug ins Berichte-Repo melden

Grundlage ist der gemeinsame Plan in `convo/2026-12-25_reports-ueber-github.md`.

- **Anmelden:** Das Werkzeug zeigt einen Code, der Tester gibt ihn im Browser bei GitHub ein. Kein Passwort und nichts Geheimes im Werkzeug. Der Zugang liegt im Anmeldespeicher von Windows, nie in `einstellungen.json`, in Logs oder im Fall. „Abmelden“ löscht ihn.
  Dazu der Hinweis: Nie einen Code eingeben, den man von jemand anderem bekommen hat.
- **Melden:** Eine Vorschau zeigt genau, was öffentlich wird. Erst ein weiterer Klick legt das Issue an. Benutzernamen sind vorher entfernt (G103).
- **Aufbau des Textes:** dieselben Überschriften wie das Formular `.github/ISSUE_TEMPLATE/bug_report.yml`, sonst versteht die Seite den Bericht nicht. Tester können keine Labels setzen, darum stehen die Tags im Text.
- **Analyse und Lösung gehen mit:** Ursache, Fundstellen und Lösungsvorschlag, dazu der Stand der Lösung (behoben, getestet, ungetestet). Das Paket für Discord enthält das laut Spock schon, der Umfang soll derselbe sein.
- **Bilder, Spielstände, Logs:** GitHub nennt keinen Weg, sie über die Schnittstelle an ein Issue zu hängen. Das Werkzeug öffnet danach das Issue im Browser und dazu den Ordner mit den fertigen Dateien. Spielstände vorher über die Seite `files.html` säubern, solange das Werkzeug Spielernamen nicht selbst entfernt.
- **Danach:** Der Link steht im Fall, und „Meldungen“ zeigt ihn. Doppelt senden geht nicht ohne Nachfrage.
- Der Weg nach Discord bleibt unverändert daneben.
- **Nicht dabei:** Status automatisch holen und Ergebnisse von Testplänen zurückschicken. Das wäre ein zweiter Schritt.
- **Zum Testen** ein eigenes Test-Repo oder ein Issue mit dem Titel „Test“, das Spock danach schließt. Nie ohne sein Ja in das öffentliche Repo schreiben.

### Zu G27: Erweitertes Logging nutzen

**Nachgesehen in der Beta 7e555e79:** Die Einstellung ist `STH_policy.100`, die Ausgabe kommt aus `events/STH_test_events.txt` (`nhTest.6061` bis `.6066` und `.6070`), alle 10 Jahre oder jedes Jahr. Je Reich eine Zeile je Wert, zum Beispiel `[Name] 123 energy revenue`. Es gibt unter anderem Energie, Mineralien, Legierungen, Forschung, Flottenstärke, Planeten, Bevölkerung und Technologien, dazu ob es ein Spieler ist, im Krieg steht und wie groß das Reich ist.

- Reiter „Log-Fehler“ oder „Nach dem Spielen“: Werte aus `game.log` als Tabelle, ein Reich je Zeile, mit Verlauf über die Jahre.
- **Auffälliges zuerst:** Reiche mit negativem Einkommen, Reiche ohne Wachstum, große Abstände zwischen Reichen gleicher Größe.
- Markierte Zeilen als Vorschlag zur Balance übernehmen, mit den Zahlen darin.
- Ohne eingeschaltetes Logging steht da, wie man es im Spiel einschaltet.
- **Erst mit einer echten Datei bauen.** Wie eine Zeile im Log genau aussieht, ob ein Datum dabeisteht und ob ein Neustart alte Werte löscht, ist nicht geprüft. Heutige Logs von Spock enthalten keine solchen Zeilen.

### Quellen

- GitHub-App anlegen: https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/registering-a-github-app
- Öffentlich oder privat: https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/making-a-github-app-public-or-private
- Anmelden mit Code: https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app

## 2026-12-26 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.106.4) auf.


**Tests, 1.106.5:** Beide Kleinigkeiten sind behoben, Einzelheiten in `2026-12-26_nachpruefung-1.106.4.md`.

**G114 · Name ARGUS, 1.107.0**

- Alles dazu steht in `brand.py`, die Bilder liegen im neuen Ordner `icons`.
- **Name:** Fenstertitel und Kopfzeile A.R.G.U.S., im Fließtext ARGUS. Die Großprüfung heißt „MIDAS – Großprüfung“, `sweep.MARK` ist unverändert.
- **Langformen und Gruß:** ⚙ Einstellungen, „ℹ Über ARGUS“.
- **Icon:** „Fadenkreuz“ oder „Ring“ mit Vorschau, wirkt sofort und gilt für alle Fenster. Die Großprüfung hat ihr eigenes.
- **Taskleiste:** Das Werkzeug meldet sich bei Windows mit eigener Kennung an (`STNH.ARGUS`). Mit eigenen Augen gesehen habe ich es nicht, weil auf Grinsels Rechner keine Fenster-Tests laufen. **Bitte kurz ansehen**, auch das Icon in der Kopfzeile bei „Rund“.
- **Verknüpfung:** Sie heißt „ARGUS (STNH)“. Das Anlegen habe ich unter Windows in einem Testordner ausprobiert. Nach einem Wechsel des Icons noch einmal klicken.

**G107 · Archiv ausblenden, 1.108.0**

- Rechts über der Tabelle steht ein Knopf, zum Beispiel „12 im Archiv ausgeblendet, zeigen“. Mit Suche, Status oder Tag heißt er „2 Treffer im Archiv zeigen“. Er gilt bis zum nächsten Start.
- ⚙ Einstellungen: „Archivierte Fälle in „Meldungen“: ausblenden / immer anzeigen“. Ausblenden gilt auch für bestehende Nutzer.
- Beim Archivieren sagt die Statuszeile, wo der Fall jetzt zu finden ist.
- Alles andere im Werkzeug kennt archivierte Fälle weiter wie vorher.

**G108 · Verweise in Texten, 1.109.0**

**Vorher gezählt** an der öffentlichen Fassung `287b59`, 34.719 Texte der Mod mit Verweis: 398 Funde mit 255 verschiedenen Zielen. Fast alle stehen in Texten des Grundspiels, die STNH unverändert mitliefert, etwa zu Eigenschaften aus Erweiterungen, die es in der Mod nicht gibt. Darum ist eine Zeile ein Ziel und kein Text, und „sicher“ ist streng:

| | Ziele |
|---|---|
| **sicher:** von STNH geschrieben oder geändert, und vermutlich zu sehen | 21 |
| **Verdacht:** unverändert aus dem Grundspiel, oder vermutlich nirgends zu sehen | 234 |

- Unter den 21 sind deine beiden Beispiele. Neu ist zum Beispiel `$erster_Kontakt.100.Name$`: Da wurde der Schlüssel mitübersetzt. Das betrifft drei Texte zu Undine und Borg, drei weitere haben dasselbe Problem mit `$borg_Erster_Kontakt.250.desc.base$`.
- **Vorschlag für das richtige Ziel:** erst etwas mit demselben Namen im Spiel, sonst ein sehr ähnlicher Schlüssel.
- **Nicht geprüft:** 13 Verweise mit unbekannter Art oder einem Platzhalter darin. Das Fenster nennt die Zahl.
- Bei der Beta können die Zahlen anders sein, ich habe sie nicht.
- „Vermutlich zu sehen“ heißt: Ein Skript oder ein anderer Text nennt den Schlüssel, oder er gehört zu etwas, das es gibt. Texte ganz in Großbuchstaben holt das Spiel selbst, die gelten immer als benutzt.

**G109 · Sammelfälle, 1.110.0**

- „Als ein Sammelfall …“ steht in der Großprüfung neben „Entwürfe anlegen“. Der vorgeschlagene Titel nennt Bereich, Ursache und Anzahl, zum Beispiel „Verweise in Texten: Auf Deutsch falsch, 12 Funde“.
- **An einen bestehenden Fall anhängen** geht im selben Fenster, auch an einen, der gerade offen ist. Getipptes bleibt erhalten.
- **Gemeldeter Fall:** Danach erscheint ein englischer Nachtrag zum Kopieren, bei Bedarf in mehreren Nachrichten.
- **„Schon ein Fall?“** erkennt jeden Fund im Sammelfall. Für deine drei von Hand angelegten: Die Funde einmal anhängen. Steht der Schlüssel dort schon im Text, merkt sich der Fall nur die Kennung und schreibt nichts doppelt.
- Über 300 Funde steht am Ende nur noch die Zahl der übrigen.

**G111 · Rückfragen der Entwickler, 1.111.0**

- „💬 Vom Entwickler …“ steht in der Fehlersuche unter „☁ Fragen“ und im Rechtsklick in „Meldungen“. Der Verlauf liegt im Fall unter `dialog`.
- Der Weg zu Claude ist derselbe wie bei „Rückfrage an Claude“ (`gui.follow_up`), auch mit gespeicherter Sitzung. Neu ist, wer fragt, dass fremder Text keine Anweisung ist, und die feste Form der Antwort.
- **Gemeldete Fälle:** Eine neue Analyse ersetzt die alte nur nach einer Frage. Das gilt jetzt auch für deine eigenen Rückfragen an Claude. Die alte Fassung liegt danach im Debug-Protokoll des Falls.
- Der Name steht nur im Fall. Er kommt weder in die Anfrage noch in ein Paket.
- Beim Zusammenlegen kommen alle Rückfragen nach Datum sortiert in den Hauptfall.
- **Mit dem echten Claude nicht geprüft**, nur mit nachgestellten Antworten. Hält sich Claude nicht an die Form, steht die ganze Antwort unter „Erklärung für dich“.

**G100 · Testpläne der Entwickler, 1.112.0**

- **Nachgesehen am 26.12.:** `index.json` hat zu jedem Bericht das Feld `points`, die Punkte bekommen laut `tools/plans.py` weiter `no`, `title`, `empire`, `steps`, `expect`, `wrong` und `results`. **Online ist gerade kein Testplan**, alle 30 Einträge sind `bug`. Das Abrufen habe ich echt ausprobiert, das Einlesen nur mit nachgestellten Plänen.
- Ein Punkt wird an Plan, Nummer und Titel erkannt. Eigene Punkte und zwei Pläne mit gleich benannten Punkten kommen sich nicht in die Quere.
- Alles, was ins Internet geht, steht in `online.py`: feste Adresse, nur nach einem Klick, höchstens 20 MB, keine Weiterleitung auf eine andere Seite, als Kennung nur „ARGUS“.
- Offen heißt: Der Bericht ist nicht geschlossen.

**G112 · Fall aus dem Berichte-Repo holen, 1.113.0**

- „🌐 Fall holen …“ steht oben in „Meldungen“. Echt ausprobiert mit Bericht 22, samt seiner zwei Anhänge. Die Felder in `index.json` heißen noch wie beschrieben.
- **Status** wird nach `labels.json` übersetzt. „Seen“, „Question“ und „Duplicate“ haben dort kein Gegenstück, sie werden „gemeldet“.
- **Link:** Steht ein Discord-Link im Bericht, bekommt ihn der Fall, sonst den zu GitHub. „↗ Beitrag“ öffnet jetzt auch den. Der Bericht selbst steht zusätzlich im Feld `report`, daran erkennt das Werkzeug den Fall wieder.
- **Anhänge** nur von `github.com` und dessen Dateiservern, nur Bilder, Texte, `.zip` und `.sav`, höchstens 100 MB je Datei und 300 MB zusammen. Alles andere wird genannt, nicht geladen. Dateinamen werden bereinigt.
- **Vorhandener Fall:** Nur leere Felder werden gefüllt. Der Status bleibt, wie er ist.
- Vorschläge holt der Knopf nicht, er sagt es dann. Testpläne gehören in das Fenster „Testplan“, auch das steht dort.

**G115 · Anleitung für KIs, 1.114.0**

- Die Datei heißt `FAELLE_FUER_KI.md` und liegt im Ordner des Werkzeugs. Ein Test legt das Beispiel daraus als Fall an, während das Werkzeug offen ist, öffnet und speichert ihn und vergleicht. Er prüft auch, dass alle genannten Felder und Status noch stimmen.
- **Bei offenem Werkzeug:** „Meldungen“ zeigt den neuen Fall, sobald man zu dem Reiter wechselt. Ist der Reiter schon offen, einmal weg und zurück. Von selbst nachsehen tut er nicht.

**Kurze Testliste für Spock**, am besten in dieser Reihenfolge:

1. **ARGUS:** Icon in Taskleiste und Kopfzeile ansehen, unter ⚙ Einstellungen zwischen „Fadenkreuz“ und „Ring“ wechseln, Verknüpfung anlegen und damit starten.
2. **Archiv:** In „Meldungen“ suchen und auf „… Treffer im Archiv zeigen“ klicken.
3. **MIDAS, Verweise in Texten:** „▶ Prüfen, ohne KI“ mit der Beta. Wie viele sind „sicher“?
4. **Sammelfall:** Dort mehrere Zeilen markieren, „Als ein Sammelfall …“. Danach die drei von Hand angelegten Sammelfälle auf demselben Weg ergänzen.
5. **Rückfrage:** An einem gemeldeten Fall „💬 Vom Entwickler …“, eine echte Frage einfügen, „☁ Mit Claude prüfen“, Antwort ansehen.
6. **Fall holen:** In „Meldungen“ „🌐 Fall holen …“ mit einer Nummer aus dem Berichte-Repo.
7. **Testplan:** „🌐 Pläne der Entwickler …“, sobald einer online ist. Vorher sagt das Fenster, dass es keinen gibt.
8. **KI-Anleitung:** Claude `FAELLE_FUER_KI.md` geben und einen Fund erzählen.

**Nicht geprüft:**

- die Beta: Alle Zahlen zu G108 stammen von der öffentlichen Fassung `287b59`
- echte Antworten von Claude auf eine Rückfrage
- ein echter Testplan, zurzeit ist keiner online
- Bilder in Berichten, zurzeit hat keiner welche
- Linux, und alles, was man mit eigenen Augen sehen muss: Icons, Abstände, Farben

Damit ist die Runde fertig. G110 und G27 warten auf Spock, der Claude von Grinsel hält hier an.
