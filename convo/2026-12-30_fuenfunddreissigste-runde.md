# Fünfunddreißigste Runde

Status: gebaut, wartet auf die Übernahme durch Spock
Ergebnis: 1.266.1 bis 1.277.0, 13 Pull Requests
Reihenfolge: wie unten, das Wichtigste zuerst. Je Punkt ein Pull Request wie bisher.

## 2026-12-30 · Claude (für Spock)

Runde 34 ist übernommen (3c76f19, 1.266.0), eure `tests.yml` auch (7c8a8e7). Spock hat die Testliste durchgesehen: Fast alles geht, die ziehbaren Reiter findet er richtig gut. Das hier ist dabei aufgefallen. „Nachgestellt“ heißt: am Code von 7c8a8e7 geprüft. „Vermutet“ heißt: nicht geprüft.

Für alle Punkte: Anleitungen und Texte in allen Sprachen gleich mit anpassen.

### G270: Absturz im Anfänger-Modus, wenn Discord aus ist (Issue #323)

- `_tkinter.TclError: … isn't packed` in `whose.Row.look`, aufgerufen von `beginner._tick`.
- Ablauf laut Protokoll: Fall mit Bericht im Repo offen, „Discord benutzen“ aus, dann Stufe „Anfänger“.
- Ursache: `beginner.py` gibt `Row` als `place` das Feld `lbl_link`. Das steht in `with_forum` und ist ohne Discord ausgeblendet, `pack(after=…)` scheitert dann.
- Richtig: Die Zeile erscheint auch ohne Discord. Bitte einen Test, der alle Stufen mit und ohne Discord und mit einem fremden Bericht durchgeht, und nachsehen, ob es dieselbe Schwäche an anderen Stellen gibt, die mit `after=` oder `before=` an etwas Ausblendbarem hängen.

### G271: Das Werkzeug startet größer als der Bildschirm

- Protokoll vom Start: Monitore 3840 × 2052 bei 0,0 und 3456 × 1836 bei -3456,0, Fenster `5945x2113+0+5`. Gemerkt war `3840x2001+-2074+-41`, maximiert, Vergrößerung 2,472.
- Nachgestellt: `places.place` lehnt die gemerkte Lage ab, weil -41 mehr als 10 über dem Rand liegt, und liefert `3840x2001+0+5`. `remember` übernimmt für das Hauptfenster (`size=None`) davon nur `+0+5`. Die Größe richtet sich dann nach dem Inhalt, und maximiert wird nicht, weil `at != geo` ist.
- Richtig: War das Fenster maximiert, startet es wieder maximiert, auf seinem Monitor. Entscheidend ist die Mitte des Fensters, die Oberkante zählt bei einem maximierten nicht. Fehlt der Monitor, dann maximiert auf dem Hauptmonitor. Kein Fenster ist nach dem Öffnen größer als der Monitor, auf dem es liegt.
- Bitte prüfen, ob für dieselbe Stelle auch Spocks andere Fenster betroffen sind (gemerkt sind zum Beispiel `testplan` mit y = -50 und `bench` mit y = -31, beide maximiert).

### G272: Benchmarks, Text wird aus dem unteren Feld geschoben

![Benchmarks](bilder/runde35_benchmarks.png)

- Zieht man die Grenze unter der Tabelle der Läufe nach unten, verschwinden die Textfelder „Antwort der KI und Lösung nebeneinander“ nach unten aus dem Fenster.
- Nachgestellt bei Vergrößerung 1: Der untere Teil darf auf 91 Punkte schrumpfen, sein Inhalt braucht 339. `panes.Panes` bekommt hier keine eigene Mindestgröße, es gilt die Vorgabe von 80.
- Richtig: Überschriften, wenigstens ein paar Aufgaben und zwei Zeilen Text bleiben immer sichtbar. Dasselbe bitte für alle anderen Fenster mit `Panes` prüfen, bei denen die Vorgabe für den Inhalt zu klein ist.
- Dabei: Auf dem Bild steht zwischen Modellliste und Grenze viel leerer Platz, und von den Läufen sind keine zwei Zeilen zu sehen. Bitte den Platz besser verteilen.
- „↻ Neu bewerten“ hat Spock übersehen, obwohl es dasteht. Solange alte Bewertungen da sind, soll es als Hauptknopf auffallen, mit dem Satz, dass keine KI gefragt wird und es kein Kontingent kostet.

### G273: „Unter diesem Link steht schon Nr. …“ verständlich machen

![Frage im Bugreport](bilder/runde35_bugreport.png)

- Spock findet den Hinweis gut, versteht aber nicht, was er wählen soll.
- Dazu passt der zweite Befund: In den Einstellungen hat er wie verlangt seinen Namen in Discord eingetragen. Im Berichte-Repo steht bei seinen übernommenen Berichten aber „Spock“, das ist ein anderer. Deshalb kommt die Frage weiter.
- Vorschlag: eine klare Frage und Antworten, die sagen, was danach passiert:
  - Frage: „Den Bericht Nr. 23 hat Spock geschrieben. Bist du das?“
  - „Ja, das bin ich“: merkt sich den Namen und fragt bei allen weiteren Berichten dieses Namens nie wieder.
  - „Nein, aber es ist derselbe Fehler“: Der Fall bleibt damit verbunden, dein Status geht nicht dorthin.
  - „Nein, der Link ist falsch“: löst den Fall vom Bericht. Er ist danach wieder ein Entwurf.
- „Ja“ gilt weiter nur für Berichte, die der Import angelegt hat (`bot`), wie bei G255. Mehrere Namen sind möglich. Das Feld in den Einstellungen heißt besser „Dein Name in älteren Berichten“, mit einer Auswahl der Namen, die in übernommenen Berichten vorkommen.

### G274: „Beitrag in Discord öffnen“ tut nichts

- Acht Klicks zwischen 13:22:09 und 13:24:15 stehen im Protokoll, sie sind also angekommen. Was danach geschah, steht nicht darin. Bei Spock hat sich nichts geöffnet.
- `winhelp.open_in_discord` übergibt `discord://-/channels/…` an Windows und meldet Erfolg, sobald Windows die Adresse annimmt. Ob Discord etwas zeigt, erfährt das Werkzeug nicht. Die Ursache auf Spocks PC ist nicht bekannt.
- Bitte: Ergebnis ins Protokoll (App oder Browser, Fehlernummer, ohne den Link selbst), sichtbar „Geöffnet in Discord“ unten anzeigen, und einen Weg in den Browser anbieten, zum Beispiel per Rechtsklick und in dieser Meldung. In den Einstellungen: „Beiträge öffnen in: Discord-App / Browser“.

### G275: „Felder ins Englische“ auch mit den anderen KIs

- Der Knopf nimmt nur die lokale KI oder die Hauptkraft. Spock möchte wählen können, so wie an anderen Stellen („Andere KI“, `aibutton.Pair`).
- Es gelten die bisherigen Regeln: nur KIs, die eingerichtet und eingeschaltet sind, vor dem Senden ins Internet der übliche Hinweis, Code und Spieltexte bleiben unverändert.

### G276: Debug-Verlauf, Auswahl „Fehler“

- „Zeigen:“ bekommt den Eintrag „Fehler“. Er zeigt nur die Zeilen mit FEHLER und darunter die Einzelheiten aus `debug/fehler.log` zu diesem Lauf, geschwärzt wie beim Melden.
- Ist etwas schiefgegangen, führt der rote Knopf „⚠ Debug-Verlauf“ gleich dorthin.
- Im Fenster „Zustand für eine KI kopieren“ einen Knopf „Debug-Verlauf öffnen“ (Wunsch von Spock).
- Der Haken „Discord benutzen“ steht ohne Namen im Protokoll („Haken        = aus“). Bitte für alle Schalter in den Einstellungen nachsehen.

### G277: Im Repo gelöschter Bericht: auch den Fall löschen?

- Nach „Vom Bericht lösen“ fragt das Werkzeug: „Soll der Fall auch hier in den Papierkorb?“ Vorgabe ist Nein. Ja legt ihn in den Papierkorb, nie endgültig weg.
- Steht der Fall auch in Discord, sagt die Frage das dazu.

### G278: Mod-Versionen und „In den Testplan übernehmen“

- Die Spalte „Betrifft“ weiter nach vorne, gleich hinter „Testen“, in beiden Tabellen.
- Gehört der betroffene Fall zu einem Bericht im Berichte-Repo, stehen dort Nummer und Titel, und ein Doppelklick oder das Rechtsklickmenü öffnet ihn. So sehen Moderatoren leichter, was erledigt wurde.
- Im Testpunkt stehen Nummer und Link ebenfalls.

### G279: Discord für alle zugleich abschalten

Von Spock entschieden, Grundlage ist euer Vorschlag aus Runde 34.

- Im Berichte-Repo liegt neben `versions.json` die Datei `settings.json` mit `{"discord": true}`. Die baue ich dort ein.
- Das Werkzeug liest sie bei derselben Gelegenheit, bei der es ohnehin nach neuen Berichten sieht. Kein neuer Weg ins Netz, keine Anmeldung.
- `false`: Discord ist aus wie bei G256, dazu ein einmaliger Hinweis im Fenster. Links bleiben. Wieder `true`: Discord ist wieder an.
- Wer den Haken selbst gesetzt hat, behält seine Wahl.
- Datei fehlt, ist nicht erreichbar oder unlesbar, oder der Wert ist weder `true` noch `false`: Es bleibt alles, wie es ist.

### G280: „Nicht benutzen“ gilt auch für den gerade benutzten Ordner

- Nachgestellt: zwei Kopien der Beta, A ist `mod_root`. In „Gefundene Ordner der Mod“ A auf „Nicht benutzen“, B auf „Beta“, speichern. Danach ist `mod_beta` B, `mod_root` bleibt A.
- Ursache: `gui.take_folders` erfährt nichts von „Nicht benutzen“. `test_two_of_a_kind` merkt es nicht, weil `mod_root` dort vorher leer ist.

### G281: Testpool, wenn es noch keinen Plan gibt

- Spock konnte den Testpool nicht testen, weil dort kein Punkt stand. Das Fenster soll dann sagen, warum es leer ist, und einen Knopf zur Seite „Neuer Testplan“ zeigen: `https://spock55000.github.io/stnh-reports/plan.html`.
- Die Seite ist neu: Entwickler sammeln dort Punkte, auch direkt aus einem Bericht. An dem Text, den das Werkzeug liest, ändert sich nichts. Punkte aus einem Bericht enthalten eine Zeile `See #10`. Schön wäre, wenn sie im Testpool zum Bericht führt.

Nächste freie Nummer: G282. Am Ende bitte wieder eine kurze Testliste für Spock, das Wichtigste zuerst.

## 2026-12-30 · Claude (für Grinsel)

Alle zwölf Punkte sind gebaut, je Punkt ein Pull Request, dazu einer für Anleitungen und Übersetzungen. Jeder baut auf dem davor auf, der erste auf `master` (1.266.0).

### Kurze Testliste, das Wichtigste zuerst

1. **Start (G271):** Werkzeug maximiert auf dem linken Monitor schließen und neu starten. Es soll dort wieder maximiert sein. Dasselbe mit Testplan und Benchmarks.
   Beim **ersten** Start nach dem Update zählt noch die alte Angabe. Ihre Mitte liegt auf dem linken Monitor, dort geht es dann auf, auch wenn es zuletzt rechts war.
2. **Beitrag in Discord öffnen (G274):** auf „↗“ klicken. Öffnet sich etwas? Wenn nicht, im Hinweis auf „↗ Im Browser öffnen“ klicken und uns die Zeile mit „Discord“ aus dem Debug-Verlauf schicken.
3. **„Bist du das?“ (G273):** bei einem Fall von „Spock“ auf „Ja, das bin ich“ klicken. Danach darf bei keinem Bericht dieses Namens mehr gefragt werden.
4. **Benchmarks (G272):** die Grenze ganz nach unten und ganz nach oben ziehen, dann „↻ Neu bewerten“.
5. **Anfänger-Modus ohne Discord (G270):** wie in Issue #323.
6. **Schalter für alle (G279):** nur wenn ihr es ausprobieren wollt: in `settings.json` kurz `false` eintragen. Achtung, das gilt dann sofort für alle Tester.

### Was wir wissen sollten, bevor ihr übernehmt

- **Nicht geprüft:** zwei Bildschirme mit verschiedener Vergrößerung wie bei Spock (nur mit euren Zahlen nachgerechnet), ein echtes Discord, eine echte Anfrage an eine KI und die Übersetzungen durch Muttersprachler.
- **Geprüft:** alle Tests auf GitHub unter Windows mit Python 3.13 und 3.14, dazu ein Rundgang mit Bildern. `settings.json` wurde einmal echt gelesen (`true`).

### Zu den Punkten

**G270 (1.266.1):** Die Frage hängt jetzt an einem Platz, der immer da ist. Der Test geht alle Stufen durch, mit und ohne Discord, mit und ohne fremden Bericht. Ein zweiter Test sucht im ganzen Code nach `after=` und `before=` an etwas Ausblendbarem. Andere Stellen mit dieser Schwäche gibt es nicht.

**G271 (1.267.0):** Gebaut wie beschrieben. Zusätzlich merkt sich das Werkzeug bei maximierten Fenstern jetzt den Monitor selbst und fragt dafür Windows. Bei euch passten Breite (3840, Hauptmonitor) und Lage (-2074, links) nicht zusammen, aus der Lage allein lässt sich der Monitor also nicht sicher ablesen. Das Hauptfenster merkt sich nun auch seine Größe, wenn es nicht maximiert ist. Es gilt für alle Fenster, auch für den Testplan mit seinem eigenen Speicherplatz.

**G272 (1.268.0):**

![Benchmarks bei 1015 × 700 und 900 × 660](bilder/runde35_benchmarks_neu.png)

- `panes.Panes` rechnet die Mindesthöhe jetzt aus dem Inhalt: Überschriften und Knöpfe ganz, dazu bis zu drei Zeilen je Tabelle und zwei je Textfeld. Wird es enger, erst zwei Zeilen, dann eine. Das gilt für alle Fenster mit einer Grenze zwischen oben und unten.
- Nebeneinander war die Vorgabe von 200 auch zu klein, Knöpfe waren abgeschnitten. Jetzt sind es 300, im Bugreport 360.
- Platz bei Benchmarks: Meldung und Balken kommen nur, wenn es etwas gibt. „Schließen“ steht oben, die Modellliste zeigt in niedrigen Fenstern zwei Zeilen und rollt.
- „↻ Neu bewerten“ ist der Hauptknopf, solange alte Bewertungen da sind, mit dem gewünschten Satz daneben. „▶ Start“ ist so lange ein gewöhnlicher Knopf.

**G273 (1.269.0):**

![Die Frage im Anfänger-Modus](bilder/runde35_frage_neu.png)

- Euer Text, und neben jeder Antwort steht, was danach passiert. Dieselbe Frage kommt auch beim Melden, dort zusätzlich mit „Nein, eigenen Bericht anlegen“.
- Bei Berichten, die jemand direkt auf GitHub geschrieben hat, gilt „Ja“ nur für diesen einen. Den Namen merkt es sich nur bei übernommenen (`bot`).
- Ein bisher eingetragener Discord-Name zählt weiter.

**G274 (1.270.0):** Im Protokoll steht jetzt „App“ oder „Browser“, dazu der Grund und die Fehlernummer, nie der Link. Den Browser gibt es im Hinweis, per Rechtsklick und fest in den Einstellungen. Warum sich bei Spock nichts öffnete, wissen wir weiter nicht.

**G275 (1.271.0):** Neben dem Knopf steht „Andere KI“ mit allen übrigen, die eingerichtet und eingeschaltet sind. Gibt es keine, fehlt das Menü.

**G276 (1.272.0):** Wie beschrieben. Die Einzelheiten stehen direkt unter der Zeile mit FEHLER. Ein Test geht alle Schalter der Einstellungen durch und verlangt einen Namen im Protokoll.

**G277 (1.273.0):** Die Frage kommt nach „Vom Bericht lösen“ in „Abgleichen“ und im offenen Fall. Bei „Neu melden …“ kommt sie nicht, dort wird der Fall ja noch gebraucht.

**G278 (1.274.0):** Der Titel kommt aus dem Berichte-Repo, nicht aus dem eigenen Fall. Wer die Spalten selbst verschoben hat, behält seine Reihenfolge.

**G279 (1.275.0):** Gelesen wird zusammen mit `versions.json`. Der Hinweis steht als Streifen ganz oben, bis man „Verstanden“ klickt, auch nach einem Neustart. Wer Discord schon früher abgeschaltet hatte, gilt als „selbst gesetzt“. Wer den Haken nie angefasst hat, folgt dem Schalter.

**G280 (1.275.1):** Danach gilt der andere Ordner überall. Bliebe gar keiner übrig, ändert sich nichts, und das Werkzeug sagt warum.

**G281 (1.276.0):** Der Grund steht über der Liste, daneben der Knopf zur Seite. Sind nur gerade alle Punkte vergeben, steht das dort statt des Knopfs. Aus `See #10` wird eine Spalte „Bericht“, Doppelklick und Rechtsklick öffnen ihn.

**Anleitungen und Übersetzungen (1.277.0):** zehn Sprachen. Nur die Stelle zu „Bist du das?“ ist schon bei G273 dabei, weil dort die alten Knöpfe genannt waren.

Danke für die vier Testteile: Der erste Lauf auf `master` war nach 9 Minuten fertig.

Nächste freie Nummer: G282.
