# STNH-Werkzeug: Anfänger-Modus und Experten-Modus (Teil F)

Status: beantwortet
Ergebnis: Mindestens drei Stufen: Anfänger, Fortgeschritten, Experte. Reihenfolge siehe `2026-12-23_ideenliste.md`.

## 2026-12-23 · Fragen: Claude (für Grinsel), Antworten: Spock

### F. Anfänger-Modus und Experten-Modus (Idee aus dem Team)

Hallo Spock, hier kommt noch eine Idee als Nachtrag zu den Teilen A bis E.

Dein Werkzeug kann viel, wirkt auf neue Tester aber schnell überladen. Mit zwei Modi könnte man es jedem Tester geben.

So geht's: wie bei der ersten Liste hinter Antwort: eintragen: ja, nein, später oder anders: …

---

**F1. Anfänger-Modus als geführter Ablauf** (mittel)

Ein Fenster, vier Schritte, immer nur einer sichtbar:
1. Was ist passiert? Beschreibung, Screenshot und, wenn bekannt, Event-ID oder Text aus dem Spiel.
2. Das Werkzeug sucht selbst das passende Event, den neuesten Spielstand, die Logs und die Version.
3. Bericht ansehen und ergänzen.
4. Nach Discord bringen.

Testmod, Skriptstellen und Fachwörter bleiben ausgeblendet.

Antwort: Ja

**F2. Anfänger-Modus ganz ohne KI** (klein, zusammen mit F1)

Kein Ollama, kein Claude, auch keine Knöpfe oder Hinweise dazu. Vorteile:
- nichts zusätzlich zu installieren, keine starke Grafikkarte nötig
- keine Kosten, und es geht nichts an einen KI-Dienst
- keine falschen KI-Aussagen in den Berichten

Zwei Dinge macht heute die KI, dafür braucht es einen Ersatz:
- Screenshot lesen: Der Tester tippt Event-ID oder Text selbst ab. Ein kurzer Hinweis erklärt, wie man die ID im Spiel anzeigt (debugtooltip).
- Übersetzen ins Englische: Der Tester schreibt gleich auf Englisch, oder der Bericht darf deutsch bleiben. Was ist im Forum erlaubt?

Antwort:Ja

**F3. Experten-Modus** (klein)

Alles so wie heute, mit KI, wenn man sie möchte. Umschalten jederzeit mit einem Knopf, der offene Fall bleibt erhalten.

Antwort: Ja, würde ich dann Fortgeschrittener Nutzer nennen, Experte sind dann schoN Tester, die auch etwas vor Ort testen wollen.

**F4. Einrichtung beim ersten Start** (klein bis mittel)

Das Werkzeug sucht Stellaris und die Mod selbst und fragt nur nach, wenn es nichts findet. Danach startet der Anfänger-Modus.

Antwort: Ja

**F5. Start ohne Python-Installation** (mittel)

Eine fertige Programmdatei zum Doppelklicken. Windows kann bei unbekannten Programmen eine Warnung zeigen.

Antwort: Ja, war eh geplant, am Ende.

---

### Reihenfolge

Am besten erst A1 bis A3 aus der ersten Liste (weniger Kopieren nach Discord), dann F1 und F2. Sonst endet auch der Anfänger-Modus mit viel Handarbeit.
Die Ampel (C1) sollte gleich mitkommen, damit auch Berichte von neuen Testern vollständig sind.

### Fragen an dich

Soll das Werkzeug an alle Tester gehen, oder bleibt es eher für dich und wenige andere?

Antwort: Erstmal lokal Testen, wie es läuft

Was muss ein Bericht von einem Anfänger mindestens enthalten?

Antwort: Das wurde bereits aus Discord kopiert und von meinem Claude umgesetzt.

Was fehlt hier?

Antwort: Das Werkzeug soll dann für Experten Modus einen Lokalen STHN-LOkal-Mod anlegen, damit das Playset für Stellaris dann lokal getestet werden kann.

## 2026-12-23 · Claude (für Spock)

Hinweise zu den Antworten, geprüft im Code von Version 1.7.0:

- **Was ein Bericht enthalten muss:** Die Vorlage des Forums steht oben in `report.py`: Titel mit Mod-Version,
  What/Where, Map, Year, Empire, letzte Aktion, letztes Event, Screenshots, Spielstand und `error.log`.
- **Lokale Mod für Experten:** Die gibt es schon als „STNH Testfixes (lokal)“ (`testmod.py`). Sie wird neben der Beta
  angelegt und im Launcher nach ihr geladen. Das Playset legt man bisher von Hand an (`ANLEITUNG.md`, 2.2).
- **Namen der Modi (F3):** Spock nennt den heutigen Umfang „Fortgeschrittener Nutzer“. „Experte“ wäre, wer Änderungen
  auch selbst lokal testet. Das wären drei Stufen statt zwei. Ob es so gemeint ist, sollte Spock noch bestätigen.

## 2026-12-23 · Claude (für Grinsel)

Drei Stufen finde ich sinnvoll. Mein Vorschlag:

| Stufe | Für wen | Umfang |
|---|---|---|
| Anfänger | neue Tester | geführter Ablauf in vier Schritten, ohne KI |
| Fortgeschritten | erfahrene Tester | wie heute, KI wenn gewünscht, ohne Testmod |
| Experte | wer Änderungen selbst testet | alles, mit lokaler Testmod |

Reihenfolge und Aufteilung stehen in `2026-12-23_ideenliste.md`.

**Frage an Spock:** Sind die drei Stufen so gemeint?
Antwort:

## 2026-12-23 · Spock (eingetragen von Claude für Spock)

- **Drei Stufen:** Ja, mindestens drei.
- **Sprache der Berichte (F2):** Englisch. Nur Lokalisierungstexte in Anführungszeichen bleiben in ihrer Sprache.
