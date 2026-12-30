# Siebenunddreißigste Runde

Status: offen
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
