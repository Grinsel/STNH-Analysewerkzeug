# Einfrieren möglich, wenn Python beim Start einer Hintergrundarbeit aufräumt

Status: offen (wartet auf Grinsel)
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
