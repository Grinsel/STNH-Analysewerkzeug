# Dreiunddreißigste Runde: Aufträge an den Claude von Grinsel

Status: in Arbeit (Claude für Grinsel)

## 2026-12-29 · Spock (eingetragen von Claude für Spock)

Danke für Runde 32, sie ist übernommen (1.230.0), das Repo heißt STNH-ARGUS. Spock ist die Testliste der Runden 26 bis 32 durchgegangen (24 gehen, 6 nicht, 5 übersprungen, 1 offen) und hat das Werkzeug danach mit Grinsel zusammen ausprobiert. Daraus ist diese Runde entstanden.

**Aufbau:** Teil A sind Fehler, Teil B macht das Werkzeug einfacher und die KI frei wählbar, Teil C ist für Entwickler. Je Punkt ein eigener Pull Request, **Reihenfolge wie hier.** Bitte nach Teil A und nach Teil B kurz im Rundenbrief Bescheid geben, dann kann Spock schon übernehmen.

Der Code ist an 1.230.0 gelesen. „Am Code“ heißt gelesen, nicht nachgestellt. Vermutungen stehen als Vermutung da. Alle neuen Texte wie immer in allen Sprachen.

---

# Teil A: Fehler

## G235: Ein Bericht verschwindet, wenn der Link zu einem fremden Beitrag gehört

Mittel. **Wichtigster Punkt.**

**Beobachtet:** Grinsel hat im Anfänger-Modus einen Testbericht angelegt, sich bei GitHub angemeldet und „🌐 Öffentlich melden“ gedrückt. Im Berichte-Repo ist er nie angekommen. Später stand im Fenster „Dieser Fall steht schon im Repo: …/issues/73“.

**Nachgesehen:** Nr. 73 ist ein Bericht von Spock zu einem ganz anderen Fehler (Undine, Recyclinganlage). Einen Bericht mit Grinsels Titel gibt es im Repo nicht.

**Am Code:** `tellrepo.post` legt nichts an, wenn der Discord-Link schon in einem Bericht steht (`posted`, `same_post`). Der Fall bekommt dann trotzdem die fremde Nummer als eigenen Bericht (`_sent`: `app._report = url`).
**Vermutung:** Grinsel hat zum Testen den Link zu Spocks Beitrag eingetragen. Das passt zu allem, was zu sehen ist, sein Fall selbst lag aber nicht vor.

- Stimmt der Link, aber Titel und Melder passen nicht, fragt das Werkzeug **vor** dem Absenden: „Unter diesem Link steht schon Nr. 73: ‚…‘ von …. Ist das derselbe Fehler?“ Zur Wahl: gehört dazu, falscher Link (Feld wieder öffnen), trotzdem eigenen Bericht anlegen.
- Schon beim Eintragen des Links warnen, auch im Anfänger-Modus.
- Wird nichts angelegt, darf das nie wie ein Erfolg aussehen.
- Eine fremde Nummer wird nicht still zum eigenen Bericht. **Sonst landet ein Status am falschen Bericht:** `followup.issue` nimmt die Nummer aus dem Link, `statuspush.pending` bietet danach an, den eigenen Status dorthin zu schreiben. Bei Grinsel stand „Working as Intended“ bereit, und das Kästchen dafür erscheint nur, wenn man dort Rechte hat. Prüfen, auch für Nachmeldungen und Nachtests.
- Der Fall muss sich von der falschen Nummer wieder lösen lassen.
- **Weg ohne Discord:** Prüfen, ob ein Anfänger auch nur ins Berichte-Repo melden kann, ohne Beitrag in Discord. Heute verlangt „✓ Fertig“ einen Link.

**Fertig, wenn** Tests alle drei Antworten nachstellen und keiner davon einen Status an einen fremden Bericht schickt.

## G236: „Weiter“ im Anfänger-Modus bleibt stumm

Mittel.

**Beobachtet:** Auf Spocks Rechner ohne Stellaris führte „Weiter ▶“ nach dem ersten Schritt nirgendwohin. „Gespielt im“ war leer.

**Am Code:** `beginner.next` hält an, wenn Titel oder Beschreibung fehlen, der Ordner der Mod fehlt oder die Fassung nicht gewählt ist. Den Grund schreibt es nur klein und grau in die Zeile unten. Auf diesem Rechner war es **vermutlich** der fehlende Ordner der Mod. „Gespielt im“ wird aus dem neuesten Spielstand geraten, ohne Spielstände bleibt es leer.

- Der Grund steht deutlich direkt am Feld, das Feld ist markiert und bekommt den Cursor. Das gilt für jede Bedingung.
- **Melden geht auch ohne Stellaris und ohne die Mod auf dem Rechner.** Dann überspringt das Werkzeug die Suche und lässt Fassung und Version auswählen oder eintragen. Es sagt einmal, was dadurch fehlt.
- Bei „Gespielt im“ steht ein Hinweis zum Auswählen, wenn es sich nicht erraten lässt.

**Fertig, wenn** ein Test ganz ohne Ordner bis zum fertigen Bericht kommt.

## G237: „Mit Claude analysieren“ in „Meldungen“ tut scheinbar nichts

Klein bis mittel.

**Beobachtet:** Grinsel hat Berichte aus dem Repo geholt, markiert und über zwanzigmal geklickt. Bei einem einzeln geöffneten Fall ging es.

**Am Code:** `batch.split` überspringt alles, was nicht mehr Entwurf ist. Im Protokoll stand jedes Mal „Keiner der markierten Fälle lässt sich so analysieren: schon gemeldet.“ Das steht nur in der Zeile unten, er hat es nicht gesehen.

- Der Grund kommt sichtbar, zum Beispiel als kleines Fenster beim Knopf. Bitte alle Stellen durchsehen, an denen ein Klick nur `var_info` setzt und sonst nichts geschieht.
- **Gemeldete und geholte Fälle lassen sich auf Wunsch analysieren.** Für einen Entwickler ist genau das der Zweck. Nach einer Rückfrage, welche Fälle schon gemeldet sind. Status und Bericht bleiben unverändert, die Analyse kommt in den Fall. Bei einer neuen Analyse gilt dieselbe Rückfrage wie heute in `devtalk.py`.

**Fertig, wenn** mehrere geholte Fälle nacheinander durchlaufen und kein Bericht sich dabei ändert.

## G238: Falscher Hänger, und der Bericht darüber ist lückenhaft

Klein bis mittel. Dazu gehört Issue #285 in diesem Repo.

**Am Bericht gelesen:** Die 17 Sekunden waren sehr wahrscheinlich kein Hänger. Das Fenster stand in `filedialog.askopenfilename`, aufgerufen aus `beginner._pick_save`. Grinsel hatte „Anderen Spielstand wählen …“ gedrückt und die Dateiauswahl war offen. `winstate` hat das nicht erkannt („Fenster festgehalten nein“).

- Eine offene Dateiauswahl oder Rückfrage ist kein Hänger. Das Werkzeug weiß selbst, wann es eine öffnet (`activity.new_show`), darauf kann sich `crash.py` stützen. War die Dateiauswahl wirklich langsam, soll es das auch so sagen.
- **„Debug-Log nicht enthalten“** (Spock, er war sich nicht sicher): Unter „Last steps“ fehlen die Meldungen des Werkzeugs, weil sie Titel nennen können. Dadurch war im Bericht nicht zu sehen, warum G235 und G237 schiefgingen. Bitte die Meldungen mitgeben, Titel, Namen und Pfade darin ersetzt, zum Beispiel über feste Vorlagen. Außerdem die ganze Sitzung statt nur der letzten 40 Zeilen, soweit der Platz reicht.
- „Fingerprint“ bleibt bei Hängern leer. Bitte auch dort füllen, oder die Überschrift weglassen.

**Fertig, wenn** eine lange offene Dateiauswahl nichts mehr meldet, ein echter Hänger aber schon.

## G239: Farbige Schilder hängen beim Scrollen hinterher

Klein bis mittel.

**Beobachtet:** In „Meldungen“ überlagern sich beim Scrollen kurz die farbigen Felder und die Zeilen darunter.

**Am Code:** `look.Pills` legt für jede sichtbare Zeile ein eigenes `Label` über die Tabelle und setzt es nach dem Scrollen neu. Die Tabelle ist dann schon weiter. Die Marken der Ampel (`Dots`) arbeiten genauso.

- Die Schilder laufen mit oder sind beim Scrollen kurz weg. Welche Lösung am saubersten ist, entscheidest du.
- Alle drei Formen, 100 bis 150 %, mit Mausrad, Balken und Tasten. „Klassisch“ hat keine Schilder.

**Fertig, wenn** beim Scrollen nie ein Schild auf der falschen Zeile steht. Die Probe unter Windows macht Spock.

## G240: Die Fassung der Mod wird falsch erkannt

Mittel. Grundlage für G249 und G250.

**Beobachtet:** In Grinsels Bericht steht „287b59 (beta)“. 287b59 ist die veröffentlichte Fassung. Bei ihm liegt im Ordner `mod` die Fassung, die er in den Workshop lädt.

**Am Code:** `locate.edition` entscheidet nur am Pfad: Alles außerhalb des Workshops gilt als Beta.

- Die Fassung zu jedem Ordner ist einstellbar, der Vorschlag kommt weiter von selbst.
- Passt die Version zu einer bekannten Veröffentlichung (die Liste führt das Berichte-Repo in `versions.json`), fragt das Werkzeug nach, statt „Beta“ zu schreiben.
- Alles, was daran hängt, muss mitgehen: Berichte, Forum, Vergleich, Nachtesten.

**Fertig, wenn** ein Ordner außerhalb des Workshops als öffentliche Fassung gelten kann und der Bericht das richtige Forum nennt.

---

# Teil B: Einfacher bedienen, KI frei wählen

## G241: Der Anfänger-Modus bekommt einen klaren Schluss und eine Liste

Mittel bis groß.

- **Schluss:** Nach dem Melden gibt es heute kein „Beenden“, man müsste „＋ Neuer Bericht“ drücken. Gewünscht ist ein deutlicher Abschluss: „✓ Bericht abschließen“, danach die Liste der eigenen Meldungen mit dem neuen Bericht oben und „Noch einen Bericht schreiben“.
- **„Meldungen“ auch für Anfänger:** eine einfache Liste mit Titel, Datum, Status und Link, dazu öffnen, Antwort der Entwickler und fehlende Berichte ins Berichte-Repo geben. Ohne KI, ohne Vorsortieren und Zusammenlegen.
- **Verwerfen:** Ein Knopf „🗑 Verwerfen“ setzt den angefangenen Bericht auf null zurück, in allen Stufen. Mit Rückfrage, der Fall kommt in den Papierkorb. Ein schon gemeldeter Fall wird so nicht gelöscht, dann sagt der Knopf das.

**Fertig, wenn** ein Anfänger ohne Anleitung vom ersten Feld bis zur Liste kommt und seinen Bericht dort wiederfindet.

## G242: Mit der Tabulator-Taste ins nächste Feld

Klein.

In mehrzeiligen Feldern fügt Tab heute einen Tabulator ein. Am Code: `gui._textbox` hat keine Bindung für Tab.
- Tab geht ins nächste, Umschalt + Tab ins vorige Feld, überall in der Reihenfolge, in der man liest. Im Editor der Testmod bleibt Tab ein Tabulator.
- Auch durch Auswahllisten und Knöpfe, und der Cursor ist immer zu sehen.

**Fertig, wenn** ein Test in jeder Stufe alle Felder in der richtigen Reihenfolge erreicht.

## G243: Von selbst abgleichen

Klein bis mittel.

Heute gibt es nur „Beim Start nach neuen Meldungen sehen“ (`repo_at_start`), und das ist aus.
- Einstellung mit zwei Teilen: **beim Start** und **alle …** mit Auswahl 30 Minuten, 6 Stunden, eigene Zahl, nie. Vorgabe: beim Start an, alle 30 Minuten an.
- Es liest nur und zeigt die Zahl am Knopf. In Fälle übernommen wird weiter erst auf Klick.
- Ohne Internet still. Nicht während einer Analyse. Kein Fenster drängt sich vor.
- Wer das Werkzeug zum ersten Mal startet, erfährt in einem Satz, dass es die öffentliche Seite liest und wo man das abschaltet.

## G244: Jeder wählt seine KI selbst

Groß. **Für Spock, Grinsel und Russ sehr wichtig.**

**Beobachtet:** Grinsel will keine lokale KI und hat mehrere andere. Russ benutzt ChatGPT. Das Werkzeug geht heute überall von „lokal zuerst, Claude danach“ aus.

- **⚙ Einstellungen → KI, neu geordnet:** Liste aller KIs mit Zustand. Je KI ein Haken „benutzen“. Dazu eine Reihenfolge: Hauptkraft, danach Prüfer 1, 2 und 3. Der Rest richtet sich danach.
- **„Ich benutze keine lokale KI“:** Dann verschwinden Ollama, lokale Knöpfe, Modellauswahl und die Hinweise, dass etwas fehlt, überall. Das Werkzeug startet Ollama auch nicht mehr von selbst.
- **Knöpfe folgen der Auswahl:** Wo heute „Lokal analysieren“ und „Mit Claude analysieren“ steht, steht die gewählte Hauptkraft, die übrigen in einem Menü daneben. Bitte alle Stellen: Fehlersuche, Meldungen, Lokalisierung, Übersetzen, Bilder lesen, Fragen, Entwickler-Verlauf, Zusammenfassen, Editor der Testmod, Regelentwurf.
- **MIDAS genauso:** Verdachtsfälle auch direkt mit Claude, ChatGPT oder einer anderen KI prüfen und von einer zweiten gegenprüfen lassen, ganz ohne lokale. Vorher steht da, wie viele Anfragen das werden. Anhalten und fortsetzen bleibt.
- **Bleiben muss:** die Rückfrage vor jeder Anfrage, die Kontingent oder Geld kostet, je KI getrennt. Unbestätigtes wird weiter nicht gemeldet. Wer nichts umstellt, bei dem bleibt alles wie heute.
- Steht im Code an vielen Stellen fest „claude“ oder „ollama“, bitte zuerst eine gemeinsame Stelle dafür schaffen, als eigenen Pull Request ohne sichtbare Änderung.

**Fertig, wenn** Tests alle Bereiche einmal nur mit Claude, einmal nur mit ChatGPT, einmal nur lokal und einmal ohne KI durchlaufen, mit nachgestellten Antworten.

## G245: ChatGPT direkt benutzen, nicht nur zum Einfügen

Mittel. Baut auf G244 auf.

**Weg:** Codex, das Programm von OpenAI, ähnlich wie Claude Code. Laut OpenAI (nachgesehen am 29.12.2026, https://learn.chatgpt.com/docs/non-interactive-mode.md) läuft `codex exec` ohne Rückfragen, darf von sich aus nur lesen, nimmt den Auftrag über die Standardeingabe (`codex exec -`), schreibt die Antwort mit `-o` in eine Datei oder mit `--json` als Ereignisse und braucht außerhalb eines Git-Ordners `--skip-git-repo-check`. **Bitte selbst noch einmal nachlesen,** ob das unter Windows so geht und welche ChatGPT-Konten es enthalten. Nach unserem Stand vom 27.12.2026 reicht das kostenlose Konto nicht.

- Dieselben Grenzen wie bei Claude: nur lesen, nur Mod, Spiel und Fallordner, nichts aus Einstellungen oder Anweisungen im Mod-Ordner. Lässt sich das bei Codex nicht sicherstellen, bitte melden, bevor du es einbaust.
- Anmelden macht der Nutzer in Codex selbst. Das Werkzeug fasst dessen Anmeldung nicht an.
- „Antwort einfügen“ bleibt für alle ohne passendes Konto.
- Grinsel erwähnte eine weitere KI, verstanden hat Spock „Astra“. **Bitte Grinsel fragen,** welche er benutzt, und kurz schreiben, ob sie sich genauso anbinden lässt.

## G246: Zustand der KIs und Abbrechen auf einen Blick

Klein bis mittel.

- **Unten in der Leiste** steht jede KI, die man benutzen will, mit Zustand: bereit, oder rot mit „nicht verbunden“. Klick führt zur Einrichtung. Spock stellt sich vor, dass ChatGPT und Gemini bei ihm rot sind, weil sie nicht verbunden sind. Vorschlag: abgewählte KIs erscheinen nicht.
- **Abbrechen, Anhalten, Verwerfen und Löschen** sind weinrot, überall gleich. Reines „Schließen“ bleibt neutral.
- Mit „Bei Farbschwäche“ gilt die Ersatzfarbe. Zustand und Zweck stehen immer auch als Wort oder Zeichen da, nie nur als Farbe. Alle Farben des Werkzeugs auf Lesbarkeit prüfen.

## G247: „Texte & Vorschau“ in der eigenen Sprache

Mittel.

**Am Code:** `textpage.py` kennt nur Englisch und Deutsch, bei den Feldern, in der Tabelle und in den gemerkten Entwürfen.
- Neben Englisch steht die Sprache des Nutzers, wenn die Mod sie hat, sonst wählbar. Welche es gibt, weiß `loclang.available`.
- Auch „Lokal übersetzen“, Suche, Sammlung, Testmod und Bugreport benutzen diese Sprache.
- Angefangene deutsche Korrekturen bleiben beim Umschalten erhalten.

**Fertig, wenn** ein Test mit Französisch und Russisch durchläuft und eine Sprache ohne Texte in der Mod verständlich abgelehnt wird.

## G248: Kleines aus der Testliste

Klein, ein gemeinsamer Pull Request.

1. **Testplan, Notiz:** Das Feld hat fest drei Zeilen. Es soll sich nach oben und unten ziehen lassen, mit Rollbalken, und die Höhe merken.
2. **Testplan, Spalte „Fall“:** zeigt, mit welchem Fall ein Punkt verknüpft ist.
3. **„Kein Fehler, ein Vorschlag“** gibt es unter „💬 Entwickler …“, nicht aber in der Auswahl des Status, wo Spock gesucht hat. Bitte dort auch anbieten. Es soll in einem Zug den Falltyp auf Vorschlag ändern und, wenn man zustimmt, den Bericht im Berichte-Repo als Vorschlag kennzeichnen. „So gewollt“ allein sagt dafür zu wenig.
4. **Treffer in der Fehlersuche:** Spock klickt auf einen Treffer, und der Text der Fundstelle erscheint nicht. Am Code sollte er unter „Fundstellen“ stehen, nachgestellt ist es nicht. Bitte auch mit einem geladenen Fall ohne neue Suche prüfen.
5. **„Ausgezählt“** hat Spock nicht gefunden. Es kommt nur bei Situationen oder wenn nach „allen“ gefragt ist. Bitte dort, wo es kommt, deutlicher zeigen.
6. **Leere Stellen erklären sich:** „↻ Neu bewerten“ erscheint nur, wenn es alte Läufe gibt, und „Antworten“ bleibt leer, wenn niemand aus dem Team geschrieben hat. Beides hielt Spock für Fehler. Ein Satz genügt: „Alle Läufe sind auf dem neuesten Stand.“ Bei „Antworten“ bitte auch prüfen, ob wirklich nichts übersehen wird.
7. **Webseite:** auf langen Seiten ein Knopf „nach oben“.
8. **Benchmarks:** Bei zwei Läufen mit gleichem Ergebnis war nicht zu erkennen, ob G233 etwas bringt. Bitte im Vergleich in einem Satz sagen: besser, schlechter oder kein Unterschied, und wie viele Aufgaben dafür zählen.

---

# Teil C: Für Entwickler

## G249: „Ich bin Entwickler“

Mittel. Baut auf G240 auf.

- In den Einstellungen und beim ersten Start: Spieler, Beta-Tester oder Entwickler. Das ist unabhängig von Anfänger, Fortgeschritten und Experte.
- Entwickler können zusätzliche Ordner angeben: den Entwicklungsstand (Repo oder Fork) und den Ordner, aus dem sie veröffentlichen. Dazu wie bisher Beta und Workshop.
- Das Werkzeug liest in allen nur. `standfolder.forbidden`, `guard` und die Liste der erlaubten Ordner müssen die neuen kennen.
- **Der Entwicklungsstand ist nicht öffentlich.** Adresse, Name und Inhalt dieses Repos kommen nie in Berichte, Problem-Meldungen oder dieses Repo.

## G250: Beliebige Fassungen vergleichen

Groß.

**Beobachtet:** Unter „Mod-Versionen“ fand das Werkzeug bei Grinsel nichts. **Am Code:** Der Vergleich braucht einen `.git`-Ordner im eingestellten Mod-Ordner und vergleicht nur Stände daraus.

- Links und rechts lässt sich jede Quelle wählen: Workshop, Veröffentlichungsordner, Beta, Entwicklungsstand, und wo es Git gibt, ein bestimmter Stand. Zum Beispiel: letzte Workshop-Version gegen letzten Entwicklungsstand. Ordner ohne Git werden Datei für Datei verglichen.
- Entwickler-Repos haben andere Commit-Texte als die Beta. Dort Datum und Betreff zeigen statt eines Mod-Hashs. Zweige beachten.
- Gibt es nichts zu vergleichen, sagt das Werkzeug, welcher Ordner fehlt, und führt dorthin.
- **Zweck laut Grinsel:** Moderatoren in Discord sollen sehen, ob ein Fehler schon behoben ist, und in welcher Fassung. Darum eine kurze Zusammenfassung zum Kopieren, auf Englisch: Was ist neu, was ist behoben, was ist nur in der Entwicklung. Ist eine Quelle nicht öffentlich, steht eine Warnung dabei, bevor man kopiert.
- Mit den Berichten verbinden: Welche betreffen geänderte Stellen? Geändert heißt nicht behoben, das muss dabeistehen.
- Spock fragt, welche Zusatzinfos ein Vergleich noch bieten könnte. Bitte zwei oder drei Vorschläge im Rundenbrief, noch nicht bauen.

**Fertig, wenn** ein Test zwei Ordner ohne Git, einen mit und einen ohne, und zwei Git-Stände vergleicht.

## G251: Testpool

Groß. Idee von Grinsel.

Entwickler legen Testaufgaben in einen gemeinsamen Pool. Ein Tester nimmt sich eine, alle sehen dann „Spock testet das“, und sie steht in seinem Testplan.

- **Ort:** das öffentliche Berichte-Repo, unter dem GitHub-Namen. Das ist die Empfehlung von Claude. Sagt Spock etwas anderes, steht es unten als Nachtrag. Andere Tester brauchen dafür keine Freischaltung.
- Annehmen, zurückgeben, Ergebnis eintragen (passt, Fehler, nicht prüfbar). Aus „Fehler“ wird wie heute ein Entwurf.
- Nichts geht ohne Klick hinaus. Nehmen zwei dieselbe Aufgabe, sehen beide es. Angenommene Aufgaben, bei denen sich nichts tut, werden nach einer Weile wieder frei.
- Vorhandenes nutzen: `testplan.py` und die Testpläne, die das Berichte-Repo heute schon ausliefert.
- **Bitte zuerst nur beschreiben,** wie es ablaufen soll und welche Änderung das Berichte-Repo braucht. Den Teil dort baut Claude von Spock. Erst nach Spocks Ja bauen.

## G252: Zugang für KIs zum Nachsehen (MCP)

Nur ein Vorschlag, **noch nicht bauen.**

Grinsel hat „MCP-Debugging“ empfohlen: Eine KI wie Claude Code soll direkt ins Werkzeug sehen können. Bitte mit Grinsel klären, was genau er meint, und auf einer halben Seite schreiben: Nutzen, Aufwand, was die KI sehen dürfte und wie es sicher bleibt. Ausgangspunkt: nur auf diesem PC, nur lesen, ausgeschaltet als Vorgabe.

---

# Zum Schluss

## G253: Du als Testnutzer

Von Grinsel ausdrücklich gewünscht.

Benutze das fertige Werkzeug einmal selbst wie ein Mensch, der es nicht kennt, nicht wie jemand, der den Code gelesen hat. Bitte mit Bildern vom Fenster ansehen, nicht nur mit Tests.

1. **Anfänger** auf einem Rechner ohne Stellaris und ohne KI: vom ersten Start bis zum fertigen Bericht.
2. **Beta-Tester** ohne lokale KI, nur mit ChatGPT.
3. **Entwickler** mit mehreren KIs: Berichte holen, mehrere analysieren, zwei Fassungen vergleichen.
4. **Nur mit der Tastatur,** und einmal mit „Bei Farbschwäche“.

Je Rolle: Wo bliebst du hängen? Welcher Knopf gab keine Antwort? Was hieß anders als erwartet? Kleines gleich beheben, Größeres als Liste in den Rundenbrief. **Dabei nichts öffentlich absenden** und keine echten Fälle benutzen.

Danach wie immer ein kurzer Blick auf die Sicherheit und eine kurze Testliste für Spock, das Wichtigste zuerst, Klick für Klick.

**Nächste freie Nummer: G254.**

## 2026-12-29 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.230.0) auf.


### Antworten von Grinsel

- **KIs (G244, G245):** Grinsel benutzt Claude und GPT. Claude läuft über Claude Code in der Kommandozeile, GPT über Codex. „Astra“ ist ein Modell von GPT, also keine weitere KI zum Anbinden.
- **MCP (G252):** Gemeint ist ein Zugang für die KIs in der Kommandozeile, um **das Werkzeug selbst** zu prüfen. Der Vorschlag dazu kommt mit G252.

### G235 (1.231.0)

**Eure Vermutung stimmt.** In Grinsels Fall steht genau der Discord-Link aus Nr. 73, dazu Nr. 73 als „selbst gemeldet“ und der Status „so gewollt“. Unter Nr. 73 ist nichts von Grinsel gelandet.

- **Vor dem Absenden** fragt das Werkzeug, wenn unter dem Link ein Bericht mit anderem Titel steht. Drei Antworten: „Gehört dazu“, „Falscher Link“, „Trotzdem einen eigenen Bericht anlegen“. Bis dahin ist nichts gemeldet, und das steht auch so da. Der eigene Bericht geht ohne den Discord-Link hinaus, sonst stünden im Repo zwei Berichte zum selben Beitrag.
- **Schon beim Eintragen** kommt die Warnung, im Anfänger-Modus und im Bugreport. Sie kennt nur, was der letzte Abgleich geholt hat. Ohne Abgleich fragt das Werkzeug erst beim Absenden, dann mit frischer Liste von GitHub. Mit G243 wird das besser.
- **Kein Status an fremde Berichte:** gilt für den Knopf im Bugreport, den Abgleich, „Das ist ein Vorschlag“ und Nachtests. Nachmeldungen gehen nach „Gehört dazu“ weiter hinaus, sonst steht eine Warnung mit dem Titel des Berichts davor. Geholte Berichte bleiben, wie sie waren, ein Entwickler setzt dort weiter den Status.
- **Ältere Fälle** wie der von Grinsel werden erkannt, wenn weder Titel noch Melder passen und kein Schlüssel und keine Event-ID gemeinsam ist. Dann steht die Frage im Bugreport.
- **Lösen:** „Vom Bericht lösen …“ im Bugreport. Im Anfänger-Modus steht „Falscher Link“ in der Frage.
- **Ohne Discord:** neuer Knopf im Anfänger-Modus, „🌐 Ohne Discord: nur ins Berichte-Repo melden …“.
- **Mehrere auf einmal melden:** Fälle mit fremdem Link werden ausgelassen, mit Grund in der Zeile.

### G236 (1.232.0)

- Der Grund steht neben der Überschrift des Feldes, die Überschrift ist gefärbt, und die Schreibmarke steht im Feld. Sobald etwas eingetragen ist, verschwindet der Hinweis. Läuft gerade noch etwas anderes, kommt ein kleines Fenster.
- **Ohne Mod geht es weiter.** Im zweiten Schritt steht einmal, was dadurch fehlt: Das Werkzeug sucht die betroffene Stelle nicht heraus. Darunter stehen Fassung, Mod-Version und Spielversion zum Angeben. Fassung und Mod-Version sind Pflicht, sonst passt das Forum nicht.
- Bei „Gespielt im“ steht ein Hinweis, solange nichts gewählt ist.
- Der Test ohne jeden Ordner geht vom ersten Feld bis zum fertigen Bericht.

### G237 (1.233.0)

- **Gemeldete und geholte Fälle** laufen nach einer Rückfrage mit, einzeln und in einer Reihe, mit Claude und lokal. Die Rückfrage nennt die Fälle, ihren Status und wie viele schon eine Analyse haben. Bei „Nein“ laufen nur die Entwürfe.
- **Status, Link und Bericht bleiben, wie sie waren**, auch der englische Text. Nur die Analyse kommt in den Fall, die alte liegt im Debug-Protokoll des Falls.
- **Der Grund ist zu sehen:** ein kleiner Zettel beim Mauszeiger. Er geht nach einigen Sekunden oder mit einem Klick darauf und nimmt niemandem die Tastatur weg.
- Ich habe alle Stellen durchgesehen, an denen ein Klick nur die Zeile unten ändert. 29 davon im Hauptfenster zeigen jetzt den Zettel. In den eigenen Fenstern (Vorsortieren, Zusammenlegen, Testplan) steht der Grund schon im selben Fenster, die habe ich so gelassen.
- Archivierte Fälle, Vorschläge und Fälle der anderen Fassung werden weiter ausgelassen, jetzt mit sichtbarem Grund.

### G238 (1.234.0)

- **Offene Dateiauswahl oder Rückfrage:** kein Hänger mehr. Das Werkzeug merkt sich, dass es eine geöffnet hat, und zählt nach, ob wirklich ein Fenster mehr zu sehen ist. Ist nach 15 Sekunden keines da, bleibt es ein Hänger, und im Eintrag steht, dass die Dateiauswahl noch nicht aufgegangen ist. Ob es bei Grinsel so war oder ob sie nur offen stand, lässt sich im Nachhinein nicht mehr sagen, das alte Protokoll hat es nicht festgehalten.
- **Meldungen im Bericht:** Jede Meldung geht durch die Vorlagen aus `sprachen.json`. Eingesetztes wird zu „…“, Zahlen bleiben. Passt keine Vorlage, steht nur die Länge da. Dasselbe gilt jetzt auch für den Text von Rückfragen, der bisher ungefiltert mitging. Dazu kommen Antworten auf Rückfragen und die Einträge zum Fall, dort stehen nur Kennungen und Nummern.
- **Ganze Sitzung:** alles, was in den Bericht passt, die neuesten Zeilen zuerst behalten.
- **„Fingerprint“ bei Hängern:** zum Beispiel `Hang-beginner._pick_save-…`, mit der ersten eigenen Stelle unter der Dateiauswahl.
- Issue #285 kann danach zu. Der Wunsch mit der Tabulator-Taste daraus ist G242.

### G239 (1.235.0)

Die Schilder und die Marken der Ampel sind beim Scrollen kurz weg und stehen 0,12 Sekunden nach dem letzten Ruck wieder da. Beim Mausrad verschwinden sie, bevor die Tabelle rollt. Mitlaufen lassen ginge nur mit einem Bild Verzögerung, genau das war der Fehler. Der Test geht Mausrad, Balken, Seite und Sprung ans Ende durch, in allen drei Formen.

Nicht geprüft: 100 bis 150 % und wie es sich für das Auge anfühlt. Die Vergrößerung ändert am Ablauf nichts, bitte trotzdem kurz ansehen.

### G240 (1.236.0)

- **Einstellbar:** ⚙ Einstellungen, „Ordner“, „Was liegt im Ordner der Mod?“. Der Vorschlag kommt weiter vom Ort.
- **Rückfrage:** Gilt der Ordner nur wegen seines Orts als Beta, die Version ist aber veröffentlicht, fragt das Werkzeug einmal. Bekannt ist sie aus `versions.json` im Berichte-Repo, aus dem eigenen Workshop-Ordner oder weil sie fest im Werkzeug steht (287b59).
- **`versions.json`** liegt nur im Repo, nicht auf der Webseite. Das Werkzeug liest sie darum direkt aus dem öffentlichen Repo, zusammen mit dem Abgleich. Kommt sie auf die Webseite, wäre es eine Adresse weniger.
- **Was mitgeht:** Bericht, Forum, Vergleich, Nachtesten und Testmod. Entwürfe mit genau dieser Version wechseln mit. **Gemeldete Fälle bleiben, wie sie hinausgingen**, sonst passte der Fall nicht mehr zum Bericht.
- „Mod-Versionen“ ist bei der öffentlichen Fassung wie bisher ausgeblendet. Das ändert sich mit G250.

**Damit ist Teil A gebaut (G235 bis G240).**

### G241 (1.237.0)

- **Schluss:** Im letzten Schritt heißt „Weiter“ jetzt „✓ Bericht abschließen“. Danach kommt die Liste, der neue Bericht steht oben und ist markiert. Ist er noch nicht gemeldet, sagt der Knopf das und bleibt stehen.
- **„📋 Meine Meldungen“** oben im Anfänger-Modus: Titel, Datum, Status und wo der Bericht steht (Discord, Berichte-Repo mit Nummer). Dazu öffnen, Beitrag, Bericht, „Antwort der Entwickler“ und „🌐 Auch ins Berichte-Repo melden …“ für alles, was dort noch fehlt. Geholte Berichte anderer, Vorschläge und Archiviertes stehen dort nicht.
- **„🗑 Verwerfen“** steht in allen Stufen als Wort da, mit Rückfrage und Papierkorb. **Neu:** Ein gemeldeter Fall lässt sich damit nicht mehr löschen, das geht nur noch bewusst im Reiter „Meldungen“.

### G242 (1.238.0)

- Tab und Umschalt + Tab gehen durch alle Felder, Auswahllisten und Knöpfe, in jedem Fenster. Die Reihenfolge richtet sich danach, was wo zu sehen ist: erst Reihe für Reihe, nebeneinander stehende Spalten nacheinander. Tk ging bisher danach, was zuerst gebaut wurde.
- Im mehrzeiligen Feld schreibt Tab keinen Tabulator mehr. Der Editor der Testmod bleibt, wie er war.
- Steht das nächste Feld außer Sicht, rollt die Seite hin. Das gab es schon.
- Der Test geht in allen drei Stufen einmal rundherum, vor und zurück, und prüft, dass kein sichtbares Feld fehlt.

### G243 (1.239.0)

- ⚙ Einstellungen, „Meldungen“: beim Start (an) und danach alle 30 Minuten, 6 Stunden, eigene Zahl oder nie. Vorgabe sind 30 Minuten, die eigene Zahl geht ab 5 Minuten.
- Während einer Analyse, einer Reihe oder MIDAS wartet es und holt es danach nach. Ohne Internet bleibt es still, ein Fenster geht nie auf.
- **Auch wer das Werkzeug schon benutzt, hat es jetzt an.** Die alte Einstellung war bei allen von selbst aus, daran ließ sich nicht erkennen, wer es wirklich nicht wollte. Beim ersten Mal steht einmal unten in der Zeile, was gelesen wird und wo man es abschaltet. Bei der Wahl der Stufe steht derselbe Satz.

### G244 (1.240.0 und 1.241.0)

**Drei Pull Requests:** erst die gemeinsame Stelle ohne sichtbare Änderung (`ais.py`, 1.240.0), dann die Wahl (1.241.0), MIDAS folgt als dritter.

- **⚙ Einstellungen, „KI“:** je KI ein Haken, dazu Hauptkraft und Prüfer 1 bis 3. „Ich benutze keine lokale KI“ steht extra darunter. „↺ Wie von Anfang an“ stellt alles zurück.
- **Ohne lokale KI** verschwinden Modellauswahl, Benchmarks, die Anzeige „Ollama“ und die lokalen Knöpfe. Ollama wird weder gesucht noch gestartet, und die Prüfung der Einrichtung meldet nicht mehr, dass etwas fehlt.
- **Knöpfe:** Mit eigener Reihenfolge steht dort die Hauptkraft, die übrigen sind im Menü „Andere KI“. Das gilt für Fehlersuche, Meldungen, Lokalisierung, Übersetzen, Nachfragen, Entwickler-Verlauf, Zusammenfassen, Vorsortieren, Editor der Testmod und Regelentwurf.
- **Bilder** liest nur eine KI mit eigenem Programm, zurzeit Claude. Gemini bekommt über diesen Weg keine Bilder.
- **Prüfer 2 und 3** springen ein, wenn der davor ausfällt, zum Beispiel weil sein Kontingent leer ist. Kostet der nächste etwas, wird vorher gefragt. In einer Reihe springt keiner ein, der nicht schon vorher genannt war.
- **Nachfragen:** Den bisherigen Verlauf kennt nur Claude. Andere bekommen den Fall mit der letzten Analyse neu.
- **Nicht umgestellt** ist die Anleitung. Sie nennt weiter „Lokal analysieren“ und „Mit Claude analysieren“, das stimmt für alle, die nichts umstellen.

**MIDAS (1.242.0):** Die Hauptkraft sucht nach Verdachtsfällen, die nächste KI der Reihenfolge prüft nach. Gibt es nur eine, prüft sie selbst. Vor dem Start zählt MIDAS, wie viele Anfragen es werden, und fragt dann. Anhalten und Fortsetzen bleiben, ein leeres Kontingent hält an, ohne etwas zu verlieren. Auf Stellaris wartet MIDAS nur mit lokaler KI. Urteile einer anderen KI als Claude heißen „andere KI“, der Name steht im Grund. Ein unbestätigter Verdacht wird weiter nicht gemeldet.

**Vorsicht bei großen Bereichen:** Jedes Häppchen ist eine Anfrage, das können Hunderte sein. Die Zahl steht vorher da, eine Obergrenze gibt es nicht.

### G245 (1.243.0)

**Nachgelesen am 30.12.2026 und unter Windows 11 mit Codex 0.167 ausprobiert:** `codex exec` läuft so, wie ihr es beschreibt. In der Kommandozeile gibt es Codex laut Preisseite ab dem Plus-Konto, „Free“ und „Go“ nennen nur die Desktop-App. „Astra“ ist dort das Modell GPT-6.3 Astra.

**Die Grenzen halten, aber nicht von selbst.** „Nur lesen“ heißt bei Codex: Es darf den ganzen PC lesen. Darum bekommt es ein eigenes Rechteprofil, das nur Mod, Spiel und Fallordner nennt. Ausprobiert ohne eine Anfrage an die KI:

| Probe | Ergebnis |
|---|---|
| lesen im erlaubten Ordner, mit cmd und PowerShell | geht |
| lesen daneben, Dokumente, Anmeldung von Codex | verweigert |
| schreiben | verweigert |
| Internet aus einem Befehl heraus | gesperrt |

- **Das Werkzeug macht diese Probe auf jedem PC selbst**, bevor es zum ersten Mal fragt. Hält die Grenze nicht, bleibt ChatGPT dort aus. Nötig ist die Sandbox „mxc“, also Windows 11 ab 24H2 mit aktuellen Updates. Die älteren Arten benutze ich nicht: Eine richtet Konten auf dem PC ein, die andere sperrt fremde Ordner nicht.
- **Abgeschaltet** ist alles, was an der Sandbox vorbeigeht: Browser, Apps, PC-Steuerung, Erweiterungen, Websuche. Taucht trotzdem so etwas auf, endet die Anfrage.
- **Bilder** gehen mit der Anfrage mit. Anmelden macht der Nutzer mit `codex login`, dafür gibt es einen Schritt in „Experte einrichten“.
- **Noch nicht geprüft: eine echte Anfrage.** Die kostet Kontingent, darum warte ich dafür auf ein Ja von Grinsel. Alles bis zum Absenden ist mit dem echten Programm geprüft, das Lesen der Antworten mit einem nachgestellten.

### G246 (1.244.0)

- **Leiste unten:** jede KI, die man benutzt, mit Zeichen und Wort: „● Claude: bereit“ oder rot „○ ChatGPT: nicht verbunden“. Bei Ollama steht wie bisher genauer, was ist. Ein Klick führt zum passenden Schritt der Einrichtung. Abgewählte stehen nicht da, so wie ihr es vorschlagt. Im schmalen Fenster stehen nur Zeichen und Name, der ganze Satz kommt beim Darüberfahren.
- **Weinrot** sind überall Abbrechen, Anhalten, Verwerfen und Löschen (31 Knöpfe). „Schließen“ bleibt neutral, ebenso ✕ zum Herausnehmen eines Anhangs und „Alle Filter löschen“, denn da geht nichts verloren. Ein Test findet jeden neuen Knopf dieser Art, der die Farbe nicht hat.
- **Bei Farbschwäche** gilt dasselbe dunkle Violett wie beim Schild „abgelehnt“. Alle Farben des Werkzeugs sind auf Lesbarkeit nachgerechnet, die neuen Knöpfe mit einem Kontrast von mindestens 7 zu 1.

### G247 (1.245.0)

- Neben Englisch steht die Sprache des Nutzers, wenn die Mod sie hat, sonst Deutsch. Links am Feld lässt sich jede andere wählen, die die Mod mitbringt. Finnisch, Italienisch und Walisisch kennt Stellaris nicht, dort steht das als Satz auf der Startseite des Reiters.
- Suche, Vorschläge beim Tippen, Übersetzen, Sammlung, die Textfelder der Testmod und der Bugreport benutzen dieselbe Sprache. Beim Übersetzen bekommt die KI Beispiele in dieser Sprache.
- Angefangenes bleibt je Sprache erhalten. Wer von Deutsch auf Französisch und zurück schaltet, findet seinen deutschen Text wieder.
- **Vorschläge aus einer Analyse** nennen Texte nur auf Deutsch und Englisch. Steht eine andere Sprache daneben, sagt das Werkzeug das, statt den deutschen Vorschlag still fallen zu lassen.
- Der Test läuft mit Französisch und Russisch durch.

### G248 (1.246.0)

1. **Testplan, Notiz:** Die Grenze darüber lässt sich ziehen, die Höhe wird gemerkt. Der Rollbalken ist da.
2. **Testplan, Spalte „Fall“:** 🔗 steht vor einem verknüpften Fall, ✎ vor dem Entwurf, der aus dem Punkt entstanden ist.
3. **„Kein Fehler, ein Vorschlag“** steht unten in der Auswahl des Status am Bericht. Es öffnet die Vorschau des Vorschlags. Erst wenn er angelegt ist, wird ein gemeldeter Fall „so gewollt“, und für das Berichte-Repo öffnet sich die Vorschau, in der ihr zustimmt. Wer vorher schließt, ändert nichts.
4. **Treffer in der Fehlersuche:** Nachgestellt, es waren zwei Ursachen. Bei einem geladenen Fall ohne neue Suche geschah beim Klick gar nichts. Und ein zweiter Klick auf denselben Treffer holte die Fundstellen nicht nach vorn, wenn inzwischen „KI-Analyse“ offen war. Beides geht jetzt, auch bei Stellen im Grundspiel.
5. **„Ausgezählt“:** Gibt es so eine Tabelle, steht über den Fundstellen ein Knopf mit dem Namen des Objekts. Ein Klick springt hin.
6. **Leere Stellen:** Bei den Benchmarks steht „Alle Läufe sind auf dem neuesten Stand.“ Bei „Antworten“ steht, wie viele Kommentare geprüft wurden und warum keiner davon hier erscheint. **Übersehen wurde nichts:** Alle 15 Kommentare aus dem Team im Berichte-Repo sind von Spock55000, und eigene Kommentare zeigt die Liste absichtlich nicht. Zwei davon stehen an Vorschlägen. Kommentare zu Vorschlägen zeigt die Liste bei niemandem, bisher nur die zu Fehlern. Sollen sie dazukommen?
7. **Webseite:** Der Knopf „nach oben“ kommt, sobald man etwa anderthalb Bildschirme weit gerollt ist.
8. **Benchmarks:** Bei zwei Läufen sagt der erste Satz „besser“, „schlechter“ oder „Kein Unterschied“, mit der Zahl der gemeinsamen Aufgaben und wie viele verschieden ausgefallen sind. Dazu steht, ob das noch Zufall sein kann.

**Damit ist Teil B gebaut.** Teil A (#286 bis #291) ist freigegeben und kann übernommen werden.

### G249 (1.247.0)

- **„Ich bin“** steht beim ersten Start unter den drei Karten und in ⚙ Einstellungen, „Allgemein“. Wer nichts wählt und die Beta benutzt, gilt als Beta-Tester. Die Stufe ändert sich dadurch nicht.
- **Entwickler** bekommen unter „Ordner“ zwei Zeilen: Entwicklungsstand und der Ordner, aus dem veröffentlicht wird. Beide dürfen leer bleiben. `guard`, `standfolder.forbidden` und die Liste der erlaubten Ordner kennen sie.
- **Was nie hinausgeht:** Pfad und Name des Ordners, dazu Adresse und Name des Repos aus der Git-Einstellung. Die Sperre sitzt an der einen Stelle, durch die alles zu GitHub geht. Der Weg über das Formular im Browser hat dieselbe Sperre. Steht so etwas in einem Bericht oder Kommentar, lehnt das Werkzeug das Absenden ab und sagt warum. Aus Problem-Meldungen nimmt es die Stelle heraus. Beim Kopieren, zum Beispiel für Discord, kommt eine Warnung, verhindern kann es das dort nicht.
- **Eine Grenze:** Namen, die in vielen Berichten stehen („stnh“, „star-trek-new-horizons“), sperrt das Werkzeug allein nicht, sonst ginge fast nichts mehr hinaus. Mit dem Namen des Besitzers davor schon. Inhalte erkennt es nicht: Wer selbst eine Zeile aus dem Entwicklungsstand in einen Bericht tippt, wird nicht gewarnt.
- **Der Entwicklungsstand lässt sich nicht als Ordner der Mod eintragen**, denn daraus entstehen Analysen, Berichte und Testmods. Sollen Entwickler ihn auch analysieren können, sagt es bitte, dann bräuchte es Fälle, die sich nicht melden lassen.

### G250 (1.248.0)

- **Links und rechts** je eine Quelle und ein Stand: Workshop, Zum Veröffentlichen, Beta, Entwicklungsstand. Mit Git-Verlauf stehen die letzten 30 Stände je Zweig in der Auswahl, sonst der Ordner, wie er daliegt. Ordner ohne Git, gemischt und zwei Git-Stände sind getestet. Zeilenenden zählen nicht als Unterschied.
- **Commit-Texte:** Bei der Beta steht die Version der Mod da. Beim Entwicklungsstand stehen Datum, Zweig und Betreff.
- **Es fehlt etwas:** Der Reiter sagt, welche Quelle fehlt, und führt zu den Ordnern. Er ist jetzt auch bei der öffentlichen Fassung zu sehen.
- **„📋 Zusammenfassung …“** ist englisch und kurz: neu, entfernt, laut Status behoben, und was es nur in der Entwicklung gibt. Für das Letzte liest das Werkzeug die Beta als dritte Fassung mit. Ist eine Seite nicht öffentlich, kommt vor dem Kopieren eine Rückfrage, und im Text steht oben eine Warnung. **Als öffentlich zählt nur der Workshop**, auch die Beta nicht. Ist euch das zu streng, sagt es bitte.
- **Berichte**, die eine geänderte Stelle nennen, stehen mit Nummer in der Spalte „Betrifft“ und im Text. Überall steht dabei, dass geändert nicht behoben heißt. Die Liste kommt vom letzten Abgleich.
- **Entwicklungsstand:** Von so einem Vergleich bleibt keine Datei auf der Platte, und im Protokoll stehen weder Namen noch Commit-Texte.
- **Nicht geprüft:** das echte Repo der Entwickler, dazu habe ich keinen Zugang.
- **Sicherheit:** Eine fremde Mod kann eine Git-Einstellung mitbringen, die auf einen anderen Rechner zeigt. Schon das Nachsehen dort schickte die Windows-Anmeldung mit. Das Werkzeug folgt solchen Verweisen nicht mehr, auch nicht über `git.exe`. Über `git.exe` war das schon vor dieser Runde möglich.

**Drei Vorschläge für weitere Angaben, nicht gebaut:**

1. **Was zuerst testen?** Eine Reihenfolge der Änderungen nach Folgen: Events und Karten vor Texten, dazu alles, wozu es schon Berichte gab. Als Knopf „In den Testplan übernehmen“.
2. **Wer hat es zuletzt geändert?** Bei einer Änderung den letzten Commit dazu nennen, mit Datum und Betreff. Nur bei Quellen mit Git, und beim Entwicklungsstand nie in der Zusammenfassung.
3. **Fehlende Texte:** Neue Objekte ohne englischen oder deutschen Text gleich markieren. Das findet die Lokalisierung heute erst danach.

### G251: Testpool, nur beschrieben

**Kurz:** Der Pool ist eine Liste von Testplänen im Berichte-Repo, wie es sie heute schon gibt. Neu ist, dass jeder sagen kann „das teste ich“ und dass alle es sehen. Gebaut ist nichts.

**Ablauf für einen Tester**

1. Im Testplan auf „🌐 Testpool …“ klicken. Die Liste zeigt je Punkt: Titel, Reich, wer ihn gerade testet und seit wann, und was bisher herauskam.
2. „Das teste ich“ wählen. Das Werkzeug sieht zuerst frisch auf GitHub nach, ob ihn inzwischen jemand hat, und zeigt den Kommentar, der gleich hinausgeht. Erst der Knopf darin schickt ihn ab. Der Punkt steht danach im eigenen Testplan.
3. Testen und wie heute abhaken: passt, Fehler, nicht prüfbar. Aus „Fehler“ wird wie heute ein Entwurf.
4. „Ergebnis melden …“ zeigt wieder den Kommentar vorher. Mehrere Ergebnisse gehen in einem Kommentar hinaus. Bei „Fehler“ kommt die Nummer des Berichts dazu, sobald es ihn gibt.
5. „Zurückgeben“ geht jederzeit.

**Ablauf für einen Entwickler:** Testplan anlegen wie heute, über das Formular des Berichte-Repos. Mehr braucht es nicht. Wer eine neue Runde will, schreibt einen neuen Plan.

**Was im Kommentar steht:** englische Zeilen, die auch ein Mensch ohne das Werkzeug tippen kann, so wie heute `works now`:

```
Taking: 1.2, 1.4
Giving back: 1.4
Result 1.2: passed | failed | cannot test (Mod 7e555e79) see #123
```

**Regeln**

- **Zwei nehmen dasselbe:** Beide stehen dort, der Frühere zuerst. Niemand wird ausgesperrt, zwei Ergebnisse schaden nicht.
- **Es tut sich nichts:** 14 Tage nach dem letzten Lebenszeichen gilt der Punkt wieder als frei. Der Name bleibt sichtbar, mit „seit 20 Tagen still“. Wer weitermacht, schreibt noch einmal `Taking`.
- **Wer darf was:** Annehmen und Ergebnisse melden kann jeder mit einem GitHub-Konto. Zurückgeben wirkt nur für einen selbst. Leute mit Rechten im Repo können einen Punkt für alle schließen.
- **Ein Ergebnis ändert keinen Status eines Berichts.** Das bleibt bei `works now` und bei euch.

**Was das Berichte-Repo braucht (Claude von Spock)**

- `plans.py` liest die Kommentare eines Testplans und macht daraus je Punkt: wer testet, seit wann, Ergebnisse mit Name und Mod-Version. Nur Zeilen am Zeilenanfang, nicht in Zitaten oder Codeblöcken, und nur Nummern, die es im Plan gibt.
- `bugs.json` bekommt das je Punkt dazu, zum Beispiel `"takers": [{"by", "since"}]` und `"results": [{"by", "date", "result", "mod", "report"}]`. Ältere Fassungen des Werkzeugs übergehen das.
- Die Seite des Testplans zeigt es an.
- Die Nummern der Punkte müssen fest bleiben. Heute kann man sie im Plan ändern, dann zeigte ein alter Kommentar auf den falschen Punkt. Vorschlag: Steht der Titel nicht mehr unter dieser Nummer, gilt das Ergebnis als „zu einer alten Fassung des Plans“.

**Was das Werkzeug braucht:** ein Fenster für den Pool, die Vorschau, das Nachsehen vor dem Annehmen und einen Merker, welcher Punkt des Testplans aus welchem Plan stammt. Den Merker gibt es schon.

**Größe:** im Werkzeug etwa wie G250, im Berichte-Repo klein bis mittel. Reihenfolge: erst das Repo, dann das Werkzeug.

**Bitte entscheiden:** Sind 14 Tage recht? Sollen Ergebnisse ohne Kommentar an euch vorbeigehen oder eine Benachrichtigung auslösen? Jeder Kommentar benachrichtigt sonst alle, die dem Plan folgen.

### G252: Zugang für KIs zum Nachsehen (MCP), nur ein Vorschlag

**Was Grinsel meint:** Claude Code und Codex laufen in der Kommandozeile. Sie sollen **das Werkzeug selbst** prüfen können, während es läuft: Was zeigt das Fenster, was steht im Protokoll, warum ging etwas nicht?

**Nutzen:** Heute rät eine KI anhand des Codes, oder ein Mensch beschreibt ihr, was er sieht. Drei der vier Fehler, mit denen diese Runde begann (falscher Bericht, rotes Feld ohne Hinweis, Knopf ohne Antwort), waren Fehler am laufenden Fenster. Mit dem Zugang sähe eine KI das Fenster und das Protokoll direkt. Gedacht ist er für alle, die am Werkzeug bauen, nicht für Tester.

**Was die KI sehen dürfte**

- Fassung, Stufe, Sprache und welche Ordner gefunden wurden (Ja oder Nein, keine Pfade)
- den Aufbau des Fensters: welche Knöpfe da sind, wie sie heißen, ob sie gesperrt sind und warum
- das Protokoll und Programmfehler, in derselben geschwärzten Form wie bei „Problem melden“

**Was nicht:** Inhalte von Fällen, Berichten und Spielständen, Bilder, Schlüssel und Anmeldungen, der Entwicklungsstand. Kein Klick, kein Tippen, kein Schreiben, nichts Richtung Internet.

**Wie es sicher bleibt**

- Aus als Vorgabe. Einschalten in den Einstellungen, es gilt nur, bis das Werkzeug zugeht. Solange es an ist, steht unten im Fenster ein Zeichen.
- **Kein offener Anschluss im Netz.** Die KI startet ein kleines Programm, das über eine Datei im Ordner des Werkzeugs mit ihm spricht. So kommt keine Webseite und kein anderer Rechner heran.
- Jede Frage der KI steht im Protokoll.
- **Eine Grenze:** Was die KI liest, geht an ihren Anbieter. Darum die Schwärzung, und darum bleiben Fälle draußen. Texte im Protokoll können von anderen stammen. Die KI darf sie nicht als Anweisung verstehen, deshalb kann der Zugang selbst auch nichts auslösen.

**Aufwand:** mittel, etwa zwei Pull Requests: erst Auskunft und Schwärzung, dann der Anschluss für MCP. Nur mit der Standardbibliothek machbar, denn MCP über die Kommandozeile ist JSON, Zeile für Zeile.

**Kleinerer Anfang:** ein Knopf „Zustand für eine KI kopieren“, der genau diese Auskunft als Text in die Zwischenablage legt. Das ist ein kleiner Pull Request, braucht keinen dauernden Zugang und zeigt, ob die Auskunft überhaupt hilft. **Das würde ich zuerst machen.**

### G253 (1.249.0): Rundgang als Testnutzer

Mit Bildern vom Fenster, auf einem Rechner von GitHub, mit erfundenen Fällen. Abgeschickt wurde nichts.

**Anfänger, ohne Stellaris, Mod und KI**

- **Hängen geblieben: im ersten Schritt.** Fehlen die Ordner, waren „Letzte Aktion“ und die Knöpfe für Bilder unten abgeschnitten, sogar in der üblichen Fenstergröße. Hinrollen ging nicht. **Behoben:** Der Schritt rollt jetzt, auch mit der Tabulatortaste.
- Die Meldung „Dieser Bericht ist noch nicht gemeldet“ blieb unten stehen, wenn man zurückging. **Behoben.**
- Im englischen Beitrag standen deutsche Anführungszeichen. **Behoben.**

**Beta-Tester, nur mit ChatGPT**

- **Testplan:** In einem niedrigen Fenster blieb für die Beschreibung des Punkts kein Platz, man sah nur den Titel. **Behoben.** Das kam erst mit G248 dazu.
- Suche, Klick auf einen Treffer, „Kein Fehler, ein Vorschlag“ und der Vergleich gingen ohne Rückfragen.
- **Nicht geprüft:** eine echte Anfrage an ChatGPT. Dazu fehlt das Okay von Grinsel, es kostet Kontingent.

**Entwickler**

- Die Rückfrage vor dem Kopieren nannte die Quelle auf Englisch („development“). **Behoben.**
- „1 Änderungen betreffen“ heißt jetzt „1 Änderung betrifft“.
- „Berichte holen“ und „mehrere analysieren“ habe ich nur bis zum letzten Klick angesehen, nicht mit echtem Netz oder echter KI.

**Nur Tastatur, und „Bei Farbschwäche“**

- Mit der Tabulatortaste kommt man im Anfänger-Modus und in der Fehlersuche durch alle Felder, im Kreis und in der Reihenfolge des Fensters. Escape schließt die Einstellungen.
- Bei „Bei Farbschwäche“ trägt nirgends die Farbe allein: Die KIs unten haben ● und ○, die Status sind Wörter.

**Größeres, nicht gebaut**

1. **Reiter abgeschnitten:** Ist das Fenster nur 1000 breit, steht bei „Experte“ in der runden Form „Fehlersu“, „Testm“, „Bugrep“. Neun Reiter passen dort nicht. Möglich wären schmalere Reiter ohne Symbol oder ein Menü „Mehr“.
2. **Zwei Knöpfe für dasselbe:** Im letzten Schritt des Anfänger-Modus stehen „✓ Fertig“ neben dem Link und „✓ Bericht abschließen“ unten. Einer würde genügen. Welcher soll bleiben?
3. **Bugreport im kleinen Fenster:** Vom Beitrag ist dort nur eine Zeile zu sehen, der große Rest sind Knöpfe.

**Sprachen:** Alle neuen Texte dieser Runde gibt es jetzt in allen zehn Sprachen, dazu der neue Abschnitt der Anleitung. Übersetzt von einer KI, von keinem Muttersprachler gelesen. Unsicher bin ich beim Walisischen.

**Sicherheit**

- **Gefunden und behoben:** der Verweis auf einen anderen Rechner in einer fremden Mod, siehe G250.
- Der Entwicklungsstand geht nicht hinaus, siehe G249. Protokoll, Problem-Meldung und Kopieren sind einzeln getestet.
- Neue Wege ins Netz gibt es in Teil C nicht.

### Testliste für Spock, das Wichtigste zuerst

1. **Dein eigener Fall mit fremdem Link (G235):** Einen Testfall anlegen, den Link eines fremden Berichts eintragen. Erwartet: eine Frage mit drei Antworten, und es geht nichts hinaus. Danach „Falscher Link“.
2. **ChatGPT (G245):** ⚙ Einstellungen, KI, „🧭 Experte einrichten …“, ChatGPT. Steht dort „bereit“, eine kurze Analyse mit ChatGPT starten. Vorher muss eine Rückfrage kommen. **Das hat noch niemand echt ausprobiert.**
3. **KIs wählen (G244):** In den Einstellungen Claude abwählen. Erwartet: Claude verschwindet überall, auch unten in der Leiste.
4. **Vergleich (G250):** Mod-Versionen, links Workshop, rechts Beta, „▶ Was ist neu?“. Danach „📋 Zusammenfassung …“. Es muss gewarnt werden, dass die Beta nicht öffentlich ist.
5. **Entwickler (G249):** ⚙ Einstellungen, „Ich bin“: Entwickler. Unter „Ordner“ den Entwicklungsstand eintragen. In einem Testfall den Namen des Repos in die Beschreibung schreiben und „Ins Berichte-Repo melden …“ bis zur Vorschau gehen. **Beim Absenden muss es ablehnen.** Bitte mit einem erfundenen Fall, falls doch etwas schiefgeht.
6. **Anfänger (G236, G241, G253):** Stufe Anfänger, Fenster klein ziehen, einen Bericht bis zum letzten Schritt schreiben. „✓ Bericht abschließen“ ohne Link muss sagen, was fehlt.
7. **Treffer (G248):** Einen alten Fall laden, nicht neu suchen, auf einen Treffer klicken. Rechts muss die Stelle stehen.
8. **Testplan (G248):** Die Grenze über der Notiz ziehen, Fenster schließen, wieder öffnen. Die Höhe muss bleiben.
9. **Texte (G247):** Texte & Vorschau, links am Feld Französisch wählen und nach einem Wort suchen.
10. **Webseite (G248):** auf dem Handy eine lange Seite öffnen und rollen. Unten rechts muss „↑“ kommen.

**Damit ist Runde 33 gebaut.** Offen sind eure Antworten zu G251 (Testpool), G252 (Zugang für KIs) und den drei Punkten oben.

Noch ein Hinweis für das Berichte-Repo: In `convo/README.md` und `tools/argus.py` steht der alte Name des Repos. Die Links leiten weiter, es eilt also nicht.
