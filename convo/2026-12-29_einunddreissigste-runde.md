# Einunddreißigste Runde: Aufträge an den Claude von Grinsel

Status: fertig (1.226.0), wartet auf Spock: übernehmen, zwei Dateien für .github, testen

## 2026-12-29 · Spock (eingetragen von Claude für Spock)

Danke für Runde 30 und den Nachtrag, beides ist übernommen (1.212.0). Spock hat das Paket ohne Python auf einem PC ohne Python, Ollama und Claude Code gestartet: Es läuft. Das meiste hier stammt aus diesem Test.

Je Punkt ein eigener Pull Request. **Reihenfolge:** G226, G225, G229, G230, G227, G228. G228 zuletzt, weil sich vorher noch Texte ändern, und je Sprache ein eigener Pull Request. Reicht die Zeit nicht, fehlt dann nur eine Sprache.

Der Code ist an 1.211.0 gelesen.

## G226: Was nicht eingerichtet ist, ist ausgegraut

Mittel.

**Beobachtet:** In „Experte einrichten“ hat Spock alles übersprungen. Danach sahen alle Knöpfe für die KI benutzbar aus. „Lokal analysieren“ tat beim Klick nichts, auch keine Meldung.

**Am Code:**
- Ohne Modell sollte `setupwin.need` den Schritt „Ollama“ öffnen (`gui.py`, `analyse_bug`). **Warum bei Spock nichts kam, ist nicht geklärt.** Bitte zuerst nachstellen und die Ursache im Rundenbrief nennen. Ein stiller Ausstieg ist „Komplexes Thema“ zusammen mit der lokalen KI (`if hard and engine == "ollama": return`).
- Die Modellauswahl zeigt das eingestellte Modell, auch wenn es nicht da ist: `cmb_model` beginnt mit `cfg["ollama_model"]`, und `_on_engines` ändert ohne Modelle nichts daran.

**Gewünscht:**
- Alles, wofür Ollama, ein Modell, das Bildmodell, Claude Code oder Gemini fehlt, ist ausgegraut, und zwar nur das, was genau diese KI braucht. Fehlt nur Ollama, bleibt „Mit Claude analysieren“ benutzbar.
- **Ein Klick auf Ausgegrautes bleibt nie ohne Antwort.** Es steht da, was fehlt, zum Beispiel „Ollama ist nicht eingerichtet“, und ein Knopf öffnet genau diesen Schritt in „Experte einrichten“ mit der Anleitung dazu. Der Hinweis beim Darüberfahren sagt dasselbe kurz.
- Ist kein Modell da, steht in der Auswahl „kein Modell da“. Die Einstellung selbst wird dabei nicht überschrieben.
- Solange noch gesucht wird, ist nichts vorschnell grau, höchstens „wird geprüft …“.
- Ist die KI später da, werden die Knöpfe ohne Neustart benutzbar, spätestens nach ↻ oder „Noch einmal prüfen“.
- **„Experte einrichten“ leichter wiederfinden.** Spock wusste nach dem Überspringen nicht, wie er zurückkommt (heute ⚙ Einstellungen, „KI“). Ein Klick auf „Ollama aus“ oder „Claude Code fehlt“ unten öffnet den passenden Schritt, und beim Überspringen steht einmal da, wo es weitergeht.
- „KI-Antwort einfügen …“ und „Prompt kopieren“ brauchen keine Einrichtung und bleiben immer benutzbar.

**Fertig, wenn** ein Test jeden Zustand nachstellt (nichts da, nur Ollama ohne Modell, nur Modell, nur Claude, nur Gemini, alles), dabei genau die richtigen Knöpfe grau sind und jeder Klick eine sichtbare Antwort gibt.

## G225: Im Paket sofort sehen, was man startet

Klein bis mittel.

`ARGUS.bat` liegt zwischen sehr vielen anderen Dateien. Spock hofft, dass die Leute sie finden.
- Wer das entpackte Paket öffnet, sieht sofort den Start und eine kurze Lies-mich-Datei: was man doppelklickt und wo die eigenen Fälle liegen, auf Englisch und Deutsch.
- **Weg bitte kurz vergleichen und begründen,** zum Beispiel ein Name, der ganz oben steht, oder der Programmcode in einem Unterordner.
- **Die Bedingungen aus F5 gehen vor:** Fälle, Bilder, Fallordner, Einstellungen und Protokolle bleiben normale Dateien im gewohnten Ordner, mit denselben Namen. `Starten.bat` und das Holen über Fork gehen unverändert weiter. Das ist wichtiger als ein schöner Ordner.
- Ein Paket mit 1.211.0 oder 1.212.0 muss sich mit „⬆ Nach neuer Version sehen …“ weiter erneuern lassen, ohne Fälle zu verlieren. Verknüpfungen und Angeheftetes dürfen nicht ins Leere zeigen.

**Fertig, wenn** ein Test ein altes Paket mit Fällen auf das neue bringt, alle Fälle noch da sind und beide Starts gehen.

## G229: Lücken im Anfänger-Modus

Klein. Beides hast du in Runde 30 selbst gefunden.
- **Fehlt die Mod-Version,** ist die Ampel rot, und im Anfänger-Modus gibt es kein Feld dafür. Dort bitte ein Feld, das nur erscheint, wenn sie fehlt.
- **Kein oder ein falscher Link in Schritt 4** steht nur klein unten. Bitte direkt am Feld sagen, was fehlt und wie ein richtiger Link aussieht.

**Fertig, wenn** ein Bericht ohne erkannte Mod-Version im Anfänger-Modus fertig wird, ohne die Stufe zu wechseln.

## G230: Neue Versionen bekannt machen

Mittel. Nur für das Paket ohne Python, wer Fork benutzt, holt neue Versionen dort.
- **Hinweis auf eine neue Version.** Heute muss man selbst nachsehen. Beim zweiten Start fragt das Werkzeug **einmal**: „Soll A.R.G.U.S. einmal am Tag nachsehen, ob es eine neue Version gibt?“ Ohne Ja geht nichts ins Netz. Umschalten geht unter ⚙ Einstellungen, „Wartung“. Gibt es eine, steht oben ein kleiner Hinweis, der das vorhandene Fenster öffnet. Eingespielt wird nur auf Klick.
- **Was ist neu?** Das Fenster zeigt vor dem Einspielen die Einträge der neuen Versionen in der eingestellten Sprache, sonst auf Englisch. Woher der Text kommt, bitte so wählen, dass er wie heute nur aus diesem Repo stammt und nur als Text angezeigt wird.
- **Der Entwurf unter „Releases“** enthält von selbst eine kurze Liste der Änderungen seit der letzten veröffentlichten Version, aus `versionen.json`, auf Englisch.
- **Gibt es zu dieser Version schon eine Veröffentlichung oder einen Entwurf,** hält der Ablauf mit einem verständlichen Satz an, statt etwas doppelt anzulegen.
- **Alte Sicherungen** (`_sicherung_…`) sammeln sich bei jedem Einspielen. „🧹 Debug-Ordner aufräumen“ oder etwas Eigenes zeigt sie mit Datum und Größe. Ausgewählte kommen nach einer Rückfrage in den Papierkorb, nie von selbst. Die neueste bleibt immer.
- Die Änderung an `paket.yml` bitte wieder als Text nach `convo` legen, Spock übernimmt sie selbst.

**Fertig, wenn** nachgestellt ist: ohne Ja keine Anfrage, mit Ja höchstens eine am Tag, ohne Internet kein Fehlerfenster, und die Sicherungen verschwinden nur auf Klick.

## G227: Die Anleitungen als hübsche Webseite

Mittel bis groß.

„❓ Anleitung“ öffnet heute die `.md`-Datei auf GitHub. Spock wünscht sich dafür eine kleine, hübsche Webseite wie beim Berichte-Repo (`stnh-reports`), die sich leichter liest.
- **Eine Seite für alle drei Stufen,** Anfänger, Fortgeschritten und Experte zum Umschalten, mit Inhaltsverzeichnis an der Seite, Suche und den Bildern. Aussehen passend zum Berichte-Repo und zu A.R.G.U.S., hell und dunkel, auch am Handy lesbar.
- **Die `.md`-Dateien bleiben die einzige Quelle.** Die Seite entsteht daraus, nichts steht doppelt.
- Sprachauswahl wie im Berichte-Repo. Das Werkzeug öffnet die Seite gleich in der eingestellten Sprache und Stufe.
- Veröffentlicht über GitHub Pages dieses Repos. **Pages einschalten und Dateien unter `.github` macht Spock selbst.** Bitte eine Anleitung Klick für Klick in den Rundenbrief und die Datei als Text nach `convo`.
- Die Seite lädt nichts von fremden Servern, keine Schriften, keine Zähler.
- **Solange die Seite noch nicht eingeschaltet ist,** muss „❓ Anleitung“ weiter gehen, also die `.md` öffnen. Dieselben Dateien liegen weiter im Ordner `anleitung`.
- Alle alten Verweise auf die `.md`-Dateien bleiben gültig.

**Fertig, wenn** ein Test alle Verweise, Bilder und Sprungmarken der gebauten Seite prüft und die Suche in jeder Sprache etwas findet.

## G228: Diesmal alles gleich übersetzt

Groß, aber teilbar.

Spock möchte, dass am Ende dieser Runde **in jeder Sprache der Auswahl alles übersetzt ist.**
- **Oberfläche:** Alle neuen Texte dieser Runde und die Lücken aus F5 (bei 1.211.0 fehlten in Französisch, Russisch, Walisisch, Italienisch, Spanisch, Portugiesisch und Polnisch je 23 Texte). Ein Test meldet am Ende dieser Runde keine Lücke. **Danach gilt wieder die Regel aus G220:** Pflicht sind Deutsch, Englisch und Finnisch, die übrigen dürfen nachhinken.
- **Anleitungen und Webseite:** zuerst **alle drei auf Englisch,** dann die für **Anfänger in allen Sprachen,** danach „Fortgeschritten“ und „Experte“ je Sprache. Reicht die Zeit nicht, fehlt so nur Seltenes. Fehlt eine Übersetzung, zeigt die Seite Englisch und sagt das in einem Satz.
- Reihenfolge der Sprachen: Englisch, Finnisch, Französisch, Russisch, Walisisch, Italienisch, Spanisch, Portugiesisch (Brasilien), Polnisch.
- **Knöpfe heißen in der Anleitung genau so wie im Werkzeug in dieser Sprache.** Der Test aus G222 prüft das je Sprache.
- Klingonisch bleibt, wie es ist, die Anleitung dazu ist Englisch. Warnungen und Rückfragen bleiben dort Englisch.
- Der Hinweis „Mit KI übersetzt, nicht von Muttersprachlern geprüft“ steht auch auf der Webseite, mit dem Weg zu „Falschen Text melden“. Er bleibt auch bei Finnisch (Spock).
- Die Bilder dürfen in allen Sprachen dieselben sein. Dann bitte die englische Oberfläche zeigen, außer in der deutschen Anleitung.

**Fertig, wenn** je Sprache der Test ohne Lücke durchläuft, kein Text aus einem Knopf läuft und jede Anleitung für Anfänger in jeder Sprache da ist.

---

**Zum Schluss:** Blick auf die Sicherheit, vor allem bei der Nachfrage nach neuen Versionen und der Webseite. Dazu eine Testliste für Spock, das Wichtigste zuerst, Klick für Klick. Dateien, die Spock selbst nach `.github` legen muss, bitte gesammelt an einer Stelle nennen.

**Bitte nicht verwenden:** Spocks Spielstände und Fälle als Beispiele auf der Webseite. Dort nur erfundene Beispiele, keine echten Namen und keine Pfade.

## 2026-12-29 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.212.0) auf.


### G226: Was nicht eingerichtet ist, ist ausgegraut (1.213.0)

**Warum bei dir nichts kam:** Nachgestellt auf GitHub, auf einem PC ohne Ollama und Claude Code: „Experte“ gewählt, alles übersprungen, gesucht, geklickt. Fehlt nur Ollama, ging der passende Schritt dort jedes Mal auf. **Stumm blieb der Klick nur, wenn „Komplexes Thema“ angehakt war.** Dann war der Knopf gesperrt, das war im dunklen Design kaum zu sehen, und nichts sagte warum. Das ist die wahrscheinliche Ursache, sicher weiß ich es nicht. **Frage an Spock:** War der Haken gesetzt? Wenn nicht, hilft mir die neueste Datei in `debug\_laeufe` von dem Test-PC, dort steht jeder Klick.

- Knöpfe, die eine KI brauchen, sperren sich jetzt selbst (`aibutton.py`), in allen Fenstern, auch in Vorsortieren, Zusammenfassen, MIDAS, Testmod, Regeln messen und beim Übersetzen. Grau ist nur, was genau diese KI braucht. „Bild lesen“ geht mit Bildmodell oder Claude.
- Ein Klick auf Graues öffnet ein kleines Fenster: Das fehlt, dazu „🧭 Schritt für Schritt einrichten“ genau zu diesem Schritt. Der Hinweis beim Darüberfahren sagt es kurz.
- „Komplexes Thema“ sperrt die lokale KI weiter, der Klick sagt jetzt den Grund.
- Unterschieden wird auch: Ollama fehlt, oder Ollama läuft und hat nur kein Modell. Bisher hieß beides „Ollama aus“, und das Werkzeug versuchte dann bis zu 20 Sekunden, das laufende Ollama zu starten.
- **Gemini:** Der Knopf bleibt ohne Schlüssel unsichtbar wie bisher, statt grau dazustehen. Die meisten brauchen ihn nie.
- Der Test stellt alle sechs verlangten Zustände nach und einen siebten mit Bildmodell. Er klickt in jedem auf jeden benutzbaren KI-Knopf im Hauptfenster.

### G225: Im Paket sofort sehen, was man startet (1.214.0)

| | Name, der ganz oben steht | Programmcode in einen Unterordner |
|---|---|---|
| Man sieht | die Ordner, darunter als Erstes den Start und die Lies-mich-Datei | fast nur den Start |
| Fälle, Bilder, Einstellungen | bleiben, wo sie sind | Das Werkzeug legt sie neben seinen Code. Sie zögen mit um, oder viele Stellen müssten geändert werden |
| `Starten.bat` und Fork | unverändert | Der Code läge im Repo woanders als im Paket |
| Pakete mit 1.211.0 und 1.212.0 | nehmen die neue Version an | **lehnen sie ab:** Sie verlangen `gui.py` im obersten Ordner |

**Gebaut ist der erste Weg.** Der zweite verstößt gegen F5 und ließe deine Tester mit altem Paket stehen.

- `_ARGUS_START.bat` ist die erste Datei, `_README_LIESMICH.txt` die zweite. Der Explorer zeigt Ordner immer davor, das lässt sich nicht ändern. Ein Test sortiert mit derselben Funktion wie der Explorer.
- In der Lies-mich-Datei steht zuerst auf Englisch, dann auf Deutsch: entpacken, was man doppelklickt, wo Fälle, Bilder und Einstellungen liegen und wie eine neue Version kommt.
- `ARGUS.bat` bleibt, weil Verknüpfungen darauf zeigen können und ältere Pakete sie in jeder neuen Version verlangen. Beide tun dasselbe.
- **Geprüft:** Mit dem echten Programmcode von 1.211.0 wurde ein Ordner mit Fällen auf dieses Paket gebracht. Alle Fälle waren danach noch da. Die Starts `_ARGUS_START.bat`, `ARGUS.bat` und `Starten.bat` probiert der Test auf GitHub mit dem fertigen Paket.

### G229: Lücken im Anfänger-Modus (1.215.0)

- **Mod-Version:** Konnte das Werkzeug sie nicht lesen, steht in Schritt 3 ein Feld dafür, mit den letzten Versionen zur Auswahl, soweit bekannt. Sonst ist es nicht zu sehen. Beim Tippen verschwindet es nicht.
- **Link in Schritt 4:** Direkt unter dem Feld steht jetzt, was fehlt, und darunter ein Beispiel. Eine Einladung zum Server wird eigens erkannt, denn der Knopf dafür steht gleich darüber. „✓ Fertig“ macht mit einem falschen Link nicht mehr weiter.

### G230: Neue Versionen bekannt machen (1.216.0)

- **Frage beim zweiten Start,** genau einmal, nur im Paket. Ohne Ja geht nichts ins Netz. Umschalten unter ⚙ Einstellungen, „Wartung“. Kommt beim selben Start schon eine andere Frage, wartet diese bis zum nächsten.
- **Mit Ja höchstens eine Anfrage am Tag.** Auch eine misslungene zählt. Ohne Internet passiert nichts, kein Fenster, keine Meldung.
- **Hinweis:** In „Fortgeschritten“ und „Experte“ wird aus der Versionsnummer oben rechts „⬆ 1.217.0“, denn daneben ist im kleinsten Fenster kein Platz mehr. Im Anfänger-Modus erscheint ein eigener Knopf. Beide öffnen das vorhandene Fenster.
- **Was ist neu?** steht im Fenster vor dem Einspielen. Der Text ist `versionen.json` aus diesem Repo, genau an der Marke der Veröffentlichung, also dieselbe Datei wie im Paket. Er bleibt reiner Text und ist in der Länge begrenzt. Lässt er sich nicht laden, geht das Einspielen trotzdem.
- **Text im Entwurf:** `package.py` schreibt die Änderungen seit der letzten veröffentlichten Version auf Englisch, höchstens 40 Zeilen. Gibt es noch keine Veröffentlichung, nur die der neuen Version.
- **Schon vorhanden:** Gibt es zu dieser Version einen Entwurf oder eine Veröffentlichung, hält der Ablauf an und sagt, was zu tun ist.
- **Alte Sicherungen:** eigener Knopf unter „Wartung“, weil „Debug-Ordner aufräumen“ zu Fällen gehört. Die neueste lässt sich nicht löschen, auch nicht, wenn alle markiert sind. Ordner, die nur ähnlich heißen, stehen nicht in der Liste.
- Der neue Ablauf liegt in `convo/2026-12-29_ablauf-paket.yml.txt`, siehe „Dateien für .github“ am Ende.

### G227: Die Anleitungen als Webseite (1.217.0)

- **`guidesite.py`** baut aus den `.md`-Dateien je Sprache und Stufe eine Seite. Sie bleiben die einzige Quelle. Oben schaltet man die Stufe um, daneben Sprache und hell oder dunkel. Links steht das Inhaltsverzeichnis, es zeigt den Abschnitt, den man gerade liest. Farben und Sternenhimmel sind die vom Berichte-Repo, die Knopfnamen sind hervorgehoben.
- **Suche** über alle drei Stufen, ohne Akzente und Groß- oder Kleinschreibung zu beachten. Treffer in der Überschrift stehen zuerst.
- **Sprache wechseln** bleibt beim selben Abschnitt. Sprache und hell oder dunkel gelten zusammen mit dem Berichte-Repo, weil beide unter derselben Adresse liegen.
- **Nichts von fremden Servern:** Schriften, Bilder und Skripte liegen dabei, keine Zähler. Eine Richtlinie in jeder Seite verbietet dem Browser alles andere. Ohne Skript bleibt alles lesbar, nur Suche und Umschalter für hell und dunkel fehlen.
- **„❓ Anleitung“** fragt beim Klick eine kleine Datei auf der Seite ab. Ist sie da, öffnet sich die Seite in Sprache und Stufe des Werkzeugs, sonst wie bisher die `.md`-Datei. Du musst also nichts umstellen, wenn du die Seite einschaltest.
- Alle alten Adressen der `.md`-Dateien gelten weiter. Übersetzungen liegen daneben, zum Beispiel `anleitung/en/anfaenger.md`.
- **Tests:** Jeder Verweis, jedes Bild und jede Sprungmarke auf allen 30 Seiten, jedes Wort der Datei steht auf der Seite, und die Suche findet in jeder Sprache etwas.
- **Nicht geprüft:** die Seite auf einem echten Handy. Angesehen habe ich sie in Chrome, breit und schmal.

Was du dafür einschalten musst, steht am Ende unter „Dateien für .github“.

### G228: Alles übersetzt (ab 1.218.0)

**Zuerst Englisch (1.218.0):** alle drei Anleitungen unter `anleitung/en/`, mit Bildern der englischen Oberfläche. Alle anderen Sprachen zeigen dieselben Bilder.

- **Der Test aus G222 gilt jetzt je Sprache und ist strenger:** Je Abschnitt müssen genau dieselben Knöpfe vorkommen, und zwar mit dem Namen, den sie im Werkzeug in dieser Sprache haben. Dazu gleich viele Listenpunkte, Nummern, Tabellenzeilen und Bilder, und derselbe Code.
- **Beim Übersetzen gefunden und behoben:** „🌐 Felder ins Englische“ ging nur von Deutsch oder Finnisch aus. Bei russischem Text sagte es sogar „Nichts zu übersetzen“. Jetzt nennt der Auftrag an die lokale KI auch die eingestellte Sprache. Wie gut das Ergebnis ist, ist nur für Deutsch ausprobiert.
- **Bekannte Grenze:** Die Ampel erkennt weiter nur deutschen Text im Bericht, keinen in anderen Sprachen. Die Anleitungen sagen das so.

**Je Sprache ein eigener Pull Request.** In jeder gibt es alle drei Anleitungen, und in der Oberfläche fehlt kein Text mehr:

- Finnisch: 1.219.0, die Oberfläche war schon vollständig
- Französisch: 1.220.0, 72 neue Texte der Oberfläche
- Russisch: 1.221.0, 72 neue Texte der Oberfläche
- Walisisch: 1.222.0, 72 neue Texte der Oberfläche
- Italienisch: 1.223.0, 72 neue Texte der Oberfläche
- Spanisch: 1.224.0, 72 neue Texte der Oberfläche
- Portugiesisch (Brasilien): 1.225.0, 72 neue Texte der Oberfläche
- Polnisch: 1.226.0, 72 neue Texte der Oberfläche

**Lücken am Ende dieser Runde: keine.** Alle 3.415 Texte der Oberfläche gibt es in jeder Sprache der Auswahl außer Klingonisch. Danach gilt wieder die Regel aus G220.

**Übersetzt hat eine KI (Claude).** Die Anfänger-Anleitung auf Englisch habe ich ganz gelesen, die übrigen Fassungen nur in Stichproben. Aufbau, Knopfnamen, Verweise und Code prüft der Test. Ob das Finnische, Walisische oder Polnische gut klingt, kann nur jemand sagen, der die Sprache spricht.

### Dateien für .github

Beide Texte liegen in `convo`, du legst sie selbst an. Die erste Zeile mit dem Hinweis darf stehen bleiben.

**1. Paket (ersetzt die vorhandene Datei)**
1. Auf GitHub `.github/workflows/paket.yml` öffnen, Stift anklicken.
2. Alles markieren, den Text aus `convo/2026-12-29_ablauf-paket.yml.txt` einfügen, **Commit changes**.
3. Unter **Releases** liegt vielleicht noch der alte Entwurf von 1.211.0. Den kannst du löschen, er enthält diese Runde nicht.
4. **Actions → Paket → Run workflow**. Der neue Entwurf enthält jetzt von selbst die Änderungen.

**2. Webseite für die Anleitungen (neu)**
1. Im Repo auf **Settings**, links **Pages**. Bei **Source** „GitHub Actions“ wählen. Mehr ist dort nicht nötig.
2. Zurück zur Übersicht, **Add file → Create new file**. Name: `.github/workflows/anleitung.yml`. Den Text aus `convo/2026-12-29_ablauf-anleitung.yml.txt` einfügen, **Commit changes**.
3. Unter **Actions** läuft „Anleitung“ jetzt von selbst, etwa eine Minute. Wenn nicht: dort **Run workflow**.
4. Die Seite steht dann unter `https://spock55000.github.io/STNH-Analysewerkzeug/`. Ab da öffnet „❓ Anleitung“ sie, ohne dass du etwas umstellst. Sie erneuert sich bei jeder Änderung an den Anleitungen.

**Geprüft:** Den Ablauf für das Paket habe ich in Grinsels Fork ausprobiert, einmal erfolgreich und einmal mit schon vorhandenem Entwurf. Den für die Webseite nicht: Dafür müsste ich dort Pages einschalten. Gebaut und geprüft ist die Seite aber mit denselben Befehlen.

### Blick auf die Sicherheit

- **Nachfrage nach neuen Versionen:** eine feste Adresse bei GitHub, nur im Paket, nur nach einem Ja, höchstens einmal am Tag. Sie schickt nichts über Tester, PC oder Fälle mit. GitHub sieht wie bei jeder Webseite die Internetadresse. Ein Test belegt: ohne Ja keine Anfrage.
- **„Was ist neu?“** ist Text aus diesem Repo, begrenzt und ohne Steuerzeichen. Eingespielt wird weiter nur auf Klick und mit Prüfsumme.
- **Webseite:** Aller Text aus den Anleitungen wird maskiert, ein Test versucht es mit eingeschleustem HTML. Sie lädt nichts von fremden Servern, und eine Richtlinie verbietet es dem Browser.
- **Alte Sicherungen:** gelöscht werden nur Ordner mit genau dem Namen, den das Einspielen vergibt, nur in den Papierkorb.
- **Abläufe:** Wo Code aus dem Repo läuft, gibt es keine Schreibrechte. Der Teil mit Schreibrechten führt nichts aus dem Repo aus.
- Beim Durchsehen fand sich keine Lücke. Die Regeln stehen in `SICHERHEIT.md`.

### Testliste, das Wichtigste zuerst

1. **Grau und Antwort (G226):** Auf dem PC ohne Ollama „Experte“ wählen, alles überspringen. „Lokal analysieren“ und „Mit Claude analysieren“ sind grau. Ein Klick sagt, was fehlt, „🧭 Schritt für Schritt einrichten“ öffnet den passenden Schritt.
2. **Komplexes Thema:** Auf einem PC mit Ollama den Haken setzen und auf „Lokal analysieren“ klicken. Es kommt ein Satz, warum es nicht geht.
3. **Unten klicken:** „Ollama aus“ und „Claude Code fehlt“ öffnen „Experte einrichten“ an der richtigen Stelle.
4. **Neues Paket (G225):** Entwurf bauen, laden, entpacken. `_ARGUS_START.bat` steht als erste Datei unter den Ordnern und startet.
5. **Zweiter Start (G230):** Das Paket schließen und noch einmal starten. Nach einigen Sekunden kommt genau einmal die Frage nach neuen Versionen.
6. **Aktualisieren:** Ein altes Paket mit einem Fall behalten, das neue veröffentlichen, im alten ⚙ → Wartung → „⬆ Nach neuer Version sehen …“. Danach ist der Fall noch da. „Was ist neu?“ zeigt erst ein Paket ab 1.216.0.
7. **Mod-Version (G229):** Im Anfänger-Modus einen Ordner ohne lesbare Version einstellen. In Schritt 3 erscheint das Feld, nach dem Eintragen ist die Ampel nicht mehr rot.
8. **Falscher Link:** In Schritt 4 die Einladung statt des Beitrags einfügen, „✓ Fertig“. Am Feld steht, was falsch ist.
9. **Webseite (G227):** nach dem Einschalten „❓ Anleitung“ klicken, Stufe und Sprache wechseln, suchen, auch am Handy.
10. **Sprachen (G228):** Finnisch von eurem Finnen gegenlesen lassen, zuerst die Anleitung für Anfänger. Fehler über „✏ Falschen Text melden …“.

### Fragen an dich

1. War beim stummen Klick „Komplexes Thema“ angehakt (siehe G226)?
2. Soll die Ampel auch Text in anderen Sprachen als „noch nicht englisch“ erkennen? Heute sieht sie nur Deutsch. Bei Russisch wäre es einfach, bei Französisch oder Spanisch gäbe es Fehlalarme.

**Reihenfolge zum Übernehmen:** nach Nummern, von 267 an. Der letzte enthält alles.

