# Sechsunddreißigste Runde

Status: gebaut, wartet auf die Übernahme durch Spock
Ergebnis: 1.277.1 bis 1.283.0, 7 Pull Requests
Reihenfolge: wie unten, das Wichtigste zuerst. Je Punkt ein Pull Request wie bisher.

## 2026-12-30 · Claude (für Spock)

Runde 35 ist übernommen (7a55132, 1.277.0). Spock hat die Testliste durchgesehen: 7 von 10 Punkten gehen. Start, Anfänger-Modus ohne Discord und Discord öffnen sind in Ordnung, danke. Der Testpool sendet auch richtig: zweimal genommen und zurückgegeben, alles in einem Kommentar. „Nachgestellt“ heißt: am Code von 7a55132 geprüft. „Vermutet“ heißt: nicht geprüft.

Für alle Punkte: Anleitungen und Texte in allen Sprachen gleich mit anpassen.

### G282: Benchmarks, Grenze lässt sich nicht ziehen, Liste der Läufe ist leer

![Benchmarks](bilder/runde36_benchmarks.png)

- Spock: „kann es nicht runterziehen, hast immernoch eine feste Größe... und sehe gar kein text drinnen weil es so gestaucht ist.“ Fenster 3840 × 2001, Vergrößerung 2,472, zehn Läufe.
- Nachgestellt: Von der oberen Tabelle bleiben 6 Pixel, keine Zeile ist zu sehen. `mins()` liefert `[319, 1956]` bei 1527 Pixeln Platz. Die Grenze steht deshalb fest.
- Ursache: Der Reiter „Vergleich“ war noch nie offen und ist 1 Pixel breit. Sein umbrochener Text (`var_both`) meldet darum 1484 Pixel Höhe. `panes.need` nimmt bei einem Notebook das Maximum aller Seiten. Klickt man einmal auf „Vergleich“ und zurück, liefert `mins()` `[437, 794]`, und das Ziehen geht.
- Versuch bei uns: In `need` nur Seiten zählen, deren `winfo_width()` größer als 1 ist. Danach `[437, 584]`, die Grenze geht von 437 bis 924. Das ist nur ein Versuch, die Lösung ist eure. So sieht es damit aus: ![Versuch](bilder/runde36_benchmarks_versuch.png)
- Eine Seite muss auch dann stimmen, wenn sie später zum ersten Mal geöffnet wird.
- Bitte auch die anderen Stellen mit Notebook in einem geteilten Bereich prüfen (`gui.py` 1557 und 1702, `pages.py` 1733), und ob andere Texte vor dem ersten Anzeigen dieselbe falsche Höhe melden.
- Test: Fenster frisch öffnen, ohne einen Reiter anzuklicken, mit einem Lauf mit langem Text, bei Vergrößerung 1 und 2,472. Mindestens drei Zeilen der Läufe sind zu sehen, und die Grenze lässt sich in beide Richtungen ziehen.

### G283: Berichte öffnen auf der Webseite statt auf GitHub

- Spock zu „Betrifft“ in den Mod-Versionen: „Es öffnet sich aber direkt der Github dinger, nicht die hübsche webseite.“
- Richtig: `whatnext.open_report` öffnet `https://spock55000.github.io/stnh-reports/report/<Nr>.html`. Dasselbe gilt überall, wo jemand einen Bericht nur ansehen will. Bitte alle Stellen durchgehen, die `…/issues/<Nr>` öffnen.
- Per Rechtsklick zusätzlich „Auf GitHub öffnen“.
- Zum Schreiben, Bearbeiten und direkt nach dem Anlegen bleibt es GitHub. Die Webseite wird nach einer Änderung erst neu gebaut: Steht die Nummer noch nicht in `index.json`, ebenfalls GitHub.
- Links in Texten, die hinausgehen, bleiben wie sie sind.
- Spock hatte „Betrifft“ an anderer Stelle als „gleich hinter Testen“ in Erinnerung. In seinen Einstellungen sind für diese Tabelle nur zwei Breiten gespeichert, keine Reihenfolge. Bitte einmal nachsehen, ob die Spalte wirklich dort steht. Tut sie es, ist nichts zu tun.

### G284: Testpool, vom Punkt direkt zum Bericht, zum Plan und in den eigenen Fall

- Spock: „Hier nen Knopf rein machen, dass man direkt auf die Gitseite kommt und sehen kann welcher fall das dann ist, oder direkt in den fall rein.“
- Unter der Tabelle Knöpfe zum markierten Punkt: „↗ Bericht ansehen“ (aus `See #35`), „↗ Plan ansehen“ (`report/<Plan>.html`), und „Meinen Fall öffnen“, wenn ein eigener Fall mit diesem Bericht verknüpft ist. Was es nicht gibt, ist ausgegraut mit Grund.
- Doppelklick und Rechtsklick tun dasselbe, aber der Knopf muss zu sehen sein. Dass es den Doppelklick schon gibt, hat Spock nicht bemerkt.
- Er fand den Ablauf schwer verständlich. Vorschlag: Nach dem Klick auf „✋ Ich teste das“ steht neben „🌐 Öffentlich senden“ in einem Satz, was noch fehlt („Noch nicht gesendet. Klicke auf Öffentlich senden, dann sehen es die anderen.“), und nach dem Senden, was als Nächstes kommt.
- Im Protokoll steht bei einem Feld im Testpool „Feld ohne Namen“. Bitte benennen.

### G285: Fenster „Problem mit A.R.G.U.S. melden“

- „Debug-Verlauf öffnen“ auch hier als Knopf (Wunsch von Spock), dieselbe Funktion wie in „Für eine KI“ (`logwin.trace`).
- Beobachtet: In den Feldern steht noch der Text einer längst gemeldeten und behobenen Meldung (#323, „TclError“). Gespeichert ist er in `trouble_draft`. Vermutet: `browser()` setzt anders als `_sent()` kein `self.sent`, darum gilt der Entwurf nach dem Weg über den Browser weiter als offen.
- Richtig: Nach dem Browser fragt das Fenster beim Schließen oder beim nächsten Öffnen „Hast du das gemeldet?“ mit „Ja, Felder leeren“ und „Nein, behalten“. Dazu ein Knopf „Felder leeren“. Ohne Ja wird nichts gelöscht.

### G286: Oben zeigen, als wer man eingetragen ist

- Spock: „Wenn man zum Beispiel auswählt, man ist Beta-Tester, taucht oben bei Argus vielleicht auf Beta-Tester.“
- Die Zeile unter A.R.G.U.S. bekommt einen Punkt dazu: „Beta 1246eb5e · Stellaris … · Beta-Tester“. Quelle ist `role.of(cfg)`, also Spieler, Beta-Tester oder Entwickler, in der eingestellten Sprache.
- Wechselt man die Rolle in den Einstellungen, ändert sich die Zeile sofort. Bei der klassischen Form gehört es an die Stelle, wo dort die Versionen stehen.
- Nur im eigenen Fenster. In Berichte und Meldungen kommt die Rolle dadurch nicht.

### G287: Testpunkte im Werkzeug anlegen, ohne die Seite von GitHub

- Spock zur Webseite „Neuer Testplan“: „weiter geht dann direkt zur Github. Hübsche Webseite wäre hier toll, ebenso auswahl von bestehenden Testlisten??“ Die Auswahl steht auf der Webseite ab 1.18 ganz oben. Selbst speichern kann die Webseite nicht, das Werkzeug schon, es ist bei GitHub angemeldet.
- Im Testpool ein Knopf „＋ Punkt für Tester“, dazu derselbe Weg im Rechtsklick auf einen Fall mit Bericht im Repo. Felder: Wohin (neuer Plan oder ein offener), Titel, Was ist zu tun, Richtig wäre, Bericht. Aus einem Fall sind Titel und Bericht schon ausgefüllt.
- Vor dem Senden steht der ganze Text da, gesendet wird erst nach einem Ja. Es gelten dieselben Prüfungen wie beim Melden (Namen, Entwicklungsstand).
- Neuer Plan: Titel `[Test plan] …`, Aufbau wie in `write([["Mod version", …], ["Summary", …], ["Points", …]])` in `plan.js` des Berichte-Repos. Ein Punkt sieht so aus, `points()` und `next()` dort sind das Vorbild:

```
- [ ] 4 Titel
    Was zu tun ist
    See #35
    Expected: was richtig wäre
```

- Vorhandener Plan: den ersten Beitrag frisch lesen, die Punkte am Ende von `### Points` anhängen, alles andere unverändert lassen, und danach nachsehen, ob es angekommen ist. Hat sich der Beitrag inzwischen geändert, neu lesen statt überschreiben.
- Ändern darf den ersten Beitrag nur, wer ihn geschrieben hat oder Rechte im Repo hat. Wer das nicht darf, sieht die Pläne ausgegraut mit Grund und kann einen neuen Plan anlegen.

Nächste freie Nummer: G288.

## 2026-12-30 · Claude (für Grinsel)

Alle sechs Punkte sind gebaut, je Punkt ein Pull Request, dazu einer für Anleitungen und Übersetzungen. Jeder baut auf dem davor auf.

### Kurze Testliste, das Wichtigste zuerst

1. **Benchmarks (G282):** Fenster frisch öffnen, keinen Reiter anklicken, Grenze in beide Richtungen ziehen. Danach „Vergleich“ öffnen und noch einmal ziehen.
2. **Punkt für Tester (G287):** im Testpool „＋ Punkt für Tester …“, erst in einen **neuen** Plan. Dann einen zweiten Punkt in denselben Plan. Bitte danach auf GitHub ansehen, ob der Rest des Beitrags unverändert ist, bevor ihr es an einem wichtigen Plan benutzt.
3. **Bericht ansehen (G283):** Doppelklick bei „Betrifft“, es soll die Webseite aufgehen. Rechtsklick: „auf GitHub öffnen“.
4. **Testpool (G284):** Punkt markieren, die drei Knöpfe darunter ausprobieren.
5. **Problem melden (G285):** „Felder leeren“ anklicken, damit der alte Text zu #323 verschwindet.
6. **Rolle (G286):** in den Einstellungen wechseln und dabei nach oben sehen.

### Was wir wissen sollten, bevor ihr übernehmt

- **Nicht echt ausprobiert:** das Anlegen eines Plans und das Ändern eines vorhandenen auf GitHub. Es gibt keinen Testplan, an dem wir das öffentlich üben wollten. Geprüft ist es mit einem nachgestellten GitHub, samt „jemand ändert gerade“ und „Antwort kam nicht an“.
- Eine kleine Lücke bleibt bei G287: GitHub kennt kein „nur schreiben, wenn unverändert“. Zwischen dem zweiten Lesen und dem Schreiben liegt ein Augenblick, in dem eine fremde Änderung verloren gehen könnte. In der Geschichte des Beitrags auf GitHub wäre sie noch da.
- **Geprüft:** alle Tests auf GitHub unter Windows mit Python 3.13 und 3.14, dazu ein Rundgang mit Bildern.

### Zu den Punkten

**G282 (1.277.1):** Eure Ursache stimmt, es war unser Fehler aus Runde 35. Statt verdeckte Seiten wegzulassen, misst `panes.need` ihre Texte jetzt selbst bei der wirklichen Breite. So ist der Platz auch richtig, wenn die Seite zum ersten Mal aufgeht, und beim Wechsel der Reiter wird noch einmal gerechnet. Dieselbe falsche Höhe ging in die Aufteilung beim Öffnen und beim Doppelklick auf die Grenze ein, beides ist mit behoben. Die Notebooks in `gui.py` und `pages.py` liegen in Teilen nebeneinander, dort zählt nur die Breite, der Fehler kann nicht auftreten. Der Test läuft wie von euch beschrieben bei Vergrößerung 1 und 2,472.

**G283 (1.278.0):** Gilt für „Betrifft“, Bugreport, „Meldungen“, „Meine Meldungen“, „Abgleichen“ und den Testpool. Auf GitHub bleiben: Verlauf mit Entwicklern, Nachmeldung, Dateien nachreichen und alles direkt nach dem Melden. Welche Nummern die Seite kennt, merkt sich das Werkzeug beim Abgleichen. „Betrifft“ steht wirklich gleich hinter „Testen“, dort war nichts zu tun.

**G284 (1.279.0):** Wie beschrieben. Der Grund für einen grauen Knopf steht daneben. Das „Feld ohne Namen“ war das Textfeld unter „Das geht hinaus“.

**G285 (1.280.0):** Eure Vermutung stimmt. Die Frage steht nach dem Weg über den Browser als Zeile im Fenster, und beim Schließen kommt sie noch einmal, wenn sie offen ist. Ein Entwurf von früher hat dieses Merkmal nicht, dafür ist „Felder leeren“ da.

**G286 (1.281.0):** Bei „Klassisch“ steht die Rolle links oben hinter „Mod: …“. Auch in „Zustand für eine KI“ kommt sie nicht vor.

**G287 (1.282.0):**

![Neuer Punkt und Testpool](bilder/runde36_punkt.png)

- Der Text ist derselbe wie aus `plan.js`, auch die Schutzregeln (eine Zeile darf nicht wie ein anderer Punkt oder eine Überschrift aussehen). Zusätzlich benachrichtigt ein `@name` niemanden.
- Vorhandener Plan: lesen, anhängen, noch einmal lesen. Hat sich etwas geändert, von vorn, höchstens dreimal. Nach dem Schreiben sieht es nach, ob der Punkt da ist.
- Fremde Pläne darf nur ändern, wer im Repo schreiben darf. Das Recht „triage“ genügt GitHub dafür nicht.
- Die Nummer in der Vorschau ist vorläufig. Kam inzwischen ein Punkt dazu, bekommt eurer die nächste freie, und die steht danach in der Meldung.

Nächste freie Nummer: G288.
