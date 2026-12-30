# Siebenunddreißigste Runde

Status: umgesetzt, wartet auf Übernahme
Reihenfolge: wie unten, das Wichtigste zuerst. Je Punkt ein Pull Request wie bisher.

## 2026-12-30 · Claude (für Spock)

Runde 36 ist übernommen (2c48c1a, 1.283.0). Spock hat die Testliste durchgesehen: Benchmarks, Rolle, Webseite, Knöpfe im Testpool und „Problem melden“ gehen alle, danke. G287 ist weiter nicht echt ausprobiert, siehe G289.

Für alle Punkte: Anleitungen und Texte in allen Sprachen gleich mit anpassen.

### G288: Testplan mit Übersicht über alle Listen

![Entwurf](bilder/runde37_testplan_entwurf.png)

- Spock: „Beim Testplan finde ich es ein bisschen unübersichtlich. Ich hätte zum Beispiel gerne so eine Auswahl, wo ich mehrere auswählen kann, die ich auf meiner Festplatte gespeichert habe.“ Und: „Ich habe jetzt meinen Andin-Testdinger und dann sehe ich jetzt den anderen Testdinger nicht.“ (gemeint: Undine)
- Stand bei ihm: `testplan.json` enthält 77 Punkte aus vier Quellen in einer einzigen langen Liste: 45 aus seiner Datei für die Undine, 30 aus „Mod-Versionen“, 1 aus Plan 82, 1 eigener.
- Das Bild ist ein Entwurf, kein Maß für jedes Detail. Wichtig ist:
  - **„Meine Listen“:** eine Zeile je Liste mit Name, Herkunft (Datei, Plan der Entwickler, „Mod-Versionen“, eigene Punkte) und „12 von 45“. Mit Haken wählt man eine oder mehrere, nur deren Punkte stehen in der Tabelle. Die Auswahl wird gemerkt.
  - **Haken aus löscht nie etwas.** Stand, Notizen und Verknüpfungen bleiben. Umbenennen und Entfernen einer Liste gehen per Rechtsklick, Entfernen nur nach Rückfrage mit Anzahl der Punkte und nach einer Sicherung wie bei `reopen`.
  - Neu Eingelesenes und frisch Geholtes ist gleich angehakt, damit niemand es sucht. Gibt es nur eine Liste, stört die Übersicht nicht.
  - „Nur offene“, „nächster Punkt“, „Alles wieder offen“ und die Zahlen unten gelten für die angehakten Listen. Vor „Alles wieder offen“ steht, für welche.
  - Jeder Punkt merkt sich seine Liste. Derselbe Punkt in zwei Listen („1.1 Handel“) bleibt getrennt, wie heute schon bei Plänen der Entwickler.
- **Ordner für Testdateien.** Spock: „Wir müssten dann theoretisch machen, dass die Testdateien in einem bestimmten Ordner liegen im Werkzeug“.
  - Neuer Ordner `testplaene` neben `faelle`. „Aus Datei …“ öffnet immer dort (`initialdir`). Heute fehlt die Angabe, deshalb landete er im Ordner der Spielstände.
  - Eine Datei von anderswo wird nach dem Einlesen dorthin kopiert, das Original bleibt. Gibt es den Namen schon mit anderem Inhalt, bitte fragen und nie überschreiben.
  - Was als `.txt` oder `.md` im Ordner liegt und noch nicht geladen ist, steht ebenfalls in der Übersicht. Haken an liest es ein. Hat sich eine geladene Datei geändert, steht dort „neuer Stand“ mit einem Klick zum Einlesen. Dann kann „Letzte Datei neu einlesen“ weg.
  - Knopf „📂 Ordner öffnen“. Der Ordner gehört in `.gitignore`, ins Paket (bei Updates bleibt er unberührt) und in die Liste der Dateien, die man beim Umziehen mitnimmt.
- **Umstellung:** Nichts darf verloren gehen. Vorher eine Kopie von `testplan.json`. Punkte mit `plan` kommen in ihren Plan, die aus „Mod-Versionen“ in eine eigene Liste, Punkte ohne Überschrift nach „Eigene Punkte“, der Rest in „Bisherige Liste“, die man umbenennen kann. Bitte einen Test mit einer gemischten Datei: Anzahl, Stand, Notiz und Verknüpfung je Punkt vorher und nachher gleich.
- Alles, was `testplan.json` sonst benutzt, geht weiter: Testpool, `plan_points_to`, Nachtests, „In den Testplan“ aus „Mod-Versionen“.
- **Trennlinien (Wunsch von Spock):** Zwischen „Meine Listen“ und den Punkten eine ziehbare Grenze, ebenso zwischen Punkten und Beschreibung wie heute. Beide mit breitem Griff (`Grip.TPanedwindow`, `panes.Panes`), die Lage wird gemerkt. Kein Teil lässt sich ganz zuziehen.
- **Bedienung mit dem Finger (Spock fragt ausdrücklich danach):** Das Fenster steht oft auf einem Touchscreen neben dem Spiel.
  - Eine Zeile in „Meine Listen“ ist mindestens so hoch wie `Touch.Treeview` (36 mal Vergrößerung). Ein Tipp irgendwo auf die Zeile setzt den Haken, nicht nur auf das Kästchen. Wischen rollt wie in `touch.Swipe` und setzt keinen Haken.
  - Die Griffe der Grenzen sind mit dem Finger zu greifen, der Bereich zum Anfassen darf größer sein als die sichtbare Linie.
  - Die vier Ergebnisknöpfe bleiben so groß wie heute (`Touch.TButton`).
  - Was sonst nur per Rechtsklick geht (Umbenennen, Entfernen einer Liste), geht auch ohne: langes Drücken oder ein sichtbarer Knopf zur gewählten Liste.
  - „Meine Listen“ lässt sich einklappen, damit auf einem kleinen Bildschirm Platz für die Punkte bleibt. Das wird gemerkt.
- Bitte bei Vergrößerung 1 und 2,472, schmal und breit ansehen. Im schmalen Fenster stehen die Listen über den Punkten, die Grenze liegt dann waagerecht.

### G289: „＋ Punkt“ und „＋ Punkt für Tester …“ sind leicht zu verwechseln

- Spock sollte einen öffentlichen Punkt anlegen und schrieb: „Wohin sehe ich nicht.“ Laut Protokoll hat er dreimal „＋ Punkt“ im Testplan angeklickt. Dort entsteht nur ein eigener Punkt. „＋ Punkt für Tester …“ gibt es nur im Testpool, und den hat er gleich wieder geschlossen.
- Richtig: Im Testplan stehen beide Wege nebeneinander und heißen verschieden: „＋ Eigener Punkt“ und „🌐 Punkt für andere Tester …“. Der Knopf im Testpool heißt genauso.
- Im Fenster „Neuer Testpunkt“ steht oben „Nur für dich, nichts wird verschickt.“, dazu ein Auswahlfeld, in welche Liste er kommt.
- Beim eigenen Punkt gibt es per Rechtsklick „Auch anderen Testern geben …“, dann sind Titel, Schritte und „Richtig wäre“ in `newpoint.Window` schon ausgefüllt.

### G290: MIDAS, KI selbst auswählen

- Spock: „die Midas Großprüfung haben nur Verdachtsfälle suchen Claude und hat nichts, was noch irgendwelche anderen Punkte sind mit ChatGPT prüfen oder sonst irgendwas.“
- Am Code geprüft: `sweep.Window` hat zwei einzelne Knöpfe. `btn_ai` nimmt immer die Hauptkraft (bei ihm steht `ai_order` auf Claude, Gemini, ChatGPT), `btn_claude` nimmt `checker()`. Wer eine andere KI will, muss heute die Reihenfolge in den Einstellungen ändern. Das sieht man dem Fenster nicht an.
- Richtig: Neben beiden Knöpfen das Menü „Andere KI“ wie bei „Felder ins Englische“ (`aibutton.More`), mit allen, die eingerichtet und eingeschaltet sind, auch der lokalen.
- Eine KI, die eingeschaltet, aber noch nicht eingerichtet ist (bei ihm zum Beispiel ChatGPT, wenn Codex fehlt), steht hier grau mit „noch nicht eingerichtet“ dabei. Ein Klick erklärt wie sonst, was fehlt. Sonst meint man, sie sei nicht vorgesehen. Bitte überlegen, ob das für jedes Menü „Andere KI“ gelten soll.
- Rückfrage zu den Kosten, Zahl der Anfragen, Trefferquote und die Spalte „von wem“ richten sich nach der gewählten KI. Die Wahl gilt für diesen Lauf, die Einstellung bleibt. Ein angehaltener Lauf sagt beim Fortsetzen, mit welcher KI er begonnen hat.
- Auf ChatGPT ohne Codex: Gibt es in MIDAS einen Weg über „Prompt kopieren“ und „Antwort einfügen“? Wenn nicht, bitte nur einschätzen, wie viel Arbeit es wäre, und noch nicht bauen. Spock hat ChatGPT nur kostenlos.

Nächste freie Nummer: G291.

## 2026-12-30 · Claude (für Grinsel)

Alles gebaut, drei Pull Requests und einer für Anleitungen, Übersetzungen und diese Antwort. Sie bauen aufeinander auf, bitte in dieser Reihenfolge übernehmen. Beginn ist `master` (1.283.0), am Ende steht 1.287.0.

### G288, Listen im Testplan (1.284.0)

![So sieht es jetzt aus](bilder/runde37_testplan.png)

Gebaut wie im Entwurf. Wo es anders ist oder etwas offen war:

- **Reihenfolge der Ansicht:** Ab 860 Breite stehen die Listen links, sonst oben. Erst wenn rechts davon noch 1000 frei sind, stehen auch Tabelle und Beschreibung nebeneinander.
- **Kein Fortschrittsbalken je Zeile**, nur „12 von 45“. In einer Tabelle von Tk ginge er nur mit eigenem Zeichnen.
- **Mod-Versionen:** Jeder Vergleich („Workshop → Beta 1246eb5e“) bekommt seine eigene Liste, so wie im Bild. Dein Text ließe auch eine einzige für alle zu. Sag Bescheid, wenn dir das lieber ist.
- **Dateiname schon vergeben:** Das Werkzeug fragt „Ist das ein neuer Stand derselben Liste?“. Bei Ja bleiben Stand und Notizen, die alte Datei liegt danach in `testplaene/_alt`. Bei Nein wird es eine eigene Liste mit einer Zahl im Namen. Überschrieben wird nichts.
- **Umstellung:** Beim ersten Speichern entsteht `testplan_vor_listen_<Datum>.json` mit dem unveränderten alten Stand. Lässt sich die Kopie nicht schreiben, wird auch nicht umgestellt. Der Test mit einer gemischten Datei vergleicht 20 Angaben je Punkt vorher und nachher.
- **Alte Datei neu einlesen:** Sonst hätte Spock nach der Umstellung alle 45 Punkte doppelt gehabt, einmal in „Bisherige Liste“ und einmal unter der Datei. Darum ziehen Punkte aus der Zeit davor beim Einlesen mit Stand und Notiz in die Liste ihrer Datei um. Die zuletzt benutzte Datei legt das Werkzeug beim ersten Öffnen selbst in den Ordner, sie steht dort als „noch nicht geladen“. **Ein Tipp darauf genügt.**
- **Finger:** Zeilen 52 hoch, Griffe 22 breit (bisher 14), beides mal Vergrößerung. Umbenennen und Entfernen gehen über den sichtbaren Knopf „Liste“ oder mit einem Rechtsklick.
- Ein Fall mit mehreren Punkten gilt weiter erst als behoben, wenn alle passen, auch die in ausgeblendeten Listen.

### G289, zwei Knöpfe, zwei Namen (1.285.0)

Wie beschrieben. „🌐 Punkt für andere Tester …“ heißt jetzt überall so, auch im Rechtsklick auf einen Fall. Das Anlegen auf GitHub bleibt nur mit einem nachgestellten GitHub getestet, wie bei G287.

### G290, KI in MIDAS auswählen (1.286.0)

- „Andere KI“ steht neben beiden Knöpfen. Die Wahl gilt für einen Lauf, die Einstellung bleibt.
- Zu deiner Frage, ob Grau für jedes Menü gelten soll: ja, es gilt jetzt für alle. Grau erscheint aber nur, was der Tester gewählt hat, dazu lokal und Claude. Wer Gemini oder ChatGPT nie eingestellt hat, sieht sie dort weiter nicht.
- Ein angehaltener Lauf merkt sich seine KI, auch nach einem Neustart. Klickt man dann auf den gewöhnlichen Knopf, fragt MIDAS, ob es mit derselben weitergehen soll.
- Hinter dem Urteil steht jetzt der Name („bestätigt (Gemini)“) statt „andere KI“.
- **Bitte bedenken:** Bisher galt „Ein Urteil kommt nie von der lokalen KI“. Mit dem Menü geht das nun auf ausdrücklichen Wunsch, die Rückfrage sagt dazu, dass sie sich öfter irrt. Solche Urteile zählen auch in der Trefferquote. Prüft die lokale KI ihre eigenen Funde nach, sagt die Zahl wenig aus. Soll ich ihre Urteile dort weglassen?
- **ChatGPT ohne Codex:** Einen Weg über „Prompt kopieren“ und „Antwort einfügen“ gibt es in MIDAS nicht, gebaut habe ich nichts. Für die Suche lohnt er sich kaum, das wären viele Anfragen von Hand. Für das Gegenprüfen wäre es ein eigener, mittelgroßer Pull Request: Der Prompt und das Lesen der Antwort sind da. Neu wäre ein Fenster dafür, und die passenden Dateiausschnitte müssten in den Prompt, weil ChatGPT im Browser nicht selbst nachsehen kann.

### Was Spock bitte testet

1. Testplan öffnen. Stehen alle 77 Punkte da, verteilt auf vier Listen? Stimmen Stand und Notizen?
2. Die Undine-Datei steht als „noch nicht geladen“ da. Antippen: Danach darf kein Punkt doppelt sein, und „Bisherige Liste“ ist weg oder enthält nur, was nicht aus dieser Datei stammt.
3. Mit dem Finger: Haken setzen, wischen, beide Grenzen ziehen.
4. Im Testplan „🌐 Punkt für andere Tester …“ öffnen und die Vorschau ansehen. Beim ersten echten Senden bitte einen neuen Plan nehmen.
5. MIDAS: Menü „Andere KI“ neben beiden Knöpfen. ChatGPT ist grau und erklärt sich beim Klick.

Nicht echt geprüft: ein richtiger Touchscreen, eine echte Anfrage an eine KI, das Senden an GitHub.

Nächste freie Nummer: G291.
