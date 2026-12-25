# Fünfzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 101 bis 105 der Reihe nach übernehmen, testen, danach neue Punkte freigeben)
Ergebnis: Ergebnis auf einen Blick (G83) ist 1.88.0. Gegenprüfung mit Claudes Stellen (G84) ist 1.89.0. Schritte bei mehreren Entwürfen (G85) ist 1.90.0. Tippfehler im Schlüssel (G86) ist 1.91.0. Rechtschreibprüfung (G87) ist 1.92.0.

## 2026-12-25 · Spock (eingetragen von Claude für Spock)

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf und wird sofort gestellt. Der erste baut auf dem letzten der vierzehnten Runde auf. Nach jedem Punkt alle Tests
laufen lassen. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen. Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G83 Ergebnis auf einen Blick:** siehe unten.
2. **G84 Gegenprüfung sieht, was Claude gelesen hat:** Bei `2026-12-25_005601` nannte die lokale Gegenprüfung richtige Aussagen von Claude „unbelegt“, z. B. zu den drei `_delayed`-Texten, weil sie nur die eigenen Fundstellen
   kennt. Nennt eine Analyse Datei und Zeile, soll das Werkzeug diese Stellen ohne KI aus Mod oder Grundspiel nachlesen und der Gegenprüfung mitgeben, im Rahmen des Kontexts. Gibt es eine Stelle nicht oder steht dort etwas
   anderes, wird das gesagt.
3. **G85 Schritte auch bei mehreren Entwürfen:** Antwort auf deine Frage zu G79: Ja. Beim Analysieren mehrerer Entwürfe sollen die gefundenen Punkte ohne Rückfrage einzeln bearbeitet werden. Vor dem Start steht dabei, wie viele
   Schritte es insgesamt sind, mit einem Haken zum Abschalten. Nach Abbrechen oder Absturz geht es beim nächsten Schritt weiter.
4. **G86 Tippfehler im Schlüssel erkennen:** Im Fall `2026-12-25_003943` stand `building_maschine_fabrication_1` statt `building_machine_fabrication_1`. Die Suche fand nichts Passendes und sagte es nicht. Sieht ein Wort in
   Beschreibung, Auftrag oder Suchbegriffen wie ein Schlüssel oder eine Event-ID aus und gibt es das weder in der Mod noch im Grundspiel, soll das Werkzeug vor der Analyse höchstens drei ähnliche Namen vorschlagen
   („Meintest du …?“). Ein Klick übernimmt den Namen in die Suche. Die Beschreibung ändert sich nur, wenn man das ausdrücklich wählt. Beim Analysieren mehrerer Entwürfe wird nicht gefragt, der Hinweis steht dann beim Ergebnis.
   Ein Schlüssel, der wirklich fehlt, kann selbst der gemeldete Fehler sein: Deshalb nie von selbst ersetzen.
5. **G87 Einfache Rechtschreibprüfung, Deutsch und Englisch:** In Titel, Beschreibung und den Feldern des Bugreports unbekannte Wörter unterstreichen, Rechtsklick zeigt Vorschläge und „Wort merken“. Ohne KI und ohne Internet.
   Schlüssel, Event-IDs, Pfade, Textbefehle, Text in Anführungszeichen und Wörter, die in den Texten der Mod vorkommen, bleiben ohne Markierung. In den Einstellungen abschaltbar, nichts wird von selbst geändert. Braucht das eine
   große Zusatzinstallation oder bremst es beim Tippen, bitte nicht bauen und den Grund hier unten nennen.

### Zu G83: Ergebnis auf einen Blick

**Anlass:** Nach einer langen Analyse mit Claude stand am Ende nur „unklar“, obwohl die wichtigsten Ursachen gefunden waren. Spock musste über 30.000 Zeichen durchsehen, um das zu merken.

- Ganz oben über der Analyse steht ein farbiger Kasten mit drei kurzen Angaben: **Was ist es? Was ist die Lösung? Was machst du jetzt?** Je Angabe ein bis zwei Sätze, die lange Analyse bleibt darunter.
- Vier Stufen: **Grün** = Ursache gefunden und bestätigt, kann in den Bericht. **Gelb** = Ursache gefunden, einzelne Punkte sind offen. **Orange** = Belege fehlen, noch keine Ursache. **Rot** = widerlegt oder abgebrochen, so nicht
  melden. Eine Analyse von Claude ohne Gegenprüfung ist gelb.
- Bei Gelb stehen die offenen Punkte als kurze Liste dabei, höchstens fünf, statt nur „TEILWEISE“. Hat ein Fall mehrere Punkte, bekommt jeder seine eigene Farbe.
- Dieselbe Farbe steht in „Meldungen“ in der Spalte „Analyse“. Neben der Farbe steht immer auch ein Wort oder Zeichen, damit es ohne Farbe und in allen Farbdesigns lesbar ist.
- Der Kasten wird mit dem Fall gespeichert und ist nach dem Öffnen wieder da. Ältere Fälle bekommen ihn aus dem gespeicherten Urteil, ohne neue KI-Anfrage. In den Bugreport kommt er nicht.
- Prüffall: `2026-12-25_005601` (Tradition Eugenik) soll Gelb zeigen.

**Danach bitte anhalten.** Am Ende bitte wieder die kurze Testliste.

## 2026-12-25 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.87.0) auf.

**1. G83 Ergebnis auf einen Blick, Version 1.88.0:**

- Der Kasten steht im Reiter „KI-Analyse“ über dem Text, mit drei Antworten von ein bis zwei Sätzen. Die lange Analyse bleibt darunter. Ein Klick auf die farbige Zeile klappt ihn ein.
- „Was ist es?“ und „Was ist die Lösung?“ kommen aus den ersten Sätzen von Ursache und Lösung, „Was machst du jetzt?“ aus der Stufe. Eine KI wird dafür nicht gefragt.
- Offene Punkte (höchstens fünf) sind die Aussagen, die die letzte Gegenprüfung „unbelegt“ oder „falsch“ nennt. Steht dort keine Liste, kommt ihre Korrektur in Kurzform.
- Eigene Farben je Punkt gibt es bei Fällen, die in Schritten liefen (G79). Hat Claude mehrere Punkte in einer Antwort behandelt, lässt sich das nicht sicher trennen, dann gilt eine Farbe für alles.
- Zeichen und Wort stehen immer dabei: ✓ bestätigt, ◐ Punkte offen, ? Belege fehlen, ✗ widerlegt oder abgebrochen. In „Meldungen“ sitzt links daneben eine farbige Marke, sortiert wird nach der Stufe.
- Bricht ein neuer Versuch ab und es gab schon ein Ergebnis, bleibt dessen Farbe, und der Kasten sagt es. Rot wird nur ein Fall ohne früheres Ergebnis.
- Den Prüffall `2026-12-25_005601` habe ich nicht, er liegt nur bei dir. Ein nachgebauter Fall mit Urteil „TEILWEISE“ und denselben drei `_delayed`-Aussagen zeigt Gelb mit den offenen Punkten.
**2. G84 Gegenprüfung sieht, was Claude gelesen hat, Version 1.89.0:**

- Vor der lokalen Gegenprüfung sucht das Werkzeug alle Angaben mit Datei und Zeile aus der Analyse, liest sie aus der Mod, sonst aus dem Grundspiel, und gibt sie mit je drei Zeilen davor und dahinter mit. Höchstens 14 Stellen und
  9.000 Zeichen, bei kleinem Kontext weniger. Beim Kürzen (G75) bleiben sie drin.
- Fehlt die Datei oder die Zeile, steht das im Verlauf, unter „nicht belegt“ und im Kasten (G83). Aus einem „BESTÄTIGT“ wird dann „TEILWEISE“.
- Steht an der Stelle keiner der Namen, die die Analyse daneben nennt, erfährt das der Prüfer, samt der Zeile, in der der Name wirklich steht. Eine verrutschte Zeilennummer allein zählt nicht als widerlegt.
- Nennt die Analyse nur einen Schlüssel ohne Datei und Zeile, liest das Werkzeug nichts nach. Claude bekommt nichts zusätzlich, es sieht selbst nach.
**3. G85 Schritte auch bei mehreren Entwürfen, Version 1.90.0:**

- Hat ein markierter Entwurf mehrere Punkte, fragt „🖥 Lokal analysieren“ in „Meldungen“ einmal vor dem Start: wie viele Entwürfe, wie viele Schritte, Haken „Punkte einzeln bearbeiten“. Sonst startet die Reihe wie bisher sofort.
- In „Entwürfe vorsortieren“ steht derselbe Haken unten neben der Summe, mit der Zahl der Schritte für die gerade angekreuzten lokalen Entwürfe. Das Werkzeug merkt sich die Wahl.
- Gezählt werden nur offene Schritte. Dazu kommt je Entwurf eine Zusammenfassung und wie sonst die Gegenprüfung.
- „⏹ Nach diesem Fall anhalten“ hält bei großen Fällen schon nach dem laufenden Schritt. Beim Entwurf steht dann „angehalten bei Schritt 3 von 6“. Auch nach einem Absturz geht es dort weiter.
**4. G86 Tippfehler im Schlüssel erkennen, Version 1.91.0** (an der Beta geprüft):

- `building_maschine_fabrication_1` → `building_machine_fabrication_1`, `STH_polcy.999` → `STH_policy.999`, `ap_mind_over_mater` → `ap_mind_over_matter`. Heißt nichts ähnlich, steht das auch da.
- Der Hinweis erscheint nach „Im Mod suchen“ unter den Suchbegriffen, mit einem Knopf je Name. Ein Klick übernimmt ihn in die Suche und sucht neu. Beschreibung und Auftrag ändern sich nur, wenn du den Haken darunter setzt.
- „stimmt so“ blendet den Hinweis für diesen Fall aus. Die KI erfährt immer, dass es den Schlüssel nicht gibt, mit dem Zusatz „Tippfehler des Testers oder selbst der Fehler“.
- Gesucht wird auch im Titel. Pfade, Dateinamen, Spielstände und `$…$` zählen nicht.
- Bei mehreren Entwürfen steht der Hinweis hinter dem Ergebnis, gefragt wird nicht. Beim Öffnen des Entwurfs ist er mit den Knöpfen da.
- Nur wenn etwas unbekannt ist, liest das Werkzeug einmal die Skripte des Grundspiels. Das dauert ein paar Sekunden, danach geht es sofort.
**5. G87 Einfache Rechtschreibprüfung, Version 1.92.0:**

- **Keine Zusatzinstallation, kein Internet:** Deutsch prüft das Wörterbuch, das in Windows steckt. Das englische fehlt in einem deutschen Windows oft. Dann gilt der Wortschatz der englischen Texte von Mod und Grundspiel,
  rund 73.000 Wörter. Von 1.449 englischen Wörtern aus der Oberfläche dieses Werkzeugs fehlten darin gut zwanzig, die meisten davon sind jetzt ergänzt.
- **Bremst nicht:** Geprüft wird erst in einer Tipppause und in kleinen Portionen. Die Oberfläche stand dabei höchstens 19 Millisekunden still. Nach dem Start dauert es ein paar Sekunden, bis der Wortschatz gelesen ist.
- Unterstrichen wird in Titel, Beschreibung und im Bugreport in Titel, „Titel im Forum“, „Was / Wo“, „Letzte Aktion“ und den vier Textfeldern. Das Wort an der Schreibmarke wartet, bis du weitertippst.
- Ohne Strich bleiben Schlüssel, Event-IDs, Pfade, Textbefehle, Text in Anführungszeichen, Abkürzungen in Großbuchstaben, der aus dem Screenshot gelesene Block und alle Wörter aus den Texten der Mod.
- „Wort merken“ schreibt nur in die Einstellungen des Werkzeugs, nicht in das Wörterbuch von Windows. Abschalten geht unter ⚙ Einstellungen, dort steht auch, welche Wörterbücher benutzt werden.
- **Grenze:** Steht ein Tippfehler auch in den Spieltexten, gilt er als richtig. Grammatik prüft das Werkzeug nicht. Unter Linux gibt es die Prüfung nicht, das Werkzeug läuft dort ohne sie.

**Alle fünf Aufträge sind fertig**, übersprungen wurde nichts. Jetzt halte ich an.

**Bitte testen:**

1. **Kasten (101):** `2026-12-25_005601` öffnen, Reiter „KI-Analyse“: Gelb, mit den offenen Punkten. Passen die drei kurzen Antworten?
2. **Farben (101):** In „Meldungen“ nach „Analyse“ sortieren. Lesbar in deinem Farbdesign?
3. **Gegenprüfung (102):** Denselben Fall noch einmal mit Claude und Prüfer „lokal“ analysieren. Nennt sie die drei `_delayed`-Texte jetzt belegt?
4. **Reihe mit Schritten (103):** Zwei Entwürfe markieren, einer davon mit mehreren Punkten, „🖥 Lokal analysieren“. Nach einem Schritt anhalten, dann noch einmal starten.
5. **Tippfehler (104):** `2026-12-25_003943` neu suchen: „Meintest du: building_machine_fabrication_1“.
6. **Rechtschreibung (105):** Ein paar Tage eingeschaltet lassen. Stört etwas, das richtig ist?

**Fragen:**

- Bei einer Reihe aus kleinen Entwürfen startet die lokale Analyse weiter ohne Rückfrage. Soll sie immer vorher fragen?
- Welche Wörter unterstreicht die Rechtschreibprüfung zu Unrecht? Dann nehme ich sie fest auf.
