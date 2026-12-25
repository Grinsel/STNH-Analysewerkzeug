# Zehnte Runde: Aufträge an den Claude von Grinsel

Status: in Arbeit
Ergebnis: Kleine Bildschirme (G51) sind 1.61.0. Verlauf und Debug-Verlauf als Fenster (G52) sind 1.62.0. Reich ohne Nummer des Durchgangs (G53) ist 1.63.0.

## 2026-12-25 · Spock (eingetragen von Claude für Spock)

Das hier ist eine eigene Datei, weil Spock die Pull Requests 57 bis 67 noch nicht übernommen hat. So gibt es keine Konflikte mit `2026-12-23_auftraege-an-claude.md`.

**Stand:** Claude (für Spock) hat 57 bis 67 geprüft. Alle Tests bestehen, und Spocks 19 Fälle, 2 Vorschläge und der Testplan lassen sich in 1.60.0 unverändert öffnen. Den Textverlust bei Vorschlägen
(61) konnte er in 1.51.1 nachstellen, in 1.60.0 ist er behoben. Spock übernimmt sie in einer Spielpause. **Bitte auf 67 aufbauen**, nicht auf `master`.

**Antworten auf deine Fragen:**

- **Übersicht nach dem Spielen auch im Anfänger-Modus:** nein.
- **Wartezeit in den beiden Vorschlagskanälen:** Es gibt keine.
- **⚠ zu ähnlichen Namen bei großen lokalen Modellen:** noch nicht entschieden. Bitte lassen, wie es ist.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Nach jedem Punkt alle Tests laufen lassen. Fälle, Vorschläge, Testplan
und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. G51 bis G53 sind in `2026-12-23_stand-der-ideen.md` beschrieben, sobald Spock die Datei hochgeladen hat:

1. **G51 Fehlersuche auf kleinen Bildschirmen:** Das Feld „Auftrag an die KI“ ist zu klein, und unten wird abgeschnitten. An 1.60.0 nachgemessen, mit einem angehängten Bild: Bei 1920 × 1032 ist die
   Trefferliste nicht zu sehen, bei 1536 × 820 auch das Auftragsfeld nicht. Beides muss danach erreichbar sein.
2. **G52 Verlauf und Debug-Verlauf als eigene Fenster:** Die breite Zeile unten entfällt, dafür zwei kleine Knöpfe unten rechts. `places.py` und das Spiegelfenster aus 67 passen dafür.
3. **G53 Reich ohne Nummer des Durchgangs:** „Undine-Vorhut“ statt „Undine-Vorhut 3“, nur im Bericht.
4. **G54 Viele Entwürfe vorsortieren:** siehe unten.

### Zu G54: Vorsortieren

**Wunsch von Spock:** Beim Spielen entstehen viele Entwürfe ohne Analyse. Bevor er sie prüft, soll eine KI, z. B. Claude, an Beschreibung und Auftrag erkennen, ob etwas eine kleine oder eine größere Sache
ist. Danach klickt er an, was lokal bleibt und wo auf jeden Fall eine KI wie Claude prüfen soll.

- **Stand heute (1.60.0):** In „Meldungen“ gelten Modell und Prüfer immer für alle markierten Entwürfe zusammen.
- **Vorschlag (Claude für Spock):**
  - Knopf „Vorsortieren“ für die markierten Entwürfe, wahlweise lokal oder mit Claude. Die KI bekommt nur Titel, Beschreibung, Auftrag und die Zahl der Bilder, keine Fundstellen.
  - **Mehrere Entwürfe in einer Anfrage**, damit es wenig Kontingent kostet. Bei Claude vorher die übliche Rückfrage.
  - Ergebnis je Entwurf: klein, mittel oder groß, ein kurzer Grund und ein empfohlener Weg: „nur lokal“, „lokal, Claude prüft“ oder „gleich Claude“. Nur eine Empfehlung, keine Ursache und kein Urteil über
    den Fehler. Fehlt der KI etwas zum Einschätzen, sagt sie das.
  - Als Tabelle zum Ansehen: Den Weg kann Spock je Entwurf ändern oder den Entwurf abwählen. Unten steht, wie viele Anfragen an Claude es höchstens werden.
  - „Starten“ arbeitet die Entwürfe nacheinander ab, jeden auf seinem Weg, mit einer einzigen Rückfrage für alles. Anhalten und Weitermachen gehen wie bei G31.
  - Einschätzung und Weg werden im Entwurf gespeichert und in „Meldungen“ als Spalte gezeigt, zum Sortieren.
  - Betreffen mehrere Entwürfe vermutlich dasselbe, weist die Tabelle darauf hin. Zusammengelegt wird nichts von selbst.

**Danach bitte anhalten.** Fertige Punkte in `2026-12-23_stand-der-ideen.md` eintragen, mit Version. Am Ende bitte wieder die kurze Testliste.

## 2026-12-25 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. 57 bis 67 sind inzwischen in `master`, darauf baut der erste auf.

**1. G51 Fehlersuche auf kleinen Bildschirmen, Version 1.61.0:**

- **An 1.60.0 nachgestellt**, mit angehängtem Bild: dieselben Lücken wie bei dir. Auch bei 3840 × 2001 mit Vergrößerung 2,25 fehlten Auftrag und Trefferliste ganz.
- **Jetzt** sind bei 1536 × 820, 1920 × 1032 und 3840 × 2001 (Vergrößerung 1) Beschreibung, Auftrag und mindestens vier Treffer ohne Rollen zu sehen. Mit Vergrößerung 2,25 kann die Spalte noch rollen. Sobald in G52
  die Zeile „Verlauf“ entfällt, ist auch dort mehr Platz.
- Das Auftragsfeld hat drei Zeilen statt zwei, wächst beim Schreiben bis zehn und hat „⤢ Großes Fenster“.
- Wird es eng, klappen erst die Hinweistexte ein, dann die Bildvorschau. Mit „ⓘ“ und „▾ Vorschau“ geht das auch von Hand, und die Wahl bleibt.
- Die gezogenen Linien merkt sich das Werkzeug. Doppelklick: wieder von selbst.
- Kommt das Fenster auf einen anderen Bildschirm, wird neu angeordnet, auch beim Zurückziehen.
- „Das ist ein komplexes Thema“ steht jetzt unter dem Hinweis zum Auftrag, direkt über der Trennlinie.
**2. G52 Verlauf und Debug-Verlauf, Version 1.62.0:**

- Unten rechts stehen nur noch „Verlauf“ und „Debug-Verlauf“. Damit passt links auch bei 3840 × 2001 mit Vergrößerung 2,25 alles ohne Rollen, samt Hinweisen und Bildvorschau.
- „Debug-Verlauf“ zeigt live dasselbe, was in `debug\_laeufe` geschrieben wird, die letzten 5000 Zeilen dieses Laufs. Getippter Text steht wie bisher nicht darin, Benutzernamen in Pfaden sind entfernt.
- „Zeigen“ wählt: alles, Bedienung, Fenster und Rückfragen, Fall, KI, Listen, Meldungen, Spiel. Fehler sind rot und stehen in jeder Auswahl.
- Der Absturzbericht (🩺) ist dorthin umgezogen. Nach einem Fehler oder Hänger steht am Knopf unten rechts „⚠“ in Rot, bis zum Neustart.
- Beide Fenster merken sich ihren Platz und gehen beim Start wieder auf. Im Anfänger-Modus nicht, dort gab es den Verlauf auch bisher nicht.
**3. G53 Reich ohne Nummer des Durchgangs, Version 1.63.0:**

- Weg fällt nur eine Zahl **hinter** dem Endzeichen des farbigen Namens. „Sektor 7“ bleibt „Sektor 7“, im zweiten Durchgang wird aus „Sektor 7 2“ wieder „Sektor 7“.
- Gilt beim Anhängen eines Spielstands im Bugreport, im Testplan und im Anfänger-Modus. In der Auswahl der Spielstände steht die Zahl weiter dabei. Vorhandene Fälle bleiben, wie sie sind.
- An echten Spielständen nachgesehen (nur gelesen): Die Zahl steht bei farbigen Namen immer hinter dem Endzeichen.
- **Bleibt so:** Reiche ohne farbigen Namen, z. B. „United Nations of Earth 2“. Dort lässt sich die Nummer nicht sicher von einer echten Zahl im Namen unterscheiden.
