# Zweiunddreißigste Runde: Aufträge an den Claude von Grinsel

Status: fertig (1.230.0), wartet auf Spock: G232, G234 und G233 übernehmen, G231 am Tag des Umbenennens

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

### G233: Die lokale KI findet mehr (1.229.0)

**Was schon da war:** `lies` nannte bereits „Zeile a bis b von N“, und die Vorprüfung löste eigene Trigger auf. Den Rest gab es nicht. **Ein alter Fehler kam dabei heraus:** Die Ethiken des Reichs standen nie in der Spielstand-Auswertung, weil sie im Spielstand anders heißen als angenommen. Das ist behoben.

1. **Reich aus dem Spielstand:** Spezies-Klasse, Archetyp mit Datei und Zeile, Eigenschaften, Ethiken, Herrschaftsform, Regierung und Prinzipien stehen als gesicherte Befunde vorn. Gesicherte Befunde kürzt das Werkzeug nie. Dafür genügt ein angehängter Spielstand, man muss ihn nicht eigens auswerten. Nicht bei Textfehlern.
2. **Ausgezählt:** Bei Situationen immer, bei anderen Objekten nur, wenn der Tester nach „allen“ fragt: eine Tabelle je Stufe und Vorgehensweise mit Grenzen, Auswirkungen und Bedingungen. Passt sie nicht ganz hinein, steht dabei, wie viele Zeilen fehlen. Der Auftrag sagt der KI, dass sie die Zeilen bewerten und nicht selbst zählen soll.
3. **Falsch geschrieben oder verschachtelt:** Das Programm sucht dieselbe Anordnung im selben Ordner des Grundspiels. Steht sie dort genauso, bekommt die KI den Einwand mit Datei und Zeile und darf einmal nachbessern. Bleibt sie dabei, fliegt der Satz aus der Ursache und steht unter „Widerlegt (ohne KI geprüft)“. Bleibt dann keine Ursache übrig, heißt es „Belege fehlen“. Gilt für lokale KI und Gemini, nicht für Claude.
4. **Lange Dateien:** Nach jedem Lesen steht da, wie viele Zeilen noch kommen. Das neue Werkzeug `bloecke` zeigt, welcher Block in welchen Zeilen steht, auch innerhalb eines Blocks. Vor der Antwort erfährt die KI noch einmal, welche Teile sie nicht gelesen hat. Der Prüfer sieht das auch.

**Abschaltbar:** ⚙ Einstellungen → KI → „Mehr für die KI nachschlagen und nachprüfen“, für alle vier Punkte zusammen. Ausgeschaltet bekommt die KI dieselbe Anfrage wie vorher.

**Deine zwei Testfälle habe ich nicht benutzt.** Sie waren als Prüfstein zurückgehalten, darum gibt es keine Regel, kein Beispiel und keinen Test dazu, und ich habe sie mir nicht angesehen. Gebaut ist nur Allgemeines, geprüft mit erfundenen Beispielen und Dateien des Grundspiels. Damit taugen sie weiter als ehrliche Probe.

**Tests:** alle vier Punkte nachgestellt, dazu im ganzen Werkzeug, was genau in der Anfrage steht. Eine KI wird dabei nie gefragt. Ob die Antworten wirklich besser werden, **weiß ich nicht**, das zeigt erst deine Messung.

**So misst du, Klick für Klick** (Stellaris geschlossen):
1. ⚙ Einstellungen → KI: „Mehr für die KI nachschlagen und nachprüfen“ **ausschalten**.
2. Oben „📊 Benchmarks“, Größe „groß“, dein Modell ankreuzen, „▶ Start“. Warten, bis der Lauf fertig ist.
3. Den Haken in den Einstellungen wieder **setzen**, denselben Lauf noch einmal starten.
4. Beide Läufe markieren (Strg + Klick), Reiter „Vergleich“.
5. Es zählen nur die fünf Analysen a1, a4, a5, a6 und a7, je dreimal. Alle übrigen Aufgaben betreffen die Großprüfung, die ist nicht geändert. Zum schnellen Ansehen genügt die Größe „mittel“ mit a1, a4 und a5, je einmal.
6. Danach deine beiden zurückgehaltenen Fälle, einmal mit und einmal ohne Haken, mit demselben Modell.

Schlechter ist es, wenn mit Haken weniger Analysen „richtig“ sind oder mehr „falsch“. „Belege fehlen“ statt „falsch“ ist eine Verbesserung. Dann bitte den Haken auslassen und mir den Bericht geben („Bericht speichern …“).

### Blick auf die Sicherheit (G232 bis G234)

- **Neues Werkzeug `bloecke`:** liest nur, mit denselben Grenzen wie `suche` und `lies`. Pfade außerhalb werden abgelehnt, ein Test versucht es. Eine Liste von Blöcken zählt nicht als Beleg.
- **Vergleich mit dem Grundspiel:** Die KI liefert nur den Namen und die Stelle. Gesucht wird danach mit festen Mustern, ihre Antwort wird nie als Muster oder Pfad benutzt.
- **Aus dem Spielstand** gehen Klasse, Archetyp, Eigenschaften, Ethiken und Regierung an die KI, keine Namen von Spielern.
- **Webseite:** nichts Neues von fremden Servern. Gemerkt wird weiter nur Sprache und hell oder dunkel.

### Testliste (G232 bis G234)

1. **Webseite, Hervorhebung:** „Fortgeschritten“ öffnen, Kapitel 17 anklicken: Es ist hervorgehoben. Danach Kapitel 7, dann ein Unterkapitel. Mit dem Rad weiterrollen: Die Hervorhebung geht wieder mit.
2. **Webseite, Sprache:** Bei Kapitel 17 auf Englisch umschalten: Du landest bei Kapitel 17.
3. **„Experte“:** Oben steht der Kasten, links zuerst „Gilt auch hier“. Ein Klick auf „12. Testplan“ führt nach „Fortgeschritten“.
4. **Lokale KI:** Einen Fall mit einer Situation und angehängtem Spielstand suchen. Unter „Fundstellen“ steht „Ausgezählt“, im Reiter „Spielstände“ das Reich mit Archetyp.
5. **Messen:** wie oben bei G233 beschrieben.

### G231: Das Repo heißt künftig STNH-ARGUS (1.230.0)

**Bitte erst übernehmen, wenn du am selben Tag umbenennst.** Die anderen drei Pull Requests gehen ohne diesen.

Der Name steht im Code nur noch in `ourrepo.py`. Ein Test findet den alten außerhalb von `convo` und `versionen.json` nirgends mehr. In den Anleitungen führen alle Verweise zum neuen Namen.

**Was nach dem Umbenennen geschieht.** Ausprobiert habe ich es an einem fremden Repo, das früher einmal umbenannt wurde, denn an deinem geht das vorher nicht:

| | Unter der alten Adresse |
|---|---|
| Seite des Repos, Issues, Releases, Dateien im Browser | wird weitergeleitet |
| Git, also Fork: holen und senden | geht weiter, die Adresse trotzdem bald ändern |
| Rohdateien (`raw.githubusercontent.com`) | gehen weiter |
| Schnittstelle von GitHub (`api.github.com`) | leitet auf eine Adresse mit Nummer weiter. **Ältere Fassungen des Werkzeugs lehnen das ab:** „Nach neuer Version sehen“ und „Auf GitHub melden“ gehen dort erst nach dem Erneuern wieder. Deine Vermutung stimmt |
| **Webseite der Anleitungen** | **wird nicht weitergeleitet** (steht so in der Hilfe von GitHub). Ältere Fassungen öffnen dann die `.md`-Datei auf GitHub, das geht |

- **Abläufe unter `.github`:** Den Namen nennt keiner, sie nehmen ihn von GitHub. Nichts zu ändern.
- **Anmeldung bei GitHub:** Der Zugang im Werkzeug bleibt. Ob die GitHub-App für das umbenannte Repo ohne Weiteres weiter gilt, konnte ich nicht prüfen. Darum steht es unten in der Liste.
- **Grinsels Fork und offene Pull Requests** bleiben verbunden. Den Fork stelle ich selbst um.
- **Berichte-Repo:** Der alte Name steht dort an genau einer Stelle, `tools/argus.py`, Zeile 4 (`TOOL = …`). Dank der Weiterleitung geht der Verweis auch ohne Änderung.
- **Betroffen ist nur dein Testpaket** auf dem mobilen Rechner. Dort das neue Zip in denselben Ordner entpacken und überschreiben, die Fälle bleiben.

**Klick für Klick, in dieser Reihenfolge:**
1. **Umbenennen:** im Repo auf **Settings**, ganz oben bei **Repository name** `STNH-ARGUS` eintragen, **Rename**.
2. **Diesen Pull Request übernehmen:** **Merge pull request**, **Confirm merge**.
3. **Webseite:** **Actions → Anleitung**. Der Lauf startet von selbst, sonst **Run workflow**. Danach `https://spock55000.github.io/STNH-ARGUS/` öffnen.
4. **Fork auf deinem PC:** oben **Repository → Manage Remotes** (oder links Rechtsklick auf **origin → Edit**), Adresse `https://github.com/Spock55000/STNH-ARGUS.git`, speichern, dann **Fetch** und **Pull**. Der Ordner auf deinem PC heißt weiter wie bisher. Wie die Menüpunkte in deiner Fassung von Fork genau heißen, konnte ich nicht nachsehen.
5. **Alten Entwurf löschen:** unter **Releases** den Entwurf mit dem alten Stand, falls es einen gibt.
6. **Paket bauen:** **Actions → Paket → Run workflow**. Den neuen Entwurf laden und ausprobieren.
7. **Nachsehen,** im Werkzeug mit 1.230.0:
   - „❓ Anleitung“ öffnet die Webseite unter dem neuen Namen.
   - „🛠 Problem melden“ → „Auf GitHub melden“ zeigt die Vorschau. Kommt dort eine Meldung über fehlende Rechte: auf GitHub unter **Settings → Applications → Installed GitHub Apps** beim Werkzeug nachsehen, ob STNH-ARGUS angehakt ist.
   - Fork holt ohne Fehler.
8. Erst danach das Paket veröffentlichen.

**Nie wieder ein Repo mit dem alten Namen anlegen,** sonst enden alle Weiterleitungen.

**Rückgängig machen:** unter **Settings → Repository name** wieder den alten Namen eintragen. Dann den Pull Request auf GitHub öffnen, unten **Revert** anklicken und den neuen Pull Request übernehmen. **Actions → Anleitung → Run workflow**. Danach ist alles wie vorher.

**Sicherheit:** Die Liste der Adressen, an die der Zugang gehen darf, enthält jetzt den neuen Namen statt des alten. Weiterleitungen lehnt das Werkzeug weiter überall ab, sonst könnte jemand mit einem neuen Repo unter altem Namen sie ausnutzen.
