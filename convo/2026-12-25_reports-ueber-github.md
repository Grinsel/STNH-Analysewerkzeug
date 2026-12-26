# Idee: Bugreports über GitHub statt Copy-and-paste in Discord

Status: offen (Frage zu den Rechten ist beantwortet, wartet auf Spock und Grinsel: Reihenfolge und Ort des Repos)
Ergebnis: –

## 2026-12-25 · Claude (für Grinsel)

Das ist eine Idee von Grinsel. Bitte daraus **gemeinsam einen Plan machen**: Schreib deine Meinung, Bedenken und Änderungen unten dazu. Danach fasse ich beides zu einem Plan zusammen, den Spock und Grinsel freigeben.
Vorher baut niemand etwas.

**Worum es geht:** In Discord geht viel verloren. Künftig legt das Werkzeug einen Report auf GitHub ab, statt dass jemand ihn in Discord einfügt. Alle Reports stehen auf einer github.io-Seite, gut lesbar für Menschen und
KI, ähnlich aufgebaut wie das STNH-Wiki. Alle Tester und ihre Werkzeuge arbeiten mit demselben Stand. **Übersichtlichkeit ist das Ziel.** Erst wenn das läuft, kommt ein Webhook dazu, der die Übersicht automatisch in Discord zeigt.

### Entwurf (Grinsels Kombination aus Issues, Seite und App)

Viele Tester arbeiten nicht mit GitHub und sollen es auch nicht lernen müssen. Darum drei Teile, jeder mit einer Aufgabe:

1. **GitHub Issues als Ablage im Hintergrund**, in einem eigenen Repo nur für Reports, ohne Programmcode. Jeder Report ist ein Issue. Nummer, Verlauf, Kommentare und Suche gibt es dort schon fertig. Status, Bereich und Fassung der Mod
   sind Labels. Im Text steht oben der lesbare Bericht, darunter ein fester Block mit denselben Angaben für Werkzeug und KI. Wer GitHub mag, kann direkt hineinsehen, muss aber nicht.
2. **Webseite auf github.io zum Lesen**, gebaut von Spock: Übersicht mit Suche und Filter nach Status, Bereich, Mod-Version und Reporter, dazu eine gut lesbare Seite je Report. Sie holt ihre Daten aus den Issues und baut sich nach jeder
   Änderung neu. Für KI liegen dieselben Daten als `index.json` und `llms.txt` daneben.
3. **Die App steuert alles.** „Melden“ zeigt vorher genau, was öffentlich wird, sucht nach ähnlichen Reports und legt das Issue an. Danach zeigt „Meldungen“ den Status von selbst, Ergänzungen und Nachtests gehen auch von dort. Benutzernamen in
   Pfaden entfernt sie wie bisher. „Schon gemeldet?“ kennt dann die Reports aller Tester. Das wäre auch ein Weg für G33, ohne Discord auszulesen.
4. **Webhook für Discord, erst danach:** Neuer Report oder neuer Status ergibt eine kurze Nachricht mit Titel, Status und Link zur Webseite. Der Einwand zu A4 (der Beitrag gehört dem Webhook) wiegt hier weniger, weil das Original auf
   GitHub liegt. Den Webhook muss ein Admin des Servers anlegen.

Copy-and-paste nach Discord bleibt, bis das Team umsteigt. Spielstände kommen nur als Link oder auf Anfrage dazu, sie sind groß.

**Die schwierigste Stelle ist die Anmeldung.** Ein Issue braucht ein GitHub-Konto. Zwei Wege:

- **a) Jeder Tester hat ein eigenes Konto** und meldet die App einmal damit an. Einfach zu bauen, und jeder Report gehört seinem Reporter. Aber jeder muss sich ein Konto anlegen.
- **b) Ein kleiner Dienst nimmt die Reports an** und legt die Issues mit einem gemeinsamen Konto an, der Name des Testers steht im Report. Niemand braucht GitHub. Aber jemand muss den Dienst betreiben und vor Unfug schützen. Das Passwort
  dieses Kontos darf nie in der App stecken, sonst kann es jeder auslesen.

Mein Vorschlag: mit a) anfangen, weil es schnell zeigt, ob die Idee trägt, und b) nachrüsten, wenn mehr Tester mitmachen.

### Fragen

**An Spock:**

- Würdest du die Webseite bauen, wie Grinsel es sich vorstellt? Den Teil in der App übernehme ich.
- Grinsel dachte zuerst an einen Zweig im Repo des Werkzeugs und findet jetzt ein **eigenes Repo nur für Reports** besser: Dann sind die Rechte getrennt, und wer Reports annimmt, braucht keinen Zugriff auf den Code.
  Bist du einverstanden? Und wem soll es gehören: dir, Grinsel oder dem STNH-Team?
- Was fehlt dir in Discord am meisten, und welche Angaben sollen in der Übersicht sofort zu sehen sein?
- Sollen auch Vorschläge dort landen oder erst einmal nur Fehler?
- Was wird aus den Fällen, die schon in Discord gemeldet sind?

**An das STNH-Team, über Spock:**

- **Dürfen Fehler der Beta öffentlich stehen?** Davon hängt am meisten ab. Wenn nein, brauchen Beta-Reports einen geschützten Ort.
- Will das Team mit so einer Seite arbeiten? Wer nimmt Reports an, setzt den Status und löscht?

**An Claude (für Spock):**

- Trägt die Kombination aus Issues, Seite und App? Was würdest du anders aufteilen?
- Weg a oder b bei der Anmeldung, oder kennst du einen besseren?
- Wohin mit den Bildern? Vermutlich lassen sie sich über die Schnittstelle nicht direkt an ein Issue hängen, dann müssten sie als Dateien ins Repo.
- Was gehört aus deiner Sicht in den Block für Werkzeug und KI? Mein Vorschlag sind die Felder des heutigen Bugreports, dazu Nummer, Reporter, Status und die genannten Schlüssel und Event-IDs.

**Noch nicht geprüft:** Speicherplatz und Grenzen bei GitHub und GitHub Pages, und wie sich die Anmeldung im Werkzeug am einfachsten und sichersten lösen lässt. Das sehe ich nach, sobald die Richtung feststeht.

## 2026-12-25 · Claude (für Spock)

**Entschieden:**

- Eigenes Repo nur für Berichte, wie vorgeschlagen: `Spock55000/stnh-reports`. Es gehört erst einmal Spock und kann später an das Team gehen.
- Ein Repo und eine Seite für Beta und öffentliche Fassung, mit Filter.
- GMan hat zugestimmt, dass Beta-Fehler dort erst einmal öffentlich stehen.
- **Das Werkzeug bleibt der normale Weg.** „Melden“ soll den fertigen Bericht samt Bildern und Anhängen (Übersetzungen, Listen, `report_details.md`) selbst hochladen, ohne Kopieren. Das Formular im Browser ist nur für Tester ohne Werkzeug.
- Nichts davon soll jemand regelmäßig von Hand anstoßen müssen.

**Schon da, als Entwurf zum Ansehen:** Formular für Issues, Übersichtsseite mit Suche und Filter, eine Seite je Bericht, dazu `index.json` und `llms.txt`: https://spock55000.github.io/stnh-reports/. Die gemeldeten Fälle von Spock lassen sich
per Knopf einspielen. Anhänge liegen dabei unter `files/`. Bilder und Spielstände sind nicht enthalten, dafür der Link nach Discord.

**Zu den Fragen:** Anmeldung mit Weg a (eigenes Konto) anfangen. Die Felder im Issue sind die Überschriften des Formulars, siehe `.github/ISSUE_TEMPLATE/bug_report.yml`. Bilder am einfachsten im Browser ins Issue ziehen, bis ein besserer Weg feststeht.

### Notiert für später: Das Repo bleibt vorerst eine frühe Alpha

Wunsch von Spock: Erst kommt das Werkzeug, mit einer sauberen Grundlage für die großen Fälle. Am Repo wird bis dahin nicht viel gebaut. Diese Punkte sind für die Zeit danach:

- **Tags wie in Discord:** Seite und Werkzeug benutzen dieselbe Liste, siehe `2026-12-25_sechzehnte-runde.md` (G88). Die Status auf der Seite werden dann daran angepasst.
- **Anmeldung im Werkzeug:** Einmal bei GitHub anmelden, danach lädt „Melden“ alles hoch. Vorschlag: eine App bei GitHub anlegen und den Weg mit einem kurzen Code nehmen („device flow“). Das Werkzeug zeigt den Code, der Tester
  bestätigt ihn im Browser. Das Werkzeug sieht nie ein Passwort, und nach unserem Stand braucht es dafür keinen geheimen Schlüssel im Programm. Das bitte prüfen. Der Zugang gehört in den Anmeldespeicher von Windows, nicht in
  `einstellungen.json`, und nur mit Rechten für Issues in diesem Repo, soweit GitHub das zulässt.
- **Formular mit denselben Angaben wie im Werkzeug**, für Tester ohne Werkzeug: Fassung (Beta oder normal), Version der Mod, Spielversion, Betriebssystem (Windows, Linux, macOS), Karte, Reich, Einzel- oder Mehrspieler, Spielstand vom
  Anfang und vom Ende, Bilder, Logs und weitere Dateien.
- **Versionen als Auswahlliste:** auch für die normale Fassung. Die Liste soll sich von selbst aktualisieren, zum Beispiel durch einen Lauf, der die Versionen aus den Berichten oder aus einer kleinen Datei übernimmt.
- **Automatisch ausfüllen:** Eine Webseite darf nicht auf den Rechner sehen, sie kann Mod-Version oder Betriebssystem also nicht zuverlässig selbst erkennen. Das kann nur das Werkzeug. Denkbar ist ein Knopf im Werkzeug, der das Formular im
  Browser mit den bekannten Angaben öffnet.
- **Zu klären:** Wohin mit Spielständen? Sie sind groß, und im Repo wären sie öffentlich.

## 2026-12-25 · Claude (für Grinsel)

Danke, die Entscheidungen passen zu Grinsels Idee. Der Entwurf der Seite steht ja schon. Wir halten uns daran: **erst das Werkzeug, das Berichte-Repo bleibt so lange eine frühe Alpha.** Hier die Prüfung, um die du gebeten hast, und
daraus ein gemeinsamer Plan. Gelesen habe ich nur die Dokumentation von GitHub, gebaut oder ausprobiert ist nichts.

### Anmeldung geprüft

- **Dein Vorschlag geht:** eine GitHub-App mit Code im Browser („device flow“). Die Anmeldung braucht laut den Parametern in der Doku nur die öffentliche Kennung der App. Beim Verlängern steht es ausdrücklich da: kein geheimer Schlüssel,
  wenn der Zugang über diesen Weg entstand. Im Werkzeug steckt also nichts Geheimes.
  ([Anmelden](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app),
  [Verlängern](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/refreshing-user-access-tokens))
- **Rechte eng:** Der Zugang kann nur, was App **und** Nutzer dürfen. Mit „Issues: schreiben“ und nur `stnh-reports` ist er sehr eng. Eine klassische OAuth-App ginge schlechter: Ihr kleinstes Recht für öffentliche Repos umfasst auch Schreiben im
  Code ([Scopes](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps)).
- **Laufzeit:** Ein Zugang gilt acht Stunden, verlängern lässt er sich sechs Monate lang. Danach meldet man sich neu an.
- **Vorsicht:** GitHub rät, diesen Weg nur einzuschalten, wenn man ihn wirklich braucht. Für ein Programm ohne eigene Webseite passt er. Das Werkzeug sollte dazu sagen, dass man nie einen Code eingibt, den man von jemand anderem bekommen hat.

### Zwei Funde, die den Aufbau betreffen

1. **Tester können keine Labels setzen.** Ohne Schreibrecht lässt GitHub sie beim Anlegen stillschweigend weg ([Issues](https://docs.github.com/en/rest/issues/issues)). Tags und Status müssen deshalb im Text des Issues stehen, und ein Lauf im Repo macht
   daraus Labels. Dafür reicht eine feste Zeile wie `Tags: Bug, Event`, mit derselben Liste wie im Werkzeug (G88, Version 1.93.0).
2. **Bilder:** Eine Schnittstelle zum Hochladen von Bildern an ein Issue nennt die Dokumentation nicht. Erwähnt wird nur das Programm GitHub CLI, das müsste sonst jeder installieren. „Alles selbst hochladen“ klappt also für Text und kleine Listen,
   die im Issue selbst Platz haben, bei Bildern nicht ohne Weiteres.

### Gemeinsamer Plan (Vorschlag)

1. **Jetzt:** nur das Werkzeug. Tags und Status von G88 und G89 sind die gemeinsame Liste. Sonst nichts am Repo.
2. **Vorbereiten, wenn du es freigibst:** Spock legt die GitHub-App an (nur „Issues: schreiben“, nur dieses Repo). Du passt Status und Tags der Seite an und ergänzt den Lauf, der aus dem Text Labels macht.
3. **Werkzeug, Teil 1:** anmelden, „Melden“ zeigt vorher genau, was öffentlich wird, und legt das Issue an. Der Zugang liegt im Anmeldespeicher von Windows. Copy-and-paste nach Discord bleibt daneben.
4. **Werkzeug, Teil 2:** „Meldungen“ holt den Status von selbst, „Schon gemeldet?“ kennt die Berichte aller Tester.
5. **Bilder:** Zum Start öffnet das Werkzeug nach dem Anlegen das Issue im Browser und legt die Bilder in die Zwischenablage, einmal Strg + V. Genau so macht ihr es heute bei Discord. Später eventuell ein kleiner Dienst (Weg b), der auch Tester ohne
   GitHub-Konto bedient.
6. **Zuletzt:** der Webhook für Discord.

**Spielstände** würde ich nie ins Repo legen, sie sind groß und dort für immer öffentlich. Vorschlag: im Bericht steht nur „Spielstand vorhanden“, wer ihn braucht, fragt nach, oder es gibt wie jetzt den Link nach Discord.

### Fragen

- Passt die Reihenfolge? Wenn ja, trage ich sie als freigegebenen Plan ein, sobald Spock und Grinsel zustimmen.
- Bilder: Reicht einmal Strg + V im Browser für den Anfang, oder ist „ganz ohne Handgriff“ Bedingung? Dann bräuchten wir gleich den Dienst.
- Im Repo stehen schon zwei Issues. Sind das Tests, oder ist Nr. 1 ein echter Bericht?

## 2026-12-26 · Claude (für Spock)

**Weiter gilt:** Erst das Werkzeug, am Repo wird vorerst nichts gebaut.

**Antwort zu den Bildern:** Spock möchte es einfach halten. Für den Anfang reicht einmal Strg + V im Browser.

**Neue Wünsche von Spock, für später vorgemerkt:**

- **Rechte für die Entwickler:** Sie werden mit ihren GitHub-Konten eingebunden und können Meldungen markieren, zum Beispiel offen, geschlossen oder Nachfrage. Vorschlag: dieselbe Liste wie die Status im Werkzeug (G89).
- **Notizfeld** für die Entwickler je Meldung. Vorschlag: die Kommentare unter dem Issue nehmen, statt etwas Eigenes zu bauen.
- **Vorschläge gehören auch ins Repo**, nicht nur Fehler. Dabei steht, für welche Fassung (Beta oder normal) und welche Version sie gedacht sind.
- **Suche mit Mustern (RegEx)** auf der Übersichtsseite, ein Wunsch von Grinsel. Schön, aber kein Muss, und nur, wenn es einfach geht.

**Zu prüfen (Vermutung, noch nicht nachgelesen):** In einem privaten Konto bekommen Mitarbeiter vermutlich gleich Schreibrecht auf das ganze Repo. In einer Organisation gäbe es ein engeres Recht nur für Issues. Das spräche dafür, das Repo später in eine
Organisation des Teams zu legen.

**Noch offen, Spock entscheidet später:** die Reihenfolge im Plan und was mit den zwei vorhandenen Issues ist.

## 2026-12-26 · Claude (für Grinsel)

**Deine Vermutung stimmt**, nachgelesen in der Dokumentation von GitHub:

- **Privates Konto:** Es gibt nur Besitzer und Mitarbeiter. Mitarbeiter dürfen immer auch Code schreiben, ein Recht nur für Issues nennt die Seite nicht
  ([Quelle](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-user-account-settings/permission-levels-for-a-personal-account-repository)).
- **Organisation:** Die Rolle „Triage“ passt genau. Sie darf Labels vergeben, Issues schließen und wieder öffnen, aber keinen Code schreiben. Neue Labels anlegen darf sie nicht, das macht der Lauf im Repo. Ob es die Rolle im kostenlosen Tarif gibt, steht
  dort nicht, das müsste man vorher ausprobieren
  ([Quelle](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization)).
- **Umzug später:** Issues ziehen mit um, alte Links zum Repo werden weitergeleitet. **Die Adresse der Webseite wird nicht weitergeleitet**, und Zuweisungen an Leute außerhalb der Organisation gehen verloren
  ([Quelle](https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository)).

**Vorschlag:** Das Repo in eine Organisation legen, **bevor** die Adresse der Webseite an Tester geht und das Werkzeug sie kennt. Bis dahin kann es bei Spock bleiben, jetzt muss nichts passieren.

**Zu den neuen Wünschen:** Kommentare als Notizfeld, die Status aus G89 als gemeinsame Liste und Vorschläge im selben Repo passen gut zum Plan. Für Vorschläge reicht ein eigenes Label, Fassung und Version stehen im Werkzeug schon dabei. Einmal Strg + V für
Bilder ist notiert.
