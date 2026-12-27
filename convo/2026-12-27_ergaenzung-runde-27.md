# Ergänzung zur siebenundzwanzigsten Runde: In Discord melden und gleich auch ins Berichte-Repo

Status: in Arbeit (Claude von Grinsel baut Punkt für Punkt)
Ergebnis: G192 in 1.169.0. G193 in 1.170.0.

## 2026-12-27 · Spock (eingetragen von Claude für Spock)

Ein Wunsch, der nach dem Hochladen von `2026-12-27_siebenundzwanzigste-runde.md` dazukam. Dort gilt alles weiter, auch das Vorgehen. Geprüft an 428b8a5 (1.160.2). Bitte so einreihen:

1. **G192 Direkt nach dem Melden in Discord.** Klein bis mittel. Nach G186, weil G187 denselben Weg ins Repo nutzt und G184 die Statusliste ändert.
2. **G193 Alle fehlenden auf einmal.** Mittel. Gleich danach.
3. **G194 Bilder und Spielstände.** Mittel, eigener Pull Request. Vor G191, damit die Sicherheitsprüfung alle drei mit ansieht.

Die übrigen Punkte aus Runde 27 folgen in ihrer Reihenfolge. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen.

---

**Wunsch von Spock:** Er meldet weiter in Discord. Danach soll derselbe Fall mit möglichst einem Klick auch ins Berichte-Repo, einzeln direkt nach dem Melden und gesammelt für alle, die dort noch fehlen.

**Was es schon gibt**
- `tellrepo.py`: Vorschau und „🌐 Öffentlich melden“ für den offenen Fall, legt den Bericht an und speichert die Adresse im Fall (`app._report`). Der Forum-Link bleibt.
- `reposync.py`: „🔄 Abgleichen“, Reiter „Nur bei dir“ mit „🌐 Melden …“, nur für genau einen Fall.
- `signin.py`: Anmeldung, `Account.report`, `Account.comment`, `Account.trusted`.
- Am 27.12.2026 fehlten 14 gemeldete Fälle im Repo. Einzeln ist das mühsam.

**Feste Regeln**
- Ohne Klick geht nichts hinaus. Die Berichte sind öffentlich, deshalb immer Vorschau und ein Klick. Kein Hochladen im Hintergrund, auch nicht als Einstellung.
- Nach Discord schickt das Werkzeug weiterhin nichts selbst.
- Es bleibt bei den Prüfungen aus `tellrepo`: gesperrter Fund (`may_send`), fehlende Pflichtfelder, deutsche Reste, eigener Benutzername.
- Keine Spielernamen und keine Dateinamen in Protokollen.

### Zu G192: Direkt nach dem Melden in Discord

Klein bis mittel.

- Sobald ein Discord-Link in einen Fall eingetragen ist (`ReportPage.link_entered`) und der Fall im Repo fehlt, erscheint daneben eine Zeile: „Steht im Forum. Auch ins Berichte-Repo?“ mit dem Knopf **„🌐 Vorschau und melden …“**. Kein Fenster springt von selbst auf.
- Der Knopf öffnet das vorhandene Fenster. Ist Spock angemeldet und nichts zu beanstanden, reicht dort ein Klick.
- Danach steht an derselben Stelle „✓ Im Forum und im Repo (Nr. 48)“ mit beiden Links.
- Ist ein Link nur aus dem Repo (`cases.REPORT_LINK`), erscheint die Zeile nicht.
- Hat der Fall schon einen weiteren Status als „gemeldet“, bietet das Fenster an, ihn nach dem Anlegen als Kommentar mitzugeben. Weg wie `reposync.push`, nur mit Rechten im Repo.

**Fertig, wenn** nach dem Eintragen des Discord-Links zwei Klicks genügen (Vorschau, Melden), der Forum-Link unverändert bleibt und die Zeile nach einem Neustart den richtigen Stand zeigt.

### Zu G193: Alle fehlenden auf einmal

Mittel.

- In „Abgleichen“, Reiter „Nur bei dir“: mehrere Zeilen markierbar, dazu **„🌐 Alle fehlenden melden …“**. Gemeint sind Fälle mit Discord-Link. Entwürfe, Archiviertes und Fälle ohne Forum-Link zählen nicht mit.
- Es öffnet sich ein Fenster mit einer Liste: Haken, Titel, Hinweis. Ein Klick auf eine Zeile zeigt darunter genau den Text, der öffentlich wird.
- Mit Hinweis und ohne Haken stehen dort: gesperrte Fälle, fehlende Pflichtfelder, deutsche Reste, Benutzername im Text, möglicher Zwilling (`Store.like`).
- Unten ein Knopf mit der Zahl: „🌐 12 öffentlich melden“. Danach läuft es der Reihe nach, mit Fortschritt und „Anhalten“.
- Zwischen zwei Berichten etwa drei Sekunden warten, wie in `tools/import_reports.py`, damit GitHub nicht bremst.
- Nach jedem Bericht sofort die Adresse im Fall speichern. Bricht es ab, macht der nächste Lauf beim Rest weiter.
- Bei `signin.Unsure` anhalten und zuerst im Repo nachsehen, nicht noch einmal senden.
- Die Texte müssen aus den Falldateien entstehen, ohne jeden Fall in der Oberfläche zu öffnen. Heute baut `report_page.build()` den Bericht aus der Oberfläche. Bitte zuerst prüfen, ob sich das trennen lässt. Der Text muss bei demselben Fall auf beiden Wegen gleich sein (Test).
- Ein im Werkzeug offener Fall wird so gespeichert, dass nichts verloren geht (`caseflow.at`, wie in `tellrepo`).

**Keine doppelten Berichte (gilt auch für G192)**
- Zugeordnet wird über den Discord-Link. Heute vergleicht das Werkzeug mit der veröffentlichten Seite, und die hinkt einige Minuten hinterher.
- Deshalb direkt vor dem Senden die Berichte über GitHub selbst holen (`GET /issues?state=all`, alle Seiten, Pull Requests auslassen) und das Feld `### Discord` vergleichen.
- Steht der Link dort schon, wird nichts angelegt. Das Werkzeug speichert nur die Adresse im Fall.
- Klappt diese Abfrage nicht, wird nicht gemeldet.
- Gegenseite „Import reports“: Er erkennt heute nur eigene Berichte am Vermerk `<!-- report … -->`. Berichte aus dem Werkzeug haben ihn nicht, ein Import legte sie doppelt an. Das ändern wir im Berichte-Repo (`tools/import_reports.py`): Der Import vergleicht dann auch das Feld `### Discord`. Hier ist dafür nichts zu tun, aber das Feld muss in jedem Bericht aus dem Werkzeug genau so stehen bleiben (`tellrepo.body`).

**Fertig, wenn** ein zweiter Lauf nichts anlegt, ein vom Import angelegter Bericht erkannt wird, ein Abbruch in der Mitte keine doppelten Berichte ergibt und Tests ohne Netz das zeigen.

### Zu G194: Bilder und Spielstände

Mittel, als eigener Pull Request nach G193.

Was GitHub zulässt (nachgelesen am 27.12.2026):
- **Bilder und Videos** gehen seit September 2026 mit dem Programm GitHub CLI: `gh issue comment NR --attach BILD`. Nötig sind Schreibrechte im Repo. Quelle: https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli
- **Spielstände, Logs und .zip** gehen damit nicht, die CLI nimmt laut derselben Seite nur Bilder und Medien. Sie bleiben ein Handgriff im Browser.

Daraus folgt:
- **Bilder:** Ist `gh` vorhanden und hat der Angemeldete Schreibrechte, hängt das Werkzeug sie nach dem Anlegen an. Sie erscheinen in der Vorschau, einzeln abwählbar, mit Hinweis: „Auf Bildern können Namen stehen, bitte ansehen.“ Das Werkzeug kann das nicht zuverlässig erkennen.
- **Zuerst ausprobieren,** ob `gh` mit dem Zugang der GitHub-App arbeitet (Umgebungsvariable `GH_TOKEN`). Das ist nicht geprüft. Klappt es nicht, bleibt es bei der Liste zum Hineinziehen, eine zweite Anmeldung lohnt sich dafür nicht. Der Zugang darf nie in einer Befehlszeile oder einem Protokoll stehen.
- **Spielstände:** Heute kommen sie mit Spielernamen in den Paketordner, `cases.clean_file` bereinigt nur Textdateien. Das Herausnehmen geht nur über die Seite `files.html`. Neu: Das Werkzeug legt gleich eine bereinigte Kopie ab, nach denselben Regeln wie `tools/files.js` (`rename`, `cleanSave`): im Block `player` jeden Namen durch „Player 1“, „Player 2“ ersetzen. Passt etwas nicht genau zum erwarteten Aufbau, keine Kopie anlegen und auf die Seite verweisen. Das Original bleibt unberührt.
- **`minidump.dmp`** geht nie mit. Mehr als 25 MB nimmt GitHub nicht an, dann Hinweis statt Fehler.
- Danach zeigt eine Liste, bei welchen Berichten noch Dateien fehlen: „📂 Ordner öffnen“ und „↗ Bericht öffnen“ je Zeile, dazu ein Haken „angehängt“. Der Haken bleibt gespeichert.

**Fertig, wenn** ein Spielstand mit mehreren erfundenen Spielern in der Kopie keinen dieser Namen mehr enthält und sonst gleich ist, ein unbekannter Aufbau abgelehnt wird und ohne `gh` alles wie bisher geht.

---

**Nicht ausprobiert:** echtes Melden und `gh` mit dem Zugang der GitHub-App. Bitte beim Testen keine echten Berichte im Berichte-Repo anlegen, Tests laufen ohne Netz.

## 2026-12-28 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.168.1) auf.


Runde 27 war beim Lesen dieser Ergänzung schon fertig gebaut und übernommen (#213 bis #222). G192 bis G194 folgen deshalb danach, mit einem eigenen Blick auf die Sicherheit am Schluss.

### G192 Direkt nach dem Melden in Discord (1.169.0)

- Unter dem Link steht die Zeile mit „🌐 Vorschau und melden …“, danach „✓ Im Forum und im Repo (Nr. 48)“ mit „↗ Forum“ und „↗ Bericht“. Sie richtet sich nach dem, was im Fall steht, stimmt also auch nach einem Neustart.
- **Keine Doppelten:** Vor dem Senden holt das Werkzeug alle Berichte von GitHub, alle Seiten, ohne Pull Requests, und vergleicht das Feld `### Discord`. Fehlt auch nur eine Seite, wird nicht gemeldet. Verglichen werden die Nummern in der Adresse, ein Link mit `ptb.` oder mit der ersten Nachricht gilt als derselbe Beitrag.
- **Kleine Änderung am Bericht:** Das Feld `### Discord` steht jetzt immer in der Form `https://discord.com/channels/…`. Dein Import sucht nur nach dieser Schreibweise, ein Link mit `ptb.` wäre ihm sonst entgangen.
- Der weitere Status ist als Haken vorgewählt, zu sehen nur mit Rechten im Repo. Kommt er nicht an, steht das da, der Bericht bleibt.

### G193 Alle fehlenden auf einmal (1.170.0)

- **Trennen ging:** Der neue Weg `casereport.py` liest den Bericht aus der Falldatei, ohne den Fall zu öffnen. Der Reiter „Bugreport“ nutzt für das Zusammensetzen jetzt denselben Code. Ein Test vergleicht beide Wege an fünf verschiedenen Fällen, der Text ist gleich.
- **Dabei gefunden:** Beim Öffnen eines gemeldeten Falls füllte der angehängte Spielstand leere Felder nach (Reich, Jahr, Spielart), auch wenn du sie geleert hattest. Der Bericht in der Oberfläche sagte dann mehr als der gemeldete. Gemeldete Fälle bleiben jetzt, wie sie sind. Bei Entwürfen füllt er weiter nach.
- **Zweiter Fund derselben Prüfung:** Hattest du Grafikkarte und Arbeitsspeicher von Hand angehakt, galt der Haken nach dem Wiederöffnen des Falls nicht mehr, und die Angaben fehlten im Bericht. Behoben.
- „🌐 Melden …“ öffnet bei mehreren markierten Zeilen dieselbe Liste, nur mit diesen.
- Gesperrte Fälle und solche ohne Pflichtfeld lassen sich gar nicht anhaken, die übrigen mit Hinweis schon.
- Vor **jedem** Bericht holt das Werkzeug die Liste von GitHub neu. Bei `Unsure` hält es an, der nächste Start sieht zuerst nach. Lehnt GitHub einen einzelnen Bericht ab, zum Beispiel weil er zu lang ist, geht es mit den anderen weiter.
- Frisch gemeldete Fälle verschwinden sofort aus „Nur bei dir“, auch wenn die Seite sie noch nicht zeigt. Daneben steht, wie viele das sind.
