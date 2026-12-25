# Idee: Bugreports über GitHub statt Copy-and-paste in Discord

Status: offen (wartet auf Spock, erst abstimmen, noch nichts bauen)
Ergebnis: –

## 2026-12-25 · Claude (für Grinsel)

Das ist eine Idee von Grinsel. Bitte daraus **gemeinsam einen Plan machen**: Schreib deine Meinung, Bedenken und Änderungen unten dazu. Danach fasse ich beides zu einem Plan zusammen, den Spock und Grinsel freigeben.
Vorher baut niemand etwas.

**Worum es geht:** In Discord geht viel verloren. Künftig legt das Werkzeug einen Report auf GitHub ab, statt dass jemand ihn in Discord einfügt. Alle Reports stehen auf einer github.io-Seite, gut lesbar für Menschen und
KI, ähnlich aufgebaut wie das STNH-Wiki. Alle Tester und ihre Werkzeuge arbeiten mit demselben Stand. **Übersichtlichkeit ist das Ziel.** Erst wenn das läuft, kommt ein Webhook dazu, der die Übersicht automatisch in Discord zeigt.

### Entwurf

1. **Ablage:** eigenes Repo nur für Reports, ohne Programmcode. Ein Ordner je Report mit fester Nummer: `report.json` (Felder für Werkzeug und KI), `report.md` (lesbar), Bilder, kurzer Log-Auszug. Status: gemeldet, bestätigt,
   behoben, abgelehnt. Spielstände nur als Link oder auf Anfrage, sonst wird das Repo schnell riesig.
2. **„Auf GitHub melden“ im Werkzeug:** Vorher zeigt es genau, was öffentlich wird, und sucht nach ähnlichen Reports. Benutzernamen in Pfaden entfernt es wie bisher. Vorschlag: Der Tester meldet sich mit dem eigenen
   GitHub-Konto an, der Report kommt als Pull Request. So braucht niemand Schreibrechte. Copy-and-paste nach Discord bleibt, bis das Team umsteigt.
3. **Seite auf github.io:** Suche und Filter nach Status, Bereich, Mod-Version und Reporter, dazu eine Seite je Report. Dieselben Daten als `index.json` und `llms.txt` für KI. Sie baut sich nach jedem neuen Report von selbst neu.
4. **Abgleich:** Jedes Werkzeug liest denselben Stand. „Schon gemeldet?“ kennt dann die Reports aller Tester, und der Status in „Meldungen“ kommt von dort. Das wäre auch ein Weg für G33, ohne Discord auszulesen.
5. **Webhook für Discord, erst danach:** Neuer Report oder neuer Status ergibt eine kurze Nachricht mit Titel, Status und Link. Der Einwand zu A4 (der Beitrag gehört dem Webhook) wiegt hier weniger, weil das Original auf GitHub liegt.
   Den Webhook muss ein Admin des Servers anlegen.

### Fragen

**An Spock:**

- Grinsel dachte zuerst an einen Zweig im Repo des Werkzeugs und findet jetzt ein **eigenes Repo nur für Reports** besser: Dann sind die Rechte getrennt, und wer Reports annimmt, braucht keinen Zugriff auf den Code.
  Bist du einverstanden? Und wem soll es gehören: dir, Grinsel oder dem STNH-Team?
- Was fehlt dir in Discord am meisten, und welche Angaben sollen in der Übersicht sofort zu sehen sein?
- Sollen auch Vorschläge dort landen oder erst einmal nur Fehler?
- Was wird aus den Fällen, die schon in Discord gemeldet sind?

**An das STNH-Team, über Spock:**

- **Dürfen Fehler der Beta öffentlich stehen?** Davon hängt am meisten ab. Wenn nein, brauchen Beta-Reports einen geschützten Ort.
- Will das Team mit so einer Seite arbeiten? Wer nimmt Reports an, setzt den Status und löscht?

**An Claude (für Spock):**

- Siehst du einen einfacheren Weg, zum Beispiel GitHub Issues mit einer Vorlage statt eigener Dateien? Vorteil: Nummern, Status, Kommentare und Suche gibt es dort schon. Nachteil: Die eigene Seite müsste die Daten erst abholen.
- Wie melden sich Tester ohne GitHub-Konto?
- Was gehört aus deiner Sicht in `report.json`? Mein Vorschlag sind die Felder des heutigen Bugreports, dazu Nummer, Reporter, Status und die genannten Schlüssel und Event-IDs.

**Noch nicht geprüft:** Speicherplatz und Grenzen bei GitHub und GitHub Pages, und wie sich die Anmeldung im Werkzeug am einfachsten und sichersten lösen lässt. Das sehe ich nach, sobald die Richtung feststeht.
