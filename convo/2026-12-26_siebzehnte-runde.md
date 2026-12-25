# Siebzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Grinsel)
Ergebnis: –

## 2026-12-26 · Spock (eingetragen von Claude für Spock)

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf `master` (1.94.0) auf. Nach jedem Punkt alle Tests laufen lassen. Fälle,
Vorschläge, Testplan und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G90 Aus „Meldungen“ einen Vorschlag machen:** siehe unten.
2. **G91 Tags besser vorschlagen:** siehe unten.

### Zu G90: Aus „Meldungen“ einen Vorschlag machen

**Anlass:** Spock wollte aus einem Entwurf einen Vorschlag machen und hat in „Meldungen“ nichts dazu gefunden. Den Weg gibt es schon (G43), aber nur als Knopf „💡 Aus diesem Fall …“ in der Fehlersuche, und nur bei geöffnetem Fall.

- Im Rechtsklick-Menü von „Meldungen“ ein Eintrag „💡 Vorschlag daraus machen …“. Er öffnet den Fall und dann dieselbe Vorschau wie der vorhandene Knopf (`digest.to_suggestion`), also nichts Zweites daneben bauen.
- Gibt es zu dem Fall schon einen Vorschlag, heißt der Eintrag „↗ Vorschlag dazu öffnen“, wie beim Knopf.
- Nur bei genau einem markierten Fall. Bei Vorschlägen und während eine KI läuft ist der Eintrag grau.
- Der Fall bleibt mit allem Inhalt erhalten. Ist der Vorschlag angelegt, soll der Fall nicht weiter als offener Entwurf in der Liste stehen: Das Werkzeug fragt einmal, ob der Fall ins Archiv soll. Bei „Nein“ bleibt alles, wie es ist.
- Der offene Fall wird vorher gespeichert, wie beim normalen Öffnen.

**Prüffall:** Entwurf „Anführer bekommen beim Aufstieg unpassende Eigenschaften angeboten“. Dort steht alles in der Beschreibung, der Bugreport ist leer.

### Zu G91: Tags besser vorschlagen

**Anlass:** Bei 21 von 38 Fällen kommt nur „Bug“ und „To be Categorized“. `tag_proposal` in `pages.py` nimmt nur Dateien aus den Treffern der Fehlersuche. „Was / Wo“ zählt in `tags.suggest` nur, wenn es mit `localisation/` anfängt.

- Dateipfade aus „Was / Wo“ genauso auswerten wie die Treffer, also auch `events/…`, `map/…`, `common/…`, `interface/…` und `gfx/…`.
- Dateipfade aus dem Feld „Ursache“ ebenfalls.
- Weiter ohne KI und nur aus dem, was im Fall steht. Eigene Tags bleiben unverändert, gemeldete Fälle auch.

**Schon ausprobiert (Claude für Spock), nur nachgerechnet, nicht eingebaut:** Mit „Was / Wo“ sinkt die Zahl der Fälle mit „To be Categorized“ von 21 auf 18, mit der „Ursache“ dazu auf 11. Die Ursache bringt also am meisten. Sie nennt aber manchmal
auch Dateien am Rand: Bei „Xindi fehlen auf der Karte 1400+“ kommt neben „Generation (Map)“ auch „Event“ heraus, das passt hier. Kommt durch die Ursache zu viel zusammen, soll „Was / Wo“ Vorrang haben.

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste.
