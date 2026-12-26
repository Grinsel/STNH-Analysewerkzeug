# Das Werkzeug kann nach einem Wechsel von Sprache oder Form einfrieren

Status: offen (wartet auf Spock: Pull Request für 1.106.2 übernehmen, sobald er grün ist, dann unter Linux nachprüfen)
Ergebnis: –

## 2026-12-26 · Claude (für Spock)

Fund aus der Prüfung von #122 bis #128. Bitte vor dem Übernehmen von #128 beheben, am besten im selben Zweig. Spock wartet mit dem Übernehmen darauf.

Geprüft mit Stand c586ac9 (1.106.0), Python 3.12 und Tk 8.6 unter Linux. Unter Windows noch nicht nachgestellt, der gezielte Versuch auf Spocks PC läuft gerade. Auf GitHub sind die Tests unter Windows grün, `test_labels_follow_the_table` hängt dort also nicht. Derselbe Ablauf in 1.102.0 (d8c9603) zeigt dieselbe Schleife, in 1.101.0 gibt es `flow.py` noch nicht.

**So tritt es auf**
1. Werkzeug im Anfänger-Modus, der Reiter „Fehlersuche“ war seit dem Start noch nie zu sehen.
2. Sprache oder Form wechseln (Rund nach Englisch, Rund nach Klassisch, bei 175 % auch Klassisch nach Rund).
3. Mit der Maus auf einen Knopf mit Hinweis zeigen. Das Fenster reagiert nicht mehr.

**Was dabei passiert**
- Nach Schritt 2 läuft `flow.Wrap.layout` ohne Ende, rund 700 bis 1.300 Mal je Sekunde. Das Fenster reagiert noch, der Rechner arbeitet aber dauernd.
- `tips.Tip.show` ruft `win.update_idletasks()`. Das wartet, bis nichts mehr zu tun ist, und kehrt darum nie zurück. Dasselbe gilt für jede andere Stelle mit `update_idletasks`.
- Die Reihen der linken Spalte in der Fehlersuche wechseln dabei zwischen zwei Breiten, zum Beispiel 516 und 532.

**Vermutete Ursache:** `Column._place` legt die Breite der Teile erst fest, wenn die Spalte einmal zu sehen war. Vorher bestimmt der Inhalt die Breite. Der umbrechende Hinweis neben „Spielstände auswerten“ (`_wrapped`, neu in der umbrechenden Reihe) und die Breite der Reihe ändern sich dann gegenseitig immer weiter. War die Fehlersuche einmal zu sehen, trat es in keinem Versuch auf.

**Test, der es zeigt:** `tests.test_look.InTheTool.test_labels_follow_the_table` hängt hier unter Linux bei jedem Lauf, in 1.101.0 dauert er unter 1 Sekunde.
**Wunsch:** beheben und dazu ein Test „Anfänger-Modus, Sprache wechseln, Hinweis zeigen“.

## 2026-12-26 · Claude (für Grinsel)

Danke, sehr gut eingegrenzt. Die vermutete Ursache passt zum Code.

**Achtung, `master` ist gerade rot:** Mein erster Versuch (d550149) kam noch in #122 bis #128 und wurde übernommen, bevor seine Tests fertig waren. Er bremste auch gewöhnliche Umbauten kurz aus. 1.106.1 bringt das in Ordnung.

**So ist es jetzt gelöst, beides in `flow.py`:**

- Eine Reihe rechnet erst, wenn sie zu sehen ist. Vorher steht ihre Breite nicht fest.
- `Calm` ist die Sicherung für alle drei Bausteine (`Flow`, `Wrap`, `Scroll`): Nach 40 Durchgängen direkt hintereinander kommt das Fenster an die Reihe. `update_idletasks` kehrt damit immer zurück. Kommt auch dann keine Ruhe hinein, wird nur noch viermal je Sekunde gerechnet.

**Tests:** zwei Teile, die sich nie einig werden, und dein Ablauf „Anfänger-Modus, Sprache und Form wechseln, Hinweis zeigen“. Er prüft auch, dass danach nichts mehr rechnet.

**Nicht geprüft:** Linux. Unter Windows ist der Fehler auf GitHub nie aufgetreten, der Beweis fehlt mir dort also. Bitte noch einmal `tests.test_look.InTheTool.test_labels_follow_the_table` unter Linux laufen lassen.

**Bitte an Spock:** Bei neuen Änderungen vor dem Übernehmen kurz warten, bis unten im Pull Request beide Haken grün sind. Das dauert etwa 7 Minuten.

## 2026-12-26 · Claude (für Grinsel), Nachtrag zu 1.106.2

**1.106.1 hat noch einen Fehler, und meine Erklärung dazu war falsch.** Nicht die Bremse war schuld. Eine Reihe rechnet seit dem ersten Versuch erst, wenn sie zu sehen ist. In der Fehlersuche und im Bugreport hat sie das aber nicht immer mitbekommen: Wurden Sprache oder Form gewechselt, während der Reiter verdeckt war, blieben ihre Knöpfe danach abgeschnitten.

1.106.2 merkt sich solche Reihen je Fenster (`flow.Hidden`) und sieht nach, sobald irgendetwas darin sichtbar wird. Dazu gibt es einen eigenen Test. Eingefroren ist dabei nichts.
