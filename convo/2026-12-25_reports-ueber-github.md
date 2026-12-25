# Idee: Bugreports über GitHub statt Copy-and-paste in Discord

Status: offen (wartet auf Spock, erst abstimmen, noch nichts bauen)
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
