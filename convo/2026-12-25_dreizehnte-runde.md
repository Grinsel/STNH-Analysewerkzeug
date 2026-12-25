# Dreizehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 86 bis 92 der Reihe nach übernehmen, testen, danach neue Punkte freigeben)
Ergebnis: Bilder im Bugreport (G74) sind 1.76.1. Alte Fälle neu suchen (G70) ist 1.77.0. Strg + A (G69) ist 1.78.0. Rollbalken (G68) ist 1.79.0. Vorprüfung, Teil 3 (G71) ist 1.80.0. Zusammenlegen (G72) ist 1.81.0. „Vermutlich dasselbe“ (G73) ist 1.81.1.

## 2026-12-25 · Spock (eingetragen von Claude für Spock)

**Stand:** 79 bis 85 sind übernommen. Claude (für Spock) hat sie geprüft: Alle Tests bestehen in jedem Stand unter Linux, zuletzt 461. Spocks 36 Fälle, 2 Vorschläge und der Testplan bleiben heil. Deine
Prüffälle zu 80 bis 82 stimmen an der Beta 7e555e79.

**Erster Lauf mit der Vorprüfung** (`qwen3.8:27b`, nur lokal, drei Entwürfe): Einer war „belegt“ und ganz richtig, die Vorprüfung hatte dort schon die Muster für alle Sprachen geliefert. Bei den beiden anderen
stand „unklar“, die Stelle war richtig, die Lösung nicht. Die sechs Entwürfe vom 25.12. sind noch nicht alle wiederholt.

**Antwort auf deine Frage:** Ja, „Lokal analysieren“ soll auch einen einzelnen alten Fall von selbst neu suchen, siehe Punkt 2.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf `master` auf. Nach jedem Punkt alle Tests laufen lassen.
Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G74 Bilder fehlen im Bugreport:** Spock hatte in der Fehlersuche drei Bilder am Fall, im Reiter „Bugreport“ war die Liste „Screenshots“ leer. Er dachte, sie seien verloren, und hat sie neu herausgesucht.
   Gelöscht war nichts: Die Fehlersuche (`images`) und der Bugreport (`shots`) haben getrennte Listen, übernommen wird nur über „Aus Fehlersuche“ oder „⇦ Aus Fehlersuche übernehmen“. Wunsch: Ist die Liste im
   Bugreport noch nie gefüllt worden, kommen die Bilder der Fehlersuche von selbst hinein. Wer eines entfernt, bekommt es nicht wieder. Bei gemeldeten Fällen ändert sich nichts.
2. **G70 Alten Fall von selbst neu suchen:** Fehlt in den Fundstellen die Vorprüfung, sucht „Lokal analysieren“ zuerst neu und analysiert dann, ohne zweiten Klick. Bei mehreren Entwürfen geht das schon
   (`_search` in `batch.py`). Von Hand geänderte Suchbegriffe bleiben erhalten.
3. **G69 Strg + A in Tabellen:** Markiert alle sichtbaren Zeilen, in jeder Tabelle, in der man mehrere Zeilen markieren kann. Aufgefallen ist es in „Entwürfe vorsortieren“. Dort soll es gleich nach dem Öffnen gehen,
   ohne vorher in die Tabelle zu klicken. In Textfeldern markiert Strg + A weiter den Text. Bitte auch in die Anleitung und in den Hinweis bei Schritt 2 („Zeilen markieren …“).
4. **G68 Waagerechter Rollbalken:** In „Entwürfe vorsortieren“ ist die Spalte „Grund“ rechts abgeschnitten. `_tree` in `gui.py` hat nur einen senkrechten Balken, andere Tabellen haben also dasselbe Problem. Der Balken
   soll nur erscheinen, wenn etwas nicht hineinpasst. Achtung: Spalten mit `stretch` schrumpfen auf die Fensterbreite, allein mit dem Balken gibt es dann nichts zu rollen. Dass der ganze Grund nach einem Klick
   unter der Tabelle steht, hat Spock übersehen, das bitte trotzdem so lassen.
5. **G71 Vorprüfung, Teil 3:** siehe unten. Das ist der wichtigste Punkt.
6. **G72 Fälle zusammenlegen:** siehe unten.
7. **G73 „Vermutlich dasselbe“ genauer:** Im Vorsortieren hielt die lokale KI drei Entwürfe für dasselbe, es sind aber drei verschiedene Fenster (`STH_policy.999`, `sth_start.1001`, `sth_start.1006`). Zwei hießen
   beide „Eingehende Übertragung“. Den Hinweis bitte nur zeigen, wenn beide Fälle dieselbe Event-ID oder denselben Schlüssel nennen. Haben zwei Fälle denselben Titel, steht in den Listen die Event-ID oder der
   Schlüssel dahinter. Den gespeicherten Titel dabei nicht ändern.

### Zu G71: Vorprüfung, Teil 3

Anlass sind die beiden Entwürfe, die mit 1.76.0 „unklar“ blieben.

- **a) Name im Spiel statt Schlüssel:** Der Fall „Aufstiegsvorteile - Verstand über Materie, Text fehlt“ nennt keinen Schlüssel. Die Vorprüfung zeigte deshalb unpassende Texte wie „Understood.“, und der leere Befehl fiel
  nicht auf. Bitte in Titel, `TITEL:` und Text in Anführungszeichen nach Namen suchen, die wortgleich in der Lokalisierung stehen, und deren Schlüssel nehmen, wenn es ein Objekt dazu gibt. Prüffälle:
  „Verstand über Materie“ → `ap_mind_over_matter`, „Bio-Verarbeitung“ → `tr_harmony_undine_4`, „Kemocit-Veredelung“ → `tech_engineering_mineral_588`. Passt ein Name zu mehreren Objekten, alle kurz nennen. Findet
  sich gar kein Schlüssel, lieber keine Texte zeigen als unpassende.
- **b) Verlorene Definition mitliefern:** Fehlt ein Befehl, weil die Mod die Datei ersetzt, bitte den ganzen Block `defined_text` aus dem Grundspiel dazuschreiben und ob die Texte, auf die er verweist, in der Mod noch
  da sind. Die KI hatte die Ursache richtig, die Definition aber erfunden. Prüffall: `GetMindOverMatterDesc`.
- **c) Verdeckte Effekte:** Laut `common/traditions/99_README_TRADITIONS.txt` im Grundspiel ersetzt `custom_tooltip` die automatische Liste der Effekte, `custom_tooltip_with_modifiers` ergänzt sie. Hat ein Objekt oder ein
  `tradition_swap` Modifikatoren und dazu ein `custom_tooltip`, dessen Text leer ist, bitte als Befund melden. `BLANK_STRING` ist im Grundspiel `""`, in der Mod `"\n"`, beides gilt als leer. Prüffall:
  `tr_harmony_undine_4` in `STH_traditions.txt`, Zeile 1660. Gleiches Muster, im Spiel nicht geprüft: `tr_supremacy_great_game` und `tr_futility_borg_5`.
- **d) Swaps:** Wird ein `tradition_swap` genannt, gehört das Objekt darüber dazu (`tr_harmony_undine_4` → `tr_harmony_utopian_dream`) und umgekehrt. Die Beschreibung einer Tradition heißt `…_delayed`, die eines
  Aufstiegsvorteils `…_desc`. Die KI schlug für die Tradition ein `_desc` vor, das niemand braucht.

### Zu G72: Fälle zusammenlegen

**Wunsch von Spock:** Haben mehrere Entwürfe dieselbe Ursache, soll daraus einer werden.

- In „Meldungen“ mehrere Entwürfe markieren, dann „Zusammenlegen …“. Nur für Entwürfe, nicht für gemeldete Fälle und nicht, solange die KI arbeitet.
- Eine Vorschau zeigt, was herauskommt. Dort wählt man den Hauptfall, er behält Titel und Bericht.
- Beschreibungen, Aufträge, Bilder, Spielstände und Dateien der anderen kommen dazu, Gleiches nur einmal. Steht im Bericht eines anderen Falls schon Text, wird er angehängt und nicht verworfen.
- Die alte Analyse des Hauptfalls bleibt lesbar, mit dem Hinweis, dass neu gesucht und analysiert werden sollte.
- Die anderen Fälle kommen unverändert ins Archiv, mit einem Verweis auf den Hauptfall. So lässt sich alles zurückholen.

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste.

## 2026-12-25 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.76.0) auf.

**1. G74 Bilder im Bugreport, Version 1.76.1:**

- Beim Öffnen des Reiters „Bugreport“ kommen die Bilder der Fehlersuche von selbst unter „Screenshots“, wenn dort noch nie eines war. Unten links steht, wie viele es sind.
- Der Fall merkt sich, dass die Liste schon einmal gefüllt war. Entferntes kommt deshalb nicht wieder, auch nicht nach dem Neustart oder nach „Leeren“.
- Gemeldete Fälle bleiben, wie sie sind. Bei älteren Entwürfen mit leerer Liste weiß das Werkzeug nicht, ob jemand sie geleert hat. Dort kommen die Bilder einmal hinein.
- Bilder, die du danach in der Fehlersuche anhängst, holst du wie bisher mit „Aus Fehlersuche“.
**2. G70 Alten Fall von selbst neu suchen, Version 1.77.0:**

- Fehlt in den Fundstellen die Vorprüfung, sucht „Lokal analysieren“ zuerst neu und analysiert danach, ohne zweiten Klick. Von Hand geänderte Suchbegriffe bleiben.
- Öffnest du währenddessen einen anderen Fall, kommen die neuen Fundstellen in den richtigen, die Analyse startet dann aber nicht. Auch „Abbrechen“ hält beides an.
- Gehört der Fall zur anderen Fassung der Mod, wird nicht von selbst neu gesucht, sonst kämen Fundstellen aus der falschen Fassung hinein.
- „Mit Claude analysieren“ und „Prompt kopieren“ sind wie bisher.
**3. G69 Strg + A in Tabellen, Version 1.78.0:**

- Gilt in jeder Tabelle, in der man mehrere Zeilen markieren kann. Was in einer zugeklappten Gruppe steckt oder ausgefiltert ist, bleibt unmarkiert.
- In „Entwürfe vorsortieren“ geht es gleich nach dem Öffnen und auch, wenn zuletzt ein Knopf dran war. In Textfeldern markiert Strg + A weiter den Text.
- Steht in der Anleitung und im Hinweis bei Schritt 2.
**4. G68 Waagerechter Rollbalken, Version 1.79.0:**

- Die letzte Spalte wird jetzt so breit wie ihr längster Text. Passt das nicht ins Fenster, erscheint unten der Balken, sonst nicht. Es geht auch mit Umschalt + Mausrad.
- Die Spalten davor behalten höchstens ihre vorgesehene Breite, sonst schöbe ein langer Titel alles andere aus dem Bild. Freier Platz geht zuerst an Spalten, deren Text noch abgeschnitten ist. Ziehst du eine Spalte
  von Hand, bleibt sie so.
- Gilt für alle Tabellen, auch „Log-Fehler“, „Events & Flags“ und „Abhängigkeiten“. Ausnahme ist der Testplan: Liegt er schmal am Bildschirmrand, soll „Stand“ zu sehen bleiben.
- Der ganze Grund steht nach einem Klick weiter unter der Tabelle.
**5. G71 Vorprüfung, Teil 3, Version 1.80.0** (geprüft an der Beta 7e555e79):

- **a) Name statt Schlüssel:** Gesucht wird im Feld „Titel“, in der ersten Zeile der Beschreibung, in `TITEL:` und in Anführungszeichen. „Verstand über Materie“ → `ap_mind_over_matter`, „Kemocit-Veredelung“ →
  `tech_engineering_mineral_588`. „Bio-Verarbeitung“ heißen zwei Objekte: `tr_harmony_undine_4` und `tr_supremacy_undine_4`. Bis drei werden alle untersucht, bei mehr werden sie nur genannt. Deutsch und Englisch gehen.
  Ein einzelnes Wort zählt nur, wenn es für sich steht oder einen Bindestrich hat. Findet sich nichts, zeigt die Vorprüfung keine Texte mehr. Neu dabei: Ein zitierter Satz ab vier Wörtern findet seinen Text, wenn
  er wörtlich vorkommt.
- **b) Verlorene Definition:** Der ganze Block steht mit Zeilennummern da. Bei `GetMindOverMatterDesc` sind beide Texte (`…_organic`, `…_machine`) in der Mod noch vorhanden, auf Deutsch und Englisch.
- **c) Verdeckte Effekte:** `tr_harmony_undine_4` wird gemeldet (Zeile 1660), ebenso `tr_supremacy_great_game` und `tr_futility_borg_5`. In der ganzen Mod sind es sechs, die anderen drei: `tr_dominance_1`,
  `tr_dominance_2` und `ap_galactic_contender`. Ob es Absicht ist, weiß das Werkzeug nicht, das steht auch dabei. Bei `tr_supremacy_great_game` deutet ein Kommentar im Skript auf eine besondere Umsetzung hin.
- **d) Varianten:** Variante und Objekt darüber stehen zusammen da, mit der Bedingung. Dazu der richtige Name der Beschreibung: `…_delayed` bei Traditionen, `…_desc` bei Aufstiegsvorteilen.
- **Nicht geprüft:** ob `qwen3.8:27b` damit die richtige Lösung nennt. Das Modell gibt es hier nicht.
**6. G72 Fälle zusammenlegen, Version 1.81.0:**

- In „Meldungen“ Entwürfe markieren, dann „⧉ Zusammenlegen …“ oder Rechtsklick. Vorgewählt ist der Hauptfall mit dem meisten Text im Bericht. Vor neuen Anhängen steht in der Vorschau ein +.
- Verglichen wird absatzweise, bei Anhängen nach dem Inhalt der Datei. Hat das Spiel einen Autosave inzwischen überschrieben, kommt die Kopie von damals mit.
- Leere Felder im Bericht des Hauptfalls füllen die anderen, zum Beispiel „Reich“. Steht dort etwas anderes, kommt die Angabe in die Beschreibung, nichts wird verworfen.
- Über der alten Analyse und den alten Fundstellen steht der Hinweis. „Lokal analysieren“ sucht danach von selbst neu. Eigene Suchbegriffe bleiben, selbst gebildete entstehen neu aus der längeren Beschreibung.
- Die anderen liegen unverändert im Archiv, unter „Ablage“ steht „→ Hauptfall“. Der Stand des Hauptfalls von vorher liegt im Debug-Ordner (`vor_dem_zusammenlegen.json`).
- Nicht möglich bei Entwürfen aus verschiedenen Fassungen der Mod. Geht beim Kopieren oder Speichern etwas schief, bleibt alles, wie es war.
**7. G73 „Vermutlich dasselbe“ genauer, Version 1.81.1:**

- Der Hinweis steht nur noch da, wenn beide Entwürfe dieselbe Event-ID oder denselben Schlüssel nennen. Die KI wird danach nicht mehr gefragt, ihre alten Angaben zählen nicht mehr.
- Haben zwei Fälle denselben Titel, steht dahinter, was sie unterscheidet, zum Beispiel „Eingehende Übertragung · sth_start.1001“. Das gilt in „Meldungen“, in der Fallauswahl, beim Vorsortieren, beim Analysieren mehrerer,
  beim Zusammenlegen und in der Rückfrage vor dem Löschen. Der gespeicherte Titel bleibt.

**Alle sieben Aufträge sind fertig**, übersprungen wurde nichts. Jetzt halte ich an.

**Bitte testen:**

1. **Bilder (86):** Einen Entwurf mit Bildern in der Fehlersuche öffnen, dann „Bugreport“: Sie stehen unter „Screenshots“. Eines entfernen, den Reiter wechseln: Es bleibt weg.
2. **Alter Fall (87):** Einen Fall von vor 1.71.0 öffnen und einmal auf „Lokal analysieren“ klicken: Es sucht erst und analysiert dann.
3. **Strg + A (88):** „Entwürfe vorsortieren“ öffnen, gleich Strg + A drücken, dann rechts einen Weg wählen.
4. **Rollbalken (89):** Dasselbe Fenster schmal ziehen und nach rechts rollen, bis „Grund“ ganz zu lesen ist.
5. **Name statt Schlüssel (90):** Den Fall „Aufstiegsvorteile - Verstand über Materie, Text fehlt“ neu suchen: Oben steht `[GetMindOverMatterDesc]` als Befund, darunter die Definition aus dem Grundspiel.
6. **Verdeckter Effekt (90):** Den Fall „Bio-Verarbeitung“ neu suchen: `tr_harmony_undine_4` steht als Befund da, mit Zeile 1660.
7. **Der eigentliche Test (90):** Beide Fälle mit `qwen3.8:27b` analysieren. Stimmt jetzt auch die Lösung?
8. **Im Spiel (90):** Zeigen `tr_supremacy_great_game` und `tr_futility_borg_5` ihre Effekte wirklich nicht an?
9. **Zusammenlegen (91):** Zwei Entwürfe mit derselben Ursache zusammenlegen und danach den anderen aus dem Archiv zurückholen.
10. **Dasselbe (92):** Die drei Entwürfe zu `STH_policy.999`, `sth_start.1001` und `sth_start.1006` vorsortieren: kein Hinweis mehr, und die gleichen Titel sind unterscheidbar.

**Fragen:**

- Bilder, die du nach dem ersten Öffnen von „Bugreport“ in der Fehlersuche anhängst, kommen nicht von selbst dazu. Sollen sie das, solange du die Liste nicht selbst geändert hast?
- Beim Zusammenlegen bleiben Verweise im Testplan auf den alten Fall stehen, er wird im Archiv gefunden. Sollen sie auf den Hauptfall zeigen?
