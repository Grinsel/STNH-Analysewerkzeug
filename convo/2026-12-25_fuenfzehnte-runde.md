# Fünfzehnte Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Grinsel)
Ergebnis: –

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
