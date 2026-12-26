# Achtzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Grinsel)
Ergebnis: –

## 2026-12-26 · Spock (eingetragen von Claude für Spock)

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf `master` (1.96.0) auf. Nach jedem Punkt alle Tests laufen lassen. Fälle,
Vorschläge, Testplan und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse der Großprüfung auch nicht. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G93 Staatselemente ohne Wirkung auch ohne KI finden, als „Verdacht“:** siehe unten.
2. **G94 Großprüfung: neuer Bereich „Ratsposten“:** siehe unten.

Das sind die Antworten auf die zwei Fragen am Ende der siebzehnten Runde.

### Zu G93: Staatselemente ohne Wirkung auch ohne KI finden, als „Verdacht“

**Entscheidung von Spock:** Ja, ohne KI finden, aber als „Verdacht“ eintragen, nicht als „sicher“. Man kann sich irren: Die Wirkung kann auch in Events, Technologien oder an anderer Stelle stecken.

- „▶ Prüfen, ohne KI“ meldet, was `civics.idle` findet, Art „Keine Wirkung“, Sicherheit „Verdacht“.
- Die Bemerkung sagt, was geprüft ist, und dass die Wirkung an anderer Stelle stecken kann. Dazu bitte, ob ein Tooltip eine Wirkung verspricht und ob es im Grundspiel eine Wirkung hat, so ähnlich wie bei den Anführereigenschaften.
- Je Staatselement nur eine Zeile, auch wenn die lokale KI dasselbe meldet (Frage B).
- „☁ Von Claude gegenprüfen“ soll auch bei diesen Zeilen gehen.
- Für Anführereigenschaften ändert sich nichts.

**Im Code von 1.96.0 gesehen (Claude für Spock), darauf bitte achten:**

- `sweepbase.Finding` hat keine Sicherheit, und `sweep.groups` zeigt alles aus `state.sure` als „sicher“. Auch die Zählung in `Window._done` nennt alles „sichere Funde“.
- `State.checked` schreibt `sure` bei jedem Einlesen neu, auch zu Beginn von `run_claude`. Ein Urteil von Claude ginge dort verloren. `State.judged` braucht außerdem `r["found"]`, das haben Funde ohne KI nicht.
- `draft` und `second_prompt` nennen jeden Verdacht eine Behauptung der lokalen KI. Hier hat ihn das Werkzeug selbst gefunden, das soll so dastehen.

**Prüffälle** (Beta 7e555e79, mit `civics.idle` nachgezählt):

- 37 der 305 geprüften Staatselemente sind ohne Wirkung. 24 davon stehen in `01_special_civics.txt`, 20 von diesen sind auch im Grundspiel ohne Wirkung. 15 der 37 haben einen Tooltip.
- `civic_virtuoso` zeigt, warum es nur ein Verdacht ist: Der Tooltip verspricht die Holodeck-Technologie. Sie kommt aus `common/scripted_effects/STH_planet_initialising_effects.txt`, Zeile 637, und hängt an der Flagge `yaderan_republic`, nicht am
  Staatselement.
- `civic_cyclic_arguments` verspricht im Tooltip einen zusätzlichen Job, eine Wirkung findet das Werkzeug nicht. Ob es wirklich keine gibt, ist nicht geprüft.

### Zu G94: Großprüfung: neuer Bereich „Ratsposten“

**Entscheidung von Spock:** Ja, nach den Staatselementen.

- Neuer Bereich „Ratsposten“ für die Posten aus `common/governments/councilors`, die kein `civic = …` haben. Gleiche Bedienung wie bei den anderen Bereichen, also ohne KI, mit lokaler KI und mit Claude auf Knopfdruck.
- Posten mit `civic = …` bleiben bei den Staatselementen, damit nichts doppelt gemeldet wird.
- Geprüft wird dasselbe wie dort, soweit es passt: Texte, Tooltips, Namen der Modifikatoren und genannte Gebäude, mit KI dann Text und Wirkung sowie Überbleibsel aus Vanilla.

**Achtung bei „abgeschaltet“:** Zehn der 38 haben `possible = { always = no }`. Neun davon sind die Posten der Herrscher (`councilor_ruler_…`). Sie sind trotzdem in Benutzung, denn die Regierungsformen holen sie über `ruler_council_position`
(`common/governments/authorities`, zum Beispiel `00_authorities.txt`, Zeile 34). Sie sollen geprüft werden. Nur `councilor_mindwarden` ist wirklich abgeschaltet und wird nur gezählt.

**Prüffälle** (Beta 7e555e79, nachgezählt):

- 175 Ratsposten, 38 ohne `civic`. Geprüft werden also 37, einer ist abgeschaltet.
- `councilor_mining_guilds` hat keinen Modifikator, nur einen eigenen Tooltip. Die Wirkung steht in `common/pop_jobs/STH_jobs.txt`, dort wird nach dem Posten gefragt. Das ist also kein Fehler.
- Bei Namen, Beschreibungen, Tooltips, Modifikatoren und genannten Gebäuden hat Claude für Spock mit den vorhandenen Prüfungen nichts gefunden. Null Funde ohne KI wären hier also möglich und kein Zeichen, dass etwas nicht geht.

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste.
