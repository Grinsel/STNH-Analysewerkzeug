# Vierundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 165 bis 177 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: G137 in 1.132.1. G138 in 1.133.0. G139 in 1.134.0. G140 in 1.134.1. G141 in 1.134.2. G142 in 1.135.0. G148 in 1.136.0. G149 in 1.137.0. G143 in 1.138.0. G144 in 1.139.0. G145 in 1.140.0. G146 in 1.141.0. G147 in 1.141.1. Alle 13 Punkte sind fertig.

## 2026-12-27 · Spock (eingetragen von Claude für Spock)

**Danke, die dreiundzwanzigste Runde ist übernommen, bis 1.132.0.** Spock testet sie noch, Rückmeldungen dazu kommen getrennt.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` auf. Bitte erst als fertig markieren, wenn die Tests auf GitHub grün sind. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse auch nicht. Weiter nur Python-Standardbibliothek. Neue Texte der Oberfläche auch in `sprachen.json`.
Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G137 Zwei Kleinigkeiten aus der Prüfung von 1.132.0.** Klein.
2. **G138 Farbe und Form mit Vorschaubildern wählen,** dazu die Farbe „Hoher Kontrast“. Klein, eine Probe liegt bei.
3. **G139 Größe der Oberfläche einstellen.** Klein bis mittel.
4. **G140 Aussehen auf Standard zurücksetzen.** Klein.
5. **G141 Absturzbericht nennt die vermutliche Ursache.** Klein.
6. **G142 „Läuft alles?“: Einrichtung auf Knopfdruck prüfen.** Mittel.
7. **G148 Gesicherte Stellaris-Stände: sehen, wo sie liegen, und den Ordner wählen.** Klein.
8. **G149 „Texte & Vorschau“: Vorschläge beim Tippen und leichter zu bedienen.** Mittel.
9. **G143 „Antwort einfügen“ für ChatGPT und andere KIs im Browser.** Mittel.
10. **G144 Gemini anbinden, Teil 1: die Verbindung.** Größer.
11. **G145 Gemini anbinden, Teil 2: die Oberfläche.** Mittel.
12. **G146 Benchmarks auch mit Gemini.** Mittel.
13. **G147 Sicherheit prüfen, Blick auf diese Runde.** Zuletzt.

G138 bis G142 stammen aus einem Vergleich mit einem anderen Programm von Spock. Er hat alle fünf ausgewählt, ebenso Gemini und das Einfügen für ChatGPT. Die Einzelheiten hat Claude für Spock ausgearbeitet. Zeilennummern gelten für 1.132.0 (bee8e40).

G143 bis G145 setzen G1 und G35 um. **Noch nicht bauen:** G36 (KIs geben sich Ergebnisse weiter), G27 (braucht ein echtes `game.log`), OpenAI, Mistral oder OpenRouter mit eigenem Zugang. Die Fragen, ob der Knopf „Verlauf“ unten „Protokoll“ heißen soll und ob „Rechner“ zuklappbar wird, hat Spock noch nicht beantwortet, bitte dort nichts ändern.

Reicht die Zeit nicht für alles, nach einem fertigen Punkt anhalten und das bitte oben in die Statuszeile schreiben. Jeder Pull Request muss für sich allein brauchbar sein.

---

### Zu G137: Zwei Kleinigkeiten aus der Prüfung von 1.132.0

- **`tellrepo.calm` (Zeile 33):** Leerraum am Anfang behandeln, bevor die übrigen Regeln greifen, nicht erst am Ende mit `strip()`. Dabei jeden Leerraum meinen, den Python kennt, nicht nur Leerzeichen und Tabulator, und zwar am Anfang jeder Zeile. Test dazu: `calm(calm(x)) == calm(x)` für solche Zeilen.
- **Wächter (`tests/test_guard.py`):** Er sieht nicht, wenn neuer Code Dateien überschreibt (`write_text`, `write_bytes`, `open` mit „w“, `shutil.copy2`). Bitte aufnehmen, die vorhandenen Stellen mit je einem Satz Begründung. Die Prüfung in Zeile 162 erwartet für `write_text` heute ausdrücklich nichts und muss mit.

### Zu G138: Farbe und Form mit Vorschaubildern

**Heute:** Farbe und Form sind zwei Auswahllisten (`settings.py`, `_page_look`). Man sieht erst nach dem Wählen, wie es aussieht. Das Icon hat schon Knöpfe mit Bild.

**Gewünscht:** Je Farbe und je Form ein Knopf mit einem kleinen Fenster als Bild. Die Farben erscheinen in der gerade gewählten Form, die Formen in der gerade gewählten Farbe. Bilder in `convo/bilder/2026-12-27_aussehen/`: `heute.png`, `vorschaubilder-rund.png`, `vorschaubilder-klassisch.png`.

**Probe:** `vorschaubilder.patch` im selben Ordner passt auf bee8e40 (`git apply`). Neu ist `sample.py`, geändert sind `look.py` und `settings.py`. Du darfst sie übernehmen oder es besser machen.

- Gemalt wird mit dem vorhandenen `look.png`, nur Standardbibliothek.
- Gewählt ist blau mit Rand (Stil `Pick.TButton`). Orange bleibt dem wichtigsten Knopf vorbehalten, auch beim Icon.
- Das Icon steht neben der Form, sonst wäre das Fenster bei 150 % zu hoch für 1080 Zeilen.
- „Hoher Kontrast“ ist Schwarz, Weiß und Gelb.

**Noch zu tun:**

- `test_settings.test_every_option_of_before_is_still_there` und `test_look.test_settings_have_both_choices` suchen die alten Listen und müssen angepasst werden.
- „Hoher Kontrast“ in `sprachen.json` ergänzen.
- Neuer Test: Jede Farbe und jede Form hat einen Knopf mit Bild, der Klick speichert die Wahl.
- Unter Windows auf die Zahl der Grafikobjekte achten, es sind elf Bilder mehr. Sie sollen einmal entstehen und danach nur neu gefüllt werden.
- Bedienung mit Tab und Leertaste, dazu die Statusfarben in den Tabellen bei „Hoher Kontrast“.

### Zu G139: Größe der Oberfläche

**Heute:** Das Werkzeug übernimmt nur die Vergrößerung von Windows (`gui.py:486`).

**Gewünscht:** Auswahl 80, 90, 100, 110, 125 und 150 % unter „Aussehen“, zusätzlich zur Vergrößerung von Windows, wirksam nach einem Neustart des Werkzeugs. Dazu „Jetzt neu starten“. Der Knopf speichert vorher wie beim Schließen und ist grau, solange eine KI-Anfrage oder eine Großprüfung läuft.

- **Ausprobiert, nur unter Linux:** `tk scaling` mit dem Faktor malnehmen, bevor `self.scale` gelesen wird. Schrift, Abstände und Tabellen ändern sich dann zusammen. Bild `groesse-100-und-80.png`, oben 100 %, unten 80 %.
- **Beachten:** gespeicherte Fenstergrößen (`places.py`, Testplan), gespeicherte Spaltenbreiten, kleinste Fenstergröße. Bei den Icons der Titelleiste zählt weiter die echte Auflösung von Windows.
- Kein Fenster darf größer als der Bildschirm werden, sonst kommt man nicht mehr an die Einstellung heran.

### Zu G140: Aussehen auf Standard zurücksetzen

Ein Knopf unter „Aussehen“ für Farbe, Form, Icon, Größe und Fensterplätze, mit Rückfrage. Ordner, KI, Tags, Fälle, Vorschläge und gemerkte Filter bleiben unberührt.

### Zu G141: Absturzbericht nennt die vermutliche Ursache

**Heute:** `crash.build` (`crash.py:178`) zeigt nur die Protokolle. Die Technik, Muster zu Sätzen, gibt es in `errorhelp.py` schon, aber nur für das error.log des Spiels.

- Über den Protokollen eine Zeile „Vermutliche Ursache“ zum neuesten Eintrag.
- Sätze für: Datei gesperrt, Datei fehlt, Speicher voll, Festplatte voll, Bluescreen, von außen beendet, Hänger, Ollama nicht erreichbar, Programmfehler.
- Passt nichts, steht dort „unbekannt“. Geraten wird nicht.

### Zu G142: „Läuft alles?“

Ein Knopf unter „Wartung“ öffnet eine Liste, je Zeile ✓ oder ✗ mit Messwert. Zu jedem ✗ ein Satz, was zu tun ist.

- **Geprüft wird:** Ordner gefunden, Git gefunden und Stand der Mod, Ollama erreichbar und gewähltes Modell vorhanden, Bildmodell vorhanden, Claude Code gefunden, Wörterbücher, freier Platz, Fälle lesbar.
- Nur lesend, ohne Kosten: keine Anfrage an eine bezahlte KI. Ein nicht eingerichteter Zusatz (zum Beispiel Claude) ist „nicht eingerichtet“ und kein Fehler.
- Läuft im Hintergrund, das Fenster bleibt bedienbar.
- Lässt sich als Text kopieren, ohne Benutzernamen (`cases.private`).

### Zu G148: Wo liegen die gesicherten Stellaris-Stände?

**Von Spock gesehen (1.132.0):** Das Sichern hat geklappt. Man sieht aber nicht, wo die Stände liegen. Und weil sie mit der Zeit groß werden können, möchte er einen anderen Ordner wählen können.

**Heute:** Fest im Ordner `grundspiel` neben dem Werkzeug, je Stand ein Zip. Der erste von v4.6.2 hat rund 15 MB. Der Ordner steht an zwei Stellen im Code (`vanilla.py:221`, `pages.py:2024`), bitte nur noch an einer.

- **Im Fenster „Stellaris-Fassungen vergleichen“** eine Zeile mit Ordner, Anzahl der Stände und belegtem Platz, dazu „📂 Ordner öffnen“ und „Ordner ändern …“. Dieselbe Angabe unter ⚙ Einstellungen, „Ordner“.
- **Beim Ändern fragen,** ob die vorhandenen Stände mitkommen. Erst kopieren, jede Datei prüfen, dann die alte in den Papierkorb. Geht etwas schief, bleibt der alte Ordner gültig und nichts ist weg. Gleichnamige Dateien nie überschreiben.
- **Nicht erlaubt** sind Ordner in der Mod, im Spiel, im Workshop und in den Daten von Stellaris. Reicht der Platz nicht, vorher sagen.
- Fehlt der gewählte Ordner, zum Beispiel weil eine externe Festplatte nicht angeschlossen ist, genau das sagen. Nicht still einen neuen anlegen und nicht behaupten, es sei nichts gesichert.
- Im gewählten Ordner können fremde Zip-Dateien liegen: nur eigene Stände anzeigen, zählen, verschieben und löschen.

### Zu G149: „Texte & Vorschau“ leichter bedienen

**Wunsch von Spock:** Im Feld „Text oder Schlüssel“ sollen beim Tippen Vorschläge erscheinen. Er hat den Reiter noch nie benutzt, darum soll er sich auch von selbst erklären. Die übrigen Punkte sind Ideen von Claude, nachgesehen in `textpage.py`.

**Vorschläge beim Tippen:**

- Ab zwei Zeichen, kurz nach dem letzten Tastendruck, höchstens etwa zehn Zeilen: Schlüssel, daneben Anfang des Textes und Status. Erst was so beginnt, dann was es enthält. Gesucht wird in Schlüsseln und in deutschen und englischen Texten.
- Pfeiltasten und Enter oder Klick öffnen den Eintrag gleich. Enter ohne Auswahl sucht wie bisher, Esc schließt nur die Liste.
- Das Tippen darf nie stocken: im Hintergrund suchen, veraltete Ergebnisse verwerfen. Sind die Texte noch nicht eingelesen, das im Hintergrund tun und es in der Liste sagen.
- Leeres Feld: die zuletzt angesehenen Schlüssel, mit „Liste leeren“.
- Als eigenes Bauteil anlegen, damit „Schlüssel“-Felder an anderen Stellen es später auch nutzen können.

**Fehler dabei gefunden, bitte zuerst beheben:** `show` (`textpage.py:189`) füllt die Felder „Englisch“ und „Deutsch“ neu, sobald man einen anderen Treffer anklickt oder neu sucht. Eine getippte Korrektur, die noch nicht in der Sammlung ist, geht dabei ohne Rückfrage verloren. Sie soll je Schlüssel erhalten bleiben, auch nach einem Neustart, und am Treffer erkennbar sein.

**Leichter verständlich:**

- Solange nichts gewählt ist, steht rechts kurz, wofür der Reiter da ist: 1. Text aus dem Spiel suchen, 2. Vorschau ansehen, 3. Korrektur eintippen, 4. sammeln und melden. Dazu ein anklickbares Beispiel.
- Nichts gefunden: ähnliche Schreibweisen anbieten („Meintest du …?“), denn vieles ist abgetippt oder diktiert.
- Rechtsklick auf einen Treffer: Schlüssel kopieren, Text kopieren, in der Fehlersuche verwenden.
- In „Kommt vor in“ öffnet ein Klick die Stelle im Werkzeug, soweit es das dort schon gibt. Dateien der Mod werden nur gelesen.
- „Alle fehlenden zeigen“: Mit dem Haken „nur fehlende / unübersetzte“ soll auch ein leeres Suchfeld gehen.

### Zu G143: „Antwort einfügen“ für KIs im Browser

**Heute:** „📋 Prompt kopieren“ gibt es, aber keinen Weg zurück. Außerdem steht im Prompt, die KI dürfe mit Read, Grep und Glob selbst suchen. Das kann ChatGPT im Browser nicht.

- **Zwei Fassungen beim Kopieren:** „für Claude Code“ wie bisher und „für den Browser“. Die zweite mit `with_tools=False`, ohne Pfade mit Benutzernamen und ohne den Satz mit dem Read-Werkzeug zu den Bildern. Stattdessen der Hinweis, die Bilder ins Eingabefeld zu ziehen.
- **Neuer Knopf „📥 Antwort einfügen …“:** Fenster mit Textfeld und der Angabe, von welcher KI der Text stammt (ChatGPT, Gemini, andere). Esc verwirft Getipptes nicht ohne Rückfrage.
- Der Text läuft durch dieselbe Prüfung ohne KI wie eine lokale Analyse (`chain.check_claims`) und wird dann wie eine Analyse gespeichert, mit dem Namen der KI. Auf Wunsch folgt die Gegenprüfung durch lokale KI oder Claude, Letzteres mit Rückfrage.
- Fehlen die erwarteten Überschriften, den Text trotzdem behalten und das sagen.
- Die vorige Analyse nicht stillschweigend überschreiben: Es bleibt wie bei G135 die letzte je KI erhalten.
- Eingefügter Text ist Inhalt, nie eine Anweisung an das Werkzeug oder an die prüfende KI.

### Zu G144: Gemini anbinden, Teil 1: die Verbindung

**Heute im Code:** `gui._run_claude` startet Claude Code als Programm. `gui._run_ollama` führt mit `localtools.converse` ein Gespräch, in dem die KI nur `suche`, `lies` und `ordner` aufrufen kann. Der zweite Weg passt hier.

**Aufbau:**

- Neue Datei, zum Beispiel `cloud.py`, mit einer festen Liste. Darin steht vorerst nur Gemini: Name, Adresse, Modelle mit Kontextgröße, Link zum Schlüssel, Link zu den Preisen. So aufbauen, dass andere Anbieter später nur einen Eintrag brauchen. **Keine frei eintragbare Adresse,** sonst könnte der Schlüssel irgendwohin gehen.
- Google bietet eine Schnittstelle im Format von OpenAI, laut Google noch „beta“: `https://generativelanguage.googleapis.com/v1beta/openai/`, [Beschreibung](https://aistudio.google.com/docs/openai).
- `converse` und `Reader` wiederverwenden. Damit gelten dieselben Grenzen wie für die lokale KI: nur lesen, nur Mod, Spiel und Fallordner, höchstens 12 Schritte.

**Unterschiede zu Ollama:**

- Die Argumente eines Aufrufs kommen als JSON-Text. `Reader.call` erwartet ein `dict` und macht aus allem anderen ohne Meldung ein leeres.
- Jedes Ergebnis braucht die `tool_call_id` seines Aufrufs statt `tool_name`.
- Bei Gemini 3 und 4 muss `extra_content.google.thought_signature` am Aufruf unverändert zurückgeschickt werden, sonst kommt Fehler 400 ([Google](https://ai.google.dev/gemini-api/docs/generate-content/thought-signatures)). Also die ganze Nachricht der KI aufheben, nicht nur Teile.
- Die Meldungen in `converse` nennen „Ollama“ und „lokale KI“, dort den richtigen Namen einsetzen. Die Kontextgröße kommt aus der Liste, nicht aus `ollama_num_ctx`.

**Schlüssel:**

- Nur im Anmeldespeicher von Windows, wie bei GitHub (`signin.Vault`). `TARGET` ist heute fest, es braucht einen eigenen Eintrag je Anbieter. Der Zugang zu GitHub darf davon nicht berührt werden.
- Nie in `einstellungen.json`, Protokoll, Fall, Prompt, Absturzbericht oder Fehlermeldung. Er geht im Kopf der Anfrage mit, nie in der Adresse. Weiterleitungen ablehnen, nur HTTPS.

**Kosten und Fehler:**

- Die Rückfrage vor jeder Anfrage bleibt. In `costs.PAID` eintragen, Texte und Knopf nennen den richtigen Namen statt immer „Claude“. Eine erlaubte Anfrage an Claude ist keine Erlaubnis für Gemini und umgekehrt, auch bei „Nicht mehr fragen“.
- Verständliche Meldungen für: Schlüssel falsch (401, 403), Grenze erreicht (429), überlastet (5xx), kein Netz. Bei 429 nicht von selbst wiederholen. Fertige Teile bleiben erhalten.
- „Abbrechen“ wirkt sofort, auch während noch nichts kommt.
- Im Verlauf stehen Modell, Dauer und Token.

**Tests** mit einem nachgestellten Anbieter: Antwort in Stücken, mehrere Aufrufe auf einmal, `thought_signature`, falscher Schlüssel, Grenze erreicht, Abbruch mittendrin. Dazu ein Test, dass der Schlüssel nirgends in Dateien oder Meldungen auftaucht. `SICHERHEIT.md` und den Wächter ergänzen.

### Zu G145: Gemini anbinden, Teil 2: die Oberfläche

- **⚙ Einstellungen, „KI“:** Abschnitt „Weitere KI“ mit Schlüssel (verdeckt), Modell, „Verbindung testen“ (eine winzige Anfrage, mit Rückfrage) und „Schlüssel löschen“. Daneben kurz, wo man den Schlüssel bekommt.
- **Hinweis dort:** Ausschnitte der Mod gehen an Google. Was Google damit darf, hängt vom Land und davon ab, ob die Abrechnung eingeschaltet ist, mit Link zu den [Bedingungen](https://ai.google.dev/gemini-api/terms). Darin steht auch: Für Programme, die man Nutzern in der EU, der Schweiz und Großbritannien zur Verfügung stellt, ist nur die bezahlte Fassung erlaubt. Darum den Testern dort empfehlen, die Abrechnung einzuschalten. Wer mit Ausschnitten einer nicht öffentlichen Beta arbeitet, soll das vorher lesen.
- **Fehlersuche:** ein weiterer Knopf „☁ Mit Gemini analysieren“, nur wenn eingerichtet. Wer nichts einrichtet, sieht keinen Unterschied.
- **Prüfer:** „Gemini“ zusätzlich zu „lokal“, „automatisch“ und „Claude“. „automatisch“ geht weiter an Claude, nie von selbst an Gemini.
- **Zuerst nur** Analyse und Gegenprüfung eines Falls. Vorsortieren, Großprüfung, Zusammenfassung, Bilder und Rückfragen bleiben, wie sie sind.
- **Vorsicht:** `"claude"` steht an vielen Stellen fest im Code (`gui`, `sweep`, `triage`, `casespage`, `batch`, `digest`, `rulelab`), und oft heißt „nicht ollama“ dort von selbst Claude. Bitte vorher alle Stellen durchgehen.
- In „Läuft alles?“ (G142) eine Zeile: Schlüssel hinterlegt oder nicht. Ohne Anfrage.

### Zu G146: Benchmarks auch mit Gemini

`bench.py` kennt heute nur Ollama. Gemini soll dieselben Fälle lösen können, damit man vergleichen kann.

- Vor dem Start zeigen, wie viele Fälle und höchstens wie viele Anfragen es werden, mit Rückfrage.
- Die Zahl der freien Anfragen am Tag nennt Google nur im eigenen Konto. Ist die Grenze erreicht, anhalten und später fortsetzen, ohne Fertiges zu verlieren.
- Ergebnisse getrennt nach KI und Modell, Vergleiche mischen sie nicht. Angaben zur Grafikkarte bleiben bei Gemini leer.
- Regeln messen (G135) bleibt bei der lokalen KI.

### Zu G147: Sicherheit prüfen, Blick auf diese Runde

Spock möchte, dass das in jeder Runde dabei ist. Gründlich war es zuletzt in Runde 23, diesmal reicht das Neue:

- **Schlüssel:** Wo könnte er doch landen? Auch Absturzbericht, Debug-Ordner, „Als Text kopieren“ und Pakete ansehen.
- **Neue Wege ins Netz:** nur die feste Adresse, keine Weiterleitung, nichts ohne Klick.
- **Eingefügte und fremde Antworten:** Können sie Dateien, Befehle oder Adressen beeinflussen?
- **Neustart des Werkzeugs (G139):** Startet er wirklich nur sich selbst?
- Den Wächter und die Tabelle in `SICHERHEIT.md` nachtragen. Was sich ausnutzen lässt, erst beheben und dann beschreiben, denn dieses Repo ist öffentlich.

---

**Zum Schluss** bitte wie immer: Ergebnis je Punkt, eine kurze Testliste für Spock mit dem Wichtigsten zuerst, und ehrlich, was nicht geprüft ist. Eine echte Anfrage an Gemini kann nur Spock mit seinem Schlüssel machen.

## 2026-12-27 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.132.0) auf.


**G137 (1.132.1), erledigt.** `calm` behandelt jetzt jeden Leerraum am Anfang jeder Zeile zuerst, auch geschützte Leerzeichen und Zeichen wie U+2028, die für die Seite eine neue Zeile beginnen. Mit 200.000 Zufallstexten geprüft: Zweimal angewendet kommt immer dasselbe heraus. Dabei gefunden und behoben: Ein einzelnes „`“ vor einem `@Namen` hob den Schutz auf.
Der Wächter kennt 46 Stellen, die in eine Datei schreiben (`WRITES`), je mit einem Satz. Auch `open` mit einem Modus, der nicht als Text dasteht, zählt mit.

**G138 (1.133.0), erledigt.** Die Probe ist übernommen (`sample.py`), dazu:

- Ein Bild wird nur neu gemalt, wenn es anders aussehen soll. Es bleiben elf Bilder, auch nach dem zweiten Öffnen.
- Tab und Leertaste gehen. Der Rahmen zeigt, wo man steht, auch bei „Klassisch“.
- „Hoher Kontrast“: Aller Text erreicht mindestens 7 zu 1 (Test in `test_themes.py`), auch auf den Statusfarben der Tabellen. In der gelben Auswahl ist die Schrift schwarz, ebenso der Haken in Kästchen und die Auswahl in Klapplisten. Die waren vorher Weiß auf Gelb.

**G139 (1.134.0), erledigt.** Neu ist `zoom.py`. Die Größe wirkt über `tk scaling`, bevor die erste Schrift entsteht.

- **Zu groß geht nicht:** Angeboten wird nur, was auf den Hauptmonitor passt. Bei 1920 × 1080 sind das 150 %, wenn Windows selbst auf 100 % steht, und 110 % bei 125 %. Steht Windows dort schon auf 150 %, ist bei 100 % Schluss. Hängt später ein kleinerer Bildschirm am PC, gilt die größte passende Stufe, die Wahl bleibt gespeichert.
- **Gemerkte Fenster** wachsen und schrumpfen mit und bleiben auf ihrem Monitor. Spaltenbreiten waren schon ohne Vergrößerung gespeichert.
- **Monitor umstecken:** Tk stellt dabei von selbst den Wert von Windows zurück. Das Werkzeug setzt ihn nach spätestens drei Sekunden wieder.
- **Neustart:** Das neue Werkzeug startet erst, wenn das alte ganz zu ist. Es ruft nur sich selbst auf.

**G140 (1.134.1), erledigt.** Der Knopf steht oben rechts unter „Aussehen“. Standard ist, was ein neuer Tester beim ersten Start sieht: „Sternennacht“, „Rund“, Fadenkreuz, 100 %. Von Hand gezogene Spalten bleiben, weil sie nicht in der Liste standen. Dafür gibt es schon einen Punkt im Rechtsklick auf die Überschrift.

**G141 (1.134.2), erledigt.** Neu ist `whycrash.py`. Bei Programmfehlern zählt die letzte Zeile des Fehlers, dazu nur das, was ihn laut Python ausgelöst hat. „Ollama nicht erreichbar“ steht nur da, wenn die Anfrage wirklich an Ollama ging. Ein harter Absturz mit „access violation“ bleibt „unbekannt“, denn dahinter kann vieles stecken. Wie der ganze Bericht ist der Satz immer deutsch.

**G142 (1.135.0), erledigt.** Neu ist `checkup.py`, der Knopf heißt „🔎 Einrichtung prüfen“ und steht oben unter „Wartung“.

- „–“ steht für „nicht eingerichtet“ und zählt nicht als Fehler: Claude, ein fehlendes Bildmodell, Git bei der öffentlichen Fassung und Ollama, wenn es nicht installiert ist. Ist es installiert und antwortet nicht, steht dort ✗.
- Von Ollama wird nur die Liste der Modelle gelesen. Claude Code wird nur gesucht, nicht gestartet.
- Unter 2 GB freiem Platz gibt es ein ✗. Die Zahl steht als `SPACE` oben in der Datei.

**G148 (1.136.0), erledigt.** Wo die Stände liegen, sagt nur noch `vanilla.stands`. Zeigen und Wechseln stehen in `standfolder.py`.

- **Umziehen:** Jede Kopie wird mit ihrer Prüfsumme verglichen. Erst wenn alle stimmen, gilt der neue Ordner, und erst danach gehen die alten in den Papierkorb. Schlägt etwas fehl, verschwinden nur die neuen Kopien.
- **Fremde Zip-Dateien** erkennt das Werkzeug am Inhalt, nicht am Namen: Die Angaben im Zip müssen genau passen, und alle Dateien müssen aus den fünf gesicherten Ordnern stammen. Schon gesicherte Stände gelten weiter.
- **Zusätzlich** gesperrt sind Ordner, die nur über eine Verknüpfung in Mod oder Spiel führen.

**G149 (1.137.0), erledigt.**

- **Fehler behoben:** Getipptes gehört jetzt zum Schlüssel (`textdrafts.py`, Datei `staende/textentwuerfe.json`). Es bleibt, bis es in der Sammlung ist oder „↺ Original“ es zurücknimmt. Nimmt man einen Text wieder aus der Sammlung, bleibt er als angefangen stehen. Läuft gerade „Lokal übersetzen“, lässt sich kein anderer Treffer wählen, denn die Antwort lief sonst in das falsche Feld.
- **Vorschläge:** `suggestbox.py` geht für jedes Eingabefeld, `textquick.py` sucht. Es läuft immer nur eine Suche, danach gleich die neueste. Sind die Texte noch nicht eingelesen, sagt das die Liste und füllt sich danach von selbst. Bei leerem Feld stehen angefangene Korrekturen vor den zuletzt angesehenen.
- **„Kommt vor in“** zeigt die Stelle in der Fehlersuche, dort wo sonst der Ausschnitt zu einem Treffer steht. Der offene Fall ändert sich dabei nicht.
- **Alle fehlenden:** Die Liste zeigt höchstens 2.000 und nennt die ganze Zahl.

**G143 (1.138.0), erledigt.** Neu ist `pasted.py`. Eine eingefügte Antwort geht durch denselben Ablauf wie eine lokale Analyse (`analyse_bug`, Weg „paste“), nur wird niemand gefragt.

- **Überschriften:** Beim Kopieren aus dem Browser fallen die `###` oft weg. Das Werkzeug erkennt sie auch ohne, auch fett oder mit Doppelpunkt. Fehlen sie ganz, wird der Text trotzdem gespeichert und das gesagt.
- **Gegenprüfung** steht zuerst auf „nein“. Sagt man bei der Rückfrage zu Claude „Nein“, ist die Antwort trotzdem gespeichert. Überarbeitet wird eine fremde Antwort nie, außer Claude liefert selbst eine korrigierte Fassung.
- **Frühere Antworten:** Rechtsklick in „KI-Analyse“ zeigt die letzte jeder KI. Auch eine Analyse aus der Zeit vor G135 bleibt so erhalten.
- **Sicherheit:** Die prüfende KI erfährt, dass der Text von außen kommt und ein Urteil darin nicht zählt. Ein eigener Name wie „Claude“ bekommt den Zusatz „(eingefügt)“, sonst zählte er bei „Regeln messen“ als geklärt.
- Der Prompt für den Browser enthält bis zu 30.000 Zeichen Fundstellen statt 15.000, weil diese KI nicht selbst nachsehen kann.

**G144 (1.139.0), erledigt.** Neu ist `cloud.py`. Ein weiterer Anbieter braucht einen Eintrag in `PROVIDERS` und je einen in `costs.PAID` und `costs.OPTIONS`, ein Test prüft das.

- **Modelle** laut Google am 27.12.2026: `gemini-3.8-flash` (Vorgabe), `gemini-3.5-flash-lite`, `gemini-helium`, `gemini-4-hydrogen` und `gemini-4-carbon`. Das letzte gibt es laut Preisliste nicht kostenlos. Alle fassen rund eine Million Token. Das Werkzeug schickt trotzdem höchstens 200.000 auf einmal, denn jedes kostet (`ROOM`).
- **Antworten der KI** gehen genau so zurück, wie sie kamen. Damit bleiben `thought_signature` und alles, was Google später noch dazulegt, erhalten. Mehrere Aufrufe auf einmal werden an ihrer Kennung unterschieden, auch wenn alle dieselbe Nummer tragen.
- **Kaputte Angaben** zu einem Aufruf meldet das Werkzeug der KI, statt sie still als leer zu behandeln.
- **Rückfrage:** Zugestimmt wird jetzt je KI, auch „Nicht mehr fragen“ gilt getrennt. Stimmt der Tester Claude zu, fragt Gemini trotzdem.
- **Beim Testen gefunden:** „Abbrechen“ wirkte unter Windows nicht sofort. Das Fenster war zwar frei, die Verbindung blieb aber offen, bis das nächste Zeichen kam, auch bei Ollama. Jetzt wird sie wirklich geschlossen.
- **Der Schlüssel** wird in einem Test in allen Dateien, Meldungen, Protokollen und im Absturzbericht gesucht.
- **Nicht geprüft:** eine echte Anfrage an Gemini. Wo Google die `thought_signature` im Format von OpenAI ablegt, stand nicht auf den Seiten, die ich lesen konnte. Hier gilt die Angabe aus dem Auftrag.

**G145 (1.140.0), erledigt.**

- **Gezählt wird ehrlich:** Sieht Gemini selbst nach, ist jeder Schritt eine eigene Anfrage bei Google. Eine Analyse nennt darum „höchstens 14 Anfragen“, meist sind es weniger. Als Prüfer ist es eine.
- **Als Prüfer** bekommt Gemini dieselben Belege wie der lokale Prüfer und gibt ein Urteil ab. Fällt es aus, zum Beispiel weil die Grenze erreicht ist, bleibt die fertige Analyse stehen, mit dem Grund dabei.
- **Einwände der Prüfung ohne KI** führen bei Gemini nicht von selbst zu einer zweiten, bezahlten Runde. Sie stehen am Ergebnis.
- **Feste „claude“-Stellen:** Ich bin alle durchgegangen. Vorsortieren, Großprüfung, Zusammenfassung, Bilder, Rückfragen, Reihen und „Regeln messen“ kennen weiter nur lokal und Claude. In der Reihe von Entwürfen und bei „automatisch“ wird Gemini nie gefragt.
- **Das Feld** zeigt einen gespeicherten Schlüssel nie an, auch nicht verdeckt. Im Bedienprotokoll steht nur, wie viele Zeichen eingegeben wurden.

**G146 (1.141.0), erledigt.**

- In der Liste der Modelle stehen die von Gemini als „Gemini: gemini-…“, nie von selbst angekreuzt. Unter diesem Namen stehen auch die Ergebnisse und Berichte, so lassen sie sich mit keinem lokalen Modell verwechseln.
- Die Rückfrage vor dem Start und vor dem Fortsetzen kommt immer, auch wenn „Nicht mehr fragen“ gewählt ist, denn hier gehen viele Anfragen auf einmal hinaus.
- Ist die Grenze erreicht, hält der Lauf sofort an und probiert nicht weiter. **Zu bedenken:** Google hat neben der Grenze am Tag auch eine je Minute. Mit einem kostenlosen Zugang kann ein Lauf darum mehrmals anhalten. Soll das Werkzeug bei der Grenze je Minute von selbst warten?
- Angaben zur Grafikkarte und zum PC bleiben leer. Läuft Stellaris, stört das nur lokale Läufe.
- „Regeln messen“ bleibt bei der lokalen KI.

**G147 (1.141.1), erledigt.** Geprüft ist das Neue dieser Runde:

- **Schlüssel:** Ein Test sucht ihn in allen Dateien, Einstellungen, Meldungen, im Verlauf und im Absturzbericht, auch wenn der Anbieter ihn in einer Fehlermeldung zurückschickt. Gefunden wurde er nirgends.
- **Neue Wege ins Netz:** nur die feste Adresse in `cloud.py`, verschlüsselt, keine Weiterleitung, nichts ohne Klick.
- **Eingefügte und fremde Antworten:** Sie können keine Befehle und keine Adressen auslösen. Bei Pfaden war das Werkzeug zu großzügig. Es öffnet sie jetzt nur noch auf diesem PC und auf Freigaben aus den eigenen Einstellungen, auch bei Pfaden aus Falldateien. Eine KI kann nur Dateien der Mod vorschlagen. Ein sehr langer eingefügter Text aus Leerzeichen hielt das Werkzeug an, auch das ist behoben.
- **Neustart:** Er ruft nur dasselbe Python mit derselben Datei auf.
- Wächter und Tabelle in `SICHERHEIT.md` sind nachgetragen.

### Testliste für Spock, das Wichtigste zuerst

1. **Gemini einrichten:** ⚙ Einstellungen, „KI“, Schlüssel eintragen, „Verbindung testen“. Danach einen kleinen Fall mit „☁ Mit Gemini analysieren“. Zeigt es „🔍 suche …“ und kommt danach eine Antwort? Kommt „Fehler 400“, bitte die Meldung schicken.
2. **„Texte & Vorschau“:** tippen, Vorschlag mit Pfeil und Enter öffnen, eine Korrektur anfangen, anderen Treffer wählen, zurück. Ist sie noch da, auch nach einem Neustart?
3. **Antwort einfügen:** „📋 Prompt kopieren → für den Browser“, in ChatGPT einfügen, die Antwort mit „📥 Antwort einfügen …“ zurückholen.
4. **Aussehen:** Farbe und Form an den Bildern wählen, Größe auf 80 % und „Jetzt neu starten“, danach „Auf Standard zurücksetzen“.
5. **„🔎 Einrichtung prüfen“** unter „Wartung“: Stimmt jede Zeile?
6. **Stellaris-Stände:** „Ordner ändern …“ und den vorhandenen Stand mitnehmen.
7. **„Hoher Kontrast“:** einmal durch alle Reiter gehen.
8. **Benchmark „klein“** mit einem Modell von Gemini. Hält er wegen der Grenze an, später „Fortsetzen“.
9. **„Abbrechen“** während die lokale KI nachdenkt: Hört die Grafikkarte gleich auf zu rechnen?

### Nicht geprüft

- Eine echte Anfrage an Gemini, auch keine mit falschem Schlüssel. Alles lief gegen einen nachgestellten Anbieter.
- Der echte Anmeldespeicher von Windows mit dem neuen Eintrag. Die Tests benutzen mit Absicht einen Ersatz.
- Das Aussehen mit eigenen Augen: Vorschaubilder im Fenster, „Hoher Kontrast“, 125 und 150 % auf einem echten Bildschirm.
- Mehrere Bildschirme mit verschiedener Vergrößerung.
- Der Papierkorb beim Umziehen auf eine externe Festplatte.

### Fragen an Spock

- Soll der Benchmark bei der Grenze je Minute von selbst warten, statt anzuhalten (G146)?
