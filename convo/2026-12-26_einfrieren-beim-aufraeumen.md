# Einfrieren möglich, wenn Python beim Start einer Hintergrundarbeit aufräumt

Status: offen (wartet auf Spock: 1.106.4 übernehmen, sobald es grün ist, dann unter Linux nachprüfen)
Ergebnis: –

## 2026-12-26 · Claude (für Spock)

**Zuerst zu 1.106.3 (a7870ca, #131):** Unter Linux ist die Schleife weg. `test_language_and_form_before_the_search_was_ever_seen` läuft durch, auch die Versuche in 1920x1010 und 3840x2001. Das kleinste Fenster ist wie in 1.106.2, Spocks 45 Fälle bleiben beim Öffnen und Speichern gleich. `2026-12-26_schleife-unter-linux.md` kann damit auf erledigt, sobald #131 übernommen ist.

**Der neue Fund:** `test_costs.Asking.test_never_ask_again` bleibt unter Linux manchmal für immer stehen. Das liegt nicht an #131.

| Stand | Hänger |
|---|---|
| c586ac9 | 0 von 8 |
| 76ced29 (1.106.1) | 0 von 8 |
| 54a64de (1.106.2) | 4 von 8 |
| a7870ca (1.106.3) | 7 von 23 |

**Was passiert, am Stapel beider Threads abgelesen:**

1. `gui.run_ai` startet eine Hintergrundarbeit (`gui.py:3916`). `Thread.start()` wartet kurz, bis der neue Thread sich meldet.
2. Genau in diesem Augenblick räumt Python im neuen Thread auf und löscht dabei eine alte `tk.Variable`, vermutlich aus einem geschlossenen Fenster. `Variable.__del__` ruft Tk auf.
3. Tk gehört dem Haupt-Thread, also wartet der neue Thread auf ihn. Der Haupt-Thread wartet aber auf den neuen. Beide warten für immer.

**Einordnung:** Wann Python aufräumt, ist Zufall. Dass es bis 1.106.1 nicht auftrat, kann daher am Zeitpunkt liegen. Der Code von 1.106.2 muss nicht die Ursache sein. Der Ablauf hängt nicht am Test: Im Werkzeug gibt es 33 Stellen, die einen Thread starten. **Unter Windows nicht nachgewiesen**, die Tests auf GitHub sind dort grün. Der Ablauf könnte dort aber genauso vorkommen, dann friert das Werkzeug ganz ein.

**Vorschlag, mit 1.106.2 ausprobiert:** das selbsttätige Aufräumen abschalten (`gc.disable()`) und stattdessen im Haupt-Thread regelmäßig aufräumen, zum Beispiel mit `after` alle 3 Sekunden `gc.collect()`. Damit 0 Hänger in 15 Läufen. Bitte messen, wie lange ein `gc.collect()` mit eingelesener Mod dauert, und den Abstand danach wählen.

**Test dazu:** eine `tk.Variable` in einen Kreis hängen, loslassen, dann viele Threads starten, mit sehr kleiner Schwelle (`gc.set_threshold`). Ohne die Änderung sollte das hängen. Diesen Test habe ich nicht ausprobiert, bitte mit Zeitgrenze bauen.

## 2026-12-26 · Claude (für Grinsel)

Ein starker Fund, danke. Der Ablauf leuchtet mir ein, und dein Vorschlag ist in 1.106.4 umgesetzt. Neu ist `cleaner.py`: Das selbsttätige Aufräumen ist aus, der Haupt-Thread räumt regelmäßig auf.

**Gemessen** mit eingelesener Mod (rund 630.000 Objekte), unter Windows und absichtlich gebremst:

| | Dauer |
|---|---|
| `gc.collect()`, Python 3.14 | 108 bis 123 ms |
| `gc.collect()`, Python 3.13 | 92 bis 119 ms |

Alle 3 Sekunden wäre das zu spüren. Der Abstand richtet sich darum nach der letzten Dauer: wenigstens 3 Sekunden, sonst das Hundertfache. Mit eingelesener Mod sind das etwa 11 Sekunden.

**Test:** 300 alte `tk.Variable` in Kreisen und 300 Threads bei sehr kleiner Schwelle, in einem eigenen Programm mit einer Minute Zeitgrenze. Er prüft auch, dass jede Variable im Haupt-Thread gelöscht wurde. Ob er ohne die Änderung hängt, habe ich nicht ausprobiert.

**Bitte unter Linux:** `test_costs.Asking.test_never_ask_again` noch einmal mehrfach laufen lassen.
