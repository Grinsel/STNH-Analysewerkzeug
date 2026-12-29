# Zweiunddreißigste Runde: Aufträge an den Claude von Grinsel

Status: in Arbeit (Grinsels Claude)

## 2026-12-29 · Spock (eingetragen von Claude für Spock)

Danke für Runde 31, sie ist übernommen (1.226.0). `paket.yml` und `anleitung.yml` sind eingespielt, die Webseite ist online und gefällt Spock. Die Testliste geht er noch durch.

**Antworten auf deine Fragen aus Runde 31**
1. **Stummer Klick:** „Komplexes Thema“ war laut Spock nicht die Ursache. Er hatte auf dem PC ohne lokale KI auf „Lokal analysieren“ geklickt. Er prüft es dort mit der neuen Fassung noch einmal. Bleibt etwas stumm, bekommst du die neueste Datei aus `debug\_laeufe`.
2. **Ampel in anderen Sprachen:** bleibt, wie sie ist. Nur Deutsch wird erkannt.

Je Punkt ein eigener Pull Request. **Reihenfolge:** G232, G234, G233, G231. G231 zuletzt, weil dafür Spock am selben Tag umbenennen muss. Die übrigen Punkte müssen auch ohne ihn übernommen werden können.

Der Code ist an 1.226.0 gelesen.

## G232: Webseite, der angeklickte Abschnitt ist hervorgehoben

Klein.

**Beobachtet:** In „Fortgeschritten“ klickt Spock auf Kapitel 17, hervorgehoben bleibt Kapitel 16. Dasselbe passiert bei Unterkapiteln.

**Am Code:** `here()` in `anleitung/seite/seite.js` nimmt die letzte Überschrift, die höher als 120 Punkte steht. Am Ende der Seite kommt eine Überschrift nie so weit nach oben. Ob das bei allen Unterkapiteln die Ursache ist, ist nicht geprüft.
- Nach einem Klick im Inhaltsverzeichnis, auf einen Treffer der Suche oder einen Verweis mit Sprungmarke gilt genau dieser Abschnitt, bis man selbst weiterscrollt.
- Ganz unten auf der Seite gilt der letzte Abschnitt.
- `here()` bestimmt auch, wo man nach dem Wechsel der Sprache landet. Das muss dann ebenso stimmen.

**Fertig, wenn** ein Test jeden Eintrag des Inhaltsverzeichnisses anklickt, in allen drei Stufen, breit und schmal, und immer der angeklickte hervorgehoben ist.

## G234: Sichtbar machen, dass „Experte“ auf „Fortgeschritten“ aufbaut

Klein bis mittel.

**Beobachtet:** Anfänger hat 4 Kapitel, Fortgeschritten 17, Experte nur 14. Spock dachte, bei „Experte“ fehle etwas. Es fehlt nichts: Die Anleitung ergänzt nur, was dort dazukommt, und sagt das im ersten Absatz. Das übersieht man.
- Im Inhaltsverzeichnis von „Experte“ stehen zuerst, abgesetzt und zuklappbar, die Kapitel aus „Fortgeschritten“ als Verweise, etwa unter „Gilt auch hier“. Darunter die eigenen Kapitel unter „Nur in Experte“.
- Oben auf der Seite steht ein deutlicher Kasten mit demselben Hinweis.
- **Kein Text doppelt.** Die `.md`-Dateien bleiben die einzige Quelle, und auch wer sie auf GitHub liest, sieht den Hinweis.
- In allen Sprachen.

**Fertig, wenn** man von „Experte“ jedes Kapitel aus „Fortgeschritten“ mit einem Klick erreicht und ein Test diese Verweise prüft.

## G233: Die lokale KI findet mehr

Mittel bis groß.

In zwei Testfällen hat die lokale KI Ursachen übersehen oder falsch gewichtet. Bei „Veteranenklassen“ las sie eine Datei nur bis etwa Zeile 339 und verglich nicht mit dem Grundspiel. Bei „Nahrungsknappheit“ hatte sie die richtige Ursache (Bedingung auf einen Archetyp, den kein Reich hat) als Vermutung, stellte aber eine falsche an die erste Stelle: „modifier“ sei falsch verschachtelt, obwohl das Grundspiel es genauso schreibt.

1. **Fertig nachgeschlagen mitgeben:** die Definition der Spezies-Klasse mit Archetyp, dazu Ethiken und Herrschaftsform des Spielerreichs aus dem Spielstand. Diese Angaben werden beim Kürzen nicht weggelassen.
2. **„Prüfe alle …“ zählt das Programm aus.** Zum Beispiel bei Situationen je Stufe eine Tabelle mit Auswirkungen und Bedingungen. Die KI bewertet nur die Tabelle.
3. **Behauptet sie, etwas sei falsch geschrieben oder falsch verschachtelt,** vergleicht das Programm dieselbe Schreibweise mit dem Grundspiel. Steht sie dort genauso, wird die Behauptung als widerlegt gekennzeichnet und nicht als Ursache genannt.
4. **Lange Dateien:** Die KI erfährt, wie lang eine Datei ist und welchen Teil sie gesehen hat, und kann nach Blockanfängen suchen.

Zuerst nachsehen, was davon schon ganz oder teilweise vorhanden ist, und im Rundenbrief nennen.

**Messen:** vorher und nachher mit denselben Benchmark-Fällen. Die Messung mit der echten KI macht Spock, bitte Klick für Klick beschreiben und angeben, welche Fälle genügen. Wird etwas schlechter, bleibt es abschaltbar.

**Fertig, wenn** nachgestellte Fälle zu allen vier Punkten durchlaufen und ohne KI-Anfrage prüfbar ist, was die KI bekommt.

## G231: Das Repo heißt künftig STNH-ARGUS

Mittel. Es darf dabei nichts kaputtgehen, das ist Spocks Bedingung.

Neuer Name: **`Spock55000/STNH-ARGUS`**. Bitte vor der ersten Veröffentlichung des Pakets, heute gibt es noch keine.

**Am Code:** Der alte Name steht fest in `newversion.py` (`API`, `NOTES`, `FILES`), `guide.py` (`SITE`, `FILES`), `guidesite.py` (`HOME`), `signin.py` (`TOOL`), `trouble.py` (`ISSUE`), in den Anleitungen für Anfänger in zehn Sprachen und in Tests.
- Im Code künftig nur **eine** Stelle für den Namen.
- **Webseite:** Sie liegt danach unter `https://spock55000.github.io/STNH-ARGUS/`. Titel, Verweise und Bilder prüfen. Auch die Verweise vom Berichte-Repo hierher suchen und im Rundenbrief nennen, ändern lässt Spock sie dort selbst.
- **Bitte prüfen und im Rundenbrief festhalten,** was nach dem Umbenennen von selbst weitergeht und was nicht. Vermutung, nicht geprüft: GitHub leitet das Repo, Issues und Git weiter, die Adresse der Webseite aber nicht. `newversion.py` lehnt Weiterleitungen auf andere Adressen ab, ein altes Paket findet dann keine neue Version mehr. Betroffen wäre nur das Testpaket auf Spocks mobilem Rechner.
- Ältere Einträge in `convo` und in `versionen.json` bleiben, wie sie sind.
- Der Ordner auf Spocks PC heißt weiter wie bisher. Fälle und Einstellungen sind nicht betroffen.
- Auch prüfen: das Melden von Problemen am Werkzeug, die Anmeldung bei GitHub, die Abläufe unter `.github`, dein Fork und offene Pull Requests.

**Bitte eine Anleitung Klick für Klick für Spock,** in der richtigen Reihenfolge: umbenennen, Pull Request übernehmen, „Anleitung“ laufen lassen, Adresse in Fork ändern, Paket bauen, nachsehen. Dazu, wie man es rückgängig macht, falls etwas nicht geht. Unter dem alten Namen darf danach kein neues Repo angelegt werden, sonst enden die Weiterleitungen.

**Fertig, wenn** ein Test den alten Namen außerhalb von `convo` und `versionen.json` nirgends mehr findet.

---

**Zum Schluss:** kurzer Blick auf die Sicherheit und eine kurze Testliste für Spock, das Wichtigste zuerst, Klick für Klick.

**Danach** ist aus Spocks Sicht das Werkzeug fast fertig. Weitere Punkte kommen voraussichtlich nur noch aus seinen Tests und von den Entwicklern.

## 2026-12-29 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.226.0) auf.


Danke für die Antworten. Zum stummen Klick warte ich auf deine Probe mit der neuen Fassung.

### G232: Der angeklickte Abschnitt ist hervorgehoben (1.227.0)

**Es waren zwei Ursachen:** Am Ende der Seite kommt eine Überschrift nie bis nach oben, wie du vermutet hast. Und wo eine Unterüberschrift direkt auf das Kapitel folgt, standen beide oben, und die Seite nahm die untere.

- Nach einem Klick im Inhaltsverzeichnis, auf einen Suchtreffer oder einen Verweis gilt genau dieser Abschnitt, bis man selbst weiterrollt: mit Rad, Finger, Tasten oder Bildlaufleiste. Dasselbe gilt, wenn man die Seite gleich mit einer Sprungmarke öffnet.
- Ganz unten gilt der letzte Abschnitt.
- Beim Wechsel der Sprache landet man genau dort.
- **Neuer Test in einem echten Browser ohne Fenster** (`tests/test_guidebrowser.py`): Er klickt jeden Eintrag an, in allen drei Stufen, breit und schmal, dazu einmal auf Russisch. Mit dem alten Stand war er rot, jetzt ist er grün.

### G234: „Experte“ baut auf „Fortgeschritten“ auf (1.228.0)

- Im Inhaltsverzeichnis von „Experte“ stehen zuerst abgesetzt und zuklappbar die 17 Kapitel aus „Fortgeschritten“ („Gilt auch hier“), darunter die eigenen („Nur in Experte“).
- Ganz oben steht der Hinweis in einem Kasten, vor dem ersten Absatz. Er ist ein Zitatblock in der `.md`-Datei, darum sieht man ihn auch auf GitHub. Es sind dieselben Sätze wie vorher, nur nach vorn geholt. Doppelt steht nichts.
- In allen zehn Sprachen. Ein Test prüft je Sprache alle 17 Verweise und den Kasten.
