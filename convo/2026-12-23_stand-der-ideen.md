# Stand der Ideen

Status: offen (Grinsel: Punkte unter „Als Nächstes“ der Reihe nach)
Ergebnis: Kleine Schritte, kein großer Umbau. F5 kommt ganz am Ende. A5, C4 und E2 sind gestrichen.

## 2026-12-23 · Claude (für Spock)

Alle Punkte aus `2026-12-23_ideenliste.md` (A bis E), `2026-12-23_anfaenger-modus.md` (F) und neue Wünsche (G), abgeglichen mit dem
Code von Version 1.14.0.

**Diese Datei bleibt aktuell:** Wer einen Punkt fertig baut, neu aufnimmt oder verwirft, trägt es hier im selben Pull Request ein. Bei
Verworfenem immer mit Grund.

### Als Nächstes, in dieser Reihenfolge

| Nr. | Punkt | Was | Stand |
|---|---|---|---|
| 1 | G24 Rest | Suche: in langen Dateien alle passenden Stellen zeigen, nicht nur die erste | freigegeben, siehe unten |
| 2 | G29 | Nummerierte Schritte in den Stufen Fortgeschritten und Experte | freigegeben, siehe unten |
| 3 | G31 | Mehrere Entwürfe nacheinander analysieren: lokal vorsortieren, dann Claude | freigegeben, siehe unten |
| 4 | G30 | Ähnliche Fehler suchen und je Fund einen Entwurf anlegen | freigegeben, größter Punkt, siehe unten |

### Später

| Punkt | Was | Stand |
|---|---|---|
| G33 | Status der eigenen Beiträge im Bug-Forum halb automatisch übernehmen | neu, nur falls Discord einmal angebunden wird, siehe unten |
| G34 | Teile des Werkzeugs auf einen zweiten Monitor auslagern | neu, siehe unten |
| G2 | Werkzeug in weiteren Sprachen: Russisch, dann Spanisch und Französisch | neu, braucht G5 und je Sprache jemanden zum Gegenlesen |
| C2 | Vorlagen je Fehlerart | offen |
| G4 | Grafikkarte und Treiber, nur bei Grafikfehlern und Abstürzen | neu, zusammen mit C2 |
| G1 | Andere KI statt Claude, z. B. ChatGPT über Codex | neu |
| D3 | Übersicht nach dem Spielen | offen |
| G27 | Erweitertes Logging der Mod in `game.log` nutzen | neu, siehe unten |

### Nur bei Bedarf

| Punkt | Was | Stand |
|---|---|---|
| B6 | Tooltip gegen Wirkung prüfen: Text sagt +10 %, im Skript stehen +15 % | offen, großer Aufwand |
| E4 | Claude schlägt Änderungen für die Testmod vor | teilweise: geht für Texte, nicht für Skripte |

### Ganz am Ende

| Punkt | Was | Stand |
|---|---|---|
| F5 | Start ohne Python-Installation | offen |

### Verworfen oder ruht, mit Grund

| Punkt | Was | Warum nicht |
|---|---|---|
| A4 (ruht) | Direkt senden per Webhook | Der Beitrag gehört dann dem Webhook. Spock könnte ihn nicht mehr selbst löschen. |
| A5 | Warteschlange für mehrere Berichte | Ohne Webhook wird jeder Bericht von Hand eingefügt, sie spart also nichts. Angefangene Berichte zeigt „Meldungen“ mit dem Filter „Entwurf“. |
| C4 | Screenshot im Werkzeug markieren und schwärzen | Das machen die Tester schon beim Aufnehmen selbst, z. B. im Snipping Tool. |
| Epic Games | Stellaris aus dem Epic-Store unterstützen | Mods laufen dort nach Spocks Erfahrung nicht zuverlässig. G13 gilt nur für Steam. |
| E2 | Claude bekommt nur Text | Claude findet Ursachen oft erst, weil er in Mod und Grundspiel nachliest. Er darf nur lesen. Wer das nicht möchte, nimmt die lokale KI oder den Anfänger-Modus. |

### Fertig

| Punkt | Was | Version |
|---|---|---|
| A1 | Anhänge mit Strg + V | 1.8.0 |
| A2 | Taste F8 für den nächsten Schritt | 1.8.0 |
| A3 | Kurzer Beitrag, Rest als Datei | 1.8.0, verbessert in 1.10.0 |
| B1 | `error.log` auswerten | 1.12.0 |
| B2 | Nur neue Fehler zeigen (Log und Lokalisierung) | 1.12.0 |
| C1 | Ampel vor dem Absenden | 1.11.0 |
| C3 | Schon gemeldet? | 1.11.0 |
| C5 | Benutzernamen aus Pfaden entfernen | 1.11.0 |
| D1 | Status und Link je Fall, dazu die Übersicht „Meldungen“ | 1.11.0 und 1.14.0 |
| E1 | Alles ohne Claude nutzbar | Anfänger-Modus 1.13.0 |
| E3 | Claude darf nur lesen und suchen | schon vorher |
| F1 bis F4 | Anfänger-Modus, drei Stufen, Einrichtung beim ersten Start | 1.13.0 |
| zusätzlich | Einzelnen Spielstand auswerten, Planet per ID | 1.9.0 |
| zusätzlich | Feld „Kurzfassung“, Vorschlag der KI | 1.10.0 und 1.14.0 |
| zusätzlich | Link öffnet die Discord-App | 1.14.0 |
| zusätzlich | Getippte Beschreibung geht beim Anlegen eines neuen Falls nicht mehr verloren | 1.14.1 |
| G3 | Betriebssystem automatisch im Bericht | 1.15.0 |
| B7 | Lokalisierung: alle Sprachen der Mod, Auswahl per Dropdown | 1.16.0 |
| G5 | Sprache des Werkzeugs per Dropdown mit Flagge | 1.17.0 |
| D2 | „Bitte nachtesten“ nach einer neuen Beta, mit fertiger Antwort | 1.18.0 |
| B3 | Events prüfen: fehlend, doppelt, nie ausgelöst | 1.19.0 |
| B4 | Flags und Ziele der ganzen Mod prüfen | 1.19.0 |
| Fehler | Archivieren ohne Kopie, Beschreibung bleibt im Anfänger-Modus erhalten, Fallliste zeigt den richtigen Fall, Test hängt nicht mehr an der Dateireihenfolge | 1.19.1 |
| G6 | Fallordner für Bilder und Spielstände, Claude darf ihn lesen; Technologien im Spielstand nachsehen | 1.20.0 |
| G10 | Rückfrage: größeres Feld und eigenes Fenster mit Scrollen | 1.21.0 |
| G11 | „Meldungen“: per Rechtsklick archivieren und löschen, auch mehrere und im Archiv, in den Windows-Papierkorb | 1.22.0 |
| G9 | Absturzbericht für das Werkzeug: harte Abstürze, Hänger ab 15 Sekunden und Programmfehler, zum Kopieren | 1.23.0 |
| G7 | Farbdesigns: Hell, Hellgrau, Grau, Schwarz (das bisherige Dunkel) und Dunkelblau | 1.24.0 |
| G8 | ⚙ Einstellungen: Sprache, Design und Ordner an einer Stelle, auch im Anfänger-Modus | 1.25.0 |
| F6 | Anfänger-Modus: getippter Text bleibt beim Wechsel der Stufe und beim Schließen erhalten | 1.25.1 |
| G12 | Absturzbericht: alte Einträge löschen, Version bei jedem Programmfehler | 1.26.0 |
| G13 | Beta oder öffentliche Fassung aus dem Steam-Workshop: wählen, finden, getrennt vergleichen, Bericht und Discord-Schritte passend | 1.28.0 |
| G16 | Fehlersuche: 🗑 verwirft den offenen Fall, 🗄 archiviert; Mod-Version gleich nach dem Start | 1.28.1 |
| G18 | Knöpfe, die nur ein Symbol zeigen, erklären sich beim Draufzeigen | 1.29.0 |
| G17 + E5 | Mehrere Bilder je Fall, Claude sieht alle; eine Zeile zeigt, was an die KI geht | 1.30.0 |
| G15 | Lokalisierung: Spalte „Im Spiel?“ für Bauteile und Sektionen ohne Text, mit Beleg aus Spielständen | 1.31.0 |
| G14 | Vorschläge schreiben, getrennt für Beta und öffentliche Fassung, erkennbar in „Meldungen“ | 1.32.0 |
| B5 | Fehlende Bilder und Icons der ganzen Mod, im Reiter „Events & Flags“ | 1.33.0 |
| Fehler | Nach dem Umschalten der Fassung bleibt die alte Mod-Version stehen | 1.33.1 |
| G24 | Suche für die lokale KI: Auftrag mit durchsuchen, Fundstellen besser verteilen | 1.34.0 |
| G25 | Lokale KI sagt „Belege fehlen“, statt ohne Beleg zu raten | 1.35.0 |
| G20 | Bugreport: Einzelspieler oder Mehrspieler auswählen | 1.36.0 |
| G22 + G23 | Vorschläge leichter finden, Thread, mehrere Einnahmen; Tags im öffentlichen Forum | 1.37.0 |
| G21 | „Im Spiel?“: zeigen und auswählen, aus welchem Spielstand der Beleg kommt | 1.38.0 |
| G19 | Debug-Ordner im Werkzeug aufräumen | 1.39.0 |
| G26 | Lokale KI darf selbst suchen und lesen, auch mit denkenden Modellen | 1.40.0 |
| G28 | Lokale KI: erst nachsehen, dann behaupten; das eigene „BESTÄTIGT“ zählt ohne Nachsehen nicht | 1.41.0 |
| G32 | „Nur neue“: leere Liste erklären, falsche Vergleichsstände übergehen | 1.41.1 |

### Zu B7 und G2: Welche Sprachen gibt es?

Die Beta (46479a94) enthält sieben Sprachen. Gezählt sind 33.667 englische Sätze aus den `STH_…`-Dateien und wie viele davon in der
anderen Sprache einen abweichenden Text haben. Gleicher Text heißt fast immer: nicht übersetzt. Ob ein abweichender Text gut oder
aktuell ist, sagt die Zahl nicht.

| Sprache | Text weicht vom Englischen ab |
|---|---|
| Russisch | 98 % |
| Deutsch | 95 % |
| Spanisch | 54 % |
| Französisch | 49 % |
| Polnisch | 21 % |
| Portugiesisch (Brasilien) | 21 % |

Nach Spocks Regel, dass sich die Sprachen des Werkzeugs nach den gepflegten Übersetzungen richten, wäre **Russisch** die nächste,
danach Spanisch und Französisch. Vorher klären: Wer pflegt die russische Fassung, und kann jemand die Texte des Werkzeugs gegenlesen?

### Zu G6: Fallordner

- **Anlass:** Claude im Werkzeug meldete, dass der Spielstand außerhalb der Ordner liegt, die er lesen darf. Er bekommt bisher nur die
  Zusammenfassung des Werkzeugs. Den Paketordner gibt es erst am Ende.
- **Wunsch von Spock:** Der Ordner entsteht schon, wenn ein Bild oder Spielstand dazukommt. Die KI darf ihn lesen.
- **Kopieren allein reicht nicht:** Eine `.sav` ist ein gepacktes Archiv, das Claude mit `Read`, `Grep` und `Glob` nicht öffnen kann.
  Das Werkzeug müsste den `gamestate` entpackt dazulegen. Im geprüften Fall sind das rund 150 MB je Spielstand, also später wieder aufräumen.
- **Vorschlag dazu (Claude für Spock):** Nennt ein Fall Technologien, schaut das Werkzeug selbst im Spielstand nach, ob sie erforscht sind,
  und gibt das als gesicherten Befund mit.

### Zu G13: Öffentliche Fassung aus dem Steam-Workshop

**Wunsch von Spock:** Auch wer die normale Mod spielt, soll Fehler melden können. Dafür gibt es ein eigenes Bug-Forum.

- **Ort:** `…\steamapps\workshop\content\281990\688086068`. 281990 ist die Nummer von Stellaris bei Steam, 688086068 die von STNH. Beide sind
  bei allen gleich. Nur der Teil davor hängt davon ab, wo die Steam-Bibliothek liegt.
- **Geht schon** (mit 1.25.0 an der Workshop-Fassung vom Dezember geprüft): Sie wird als STNH erkannt, die Mod-Version wird gelesen
  (`NHV 1226 The Undiscovered Country - (287b59)`), die Spielversion auch. Lokalisierung und Skripte lassen sich lesen. Laut `locate.py` findet
  das Werkzeug den Ordner über die `.mod`-Dateien, auch in anderen Steam-Bibliotheken.
- **Fehlt:**
  - Auswahl „Beta / öffentliche Fassung“. Sind beide da, nimmt das Werkzeug heute immer die Beta.
  - Den Ordner auch direkt in den Steam-Bibliotheken suchen, falls die `.mod`-Datei fehlt.
  - Hinweis, wenn Spiel und Mod nicht zusammenpassen. Die Mod nennt ihre Spielversion in `descriptor.mod` (`supported_version`).
  - Im Workshop gibt es keinen Git-Verlauf. „Spielstand begonnen mit“, „Mod-Versionen“ und „Bitte nachtesten“ gehen dort nicht und sollten
    das verständlich sagen oder ausgeblendet sein.
  - Texte, die fest vom Beta-Forum sprechen.
- **Wohin auf Discord:** Fehler nach [stnh_bugs_forum](https://discord.com/channels/265897918752489472/1086291862945546300), Fragen dazu nach
  [stnh_bugs_chat](https://discord.com/channels/265897918752489472/280988075331682304).
- **Entschieden (Spock, 24.12.2026):** Das öffentliche Forum hat keine Vorlage. Der Bericht sieht dort genauso aus wie im Beta-Forum.

### Zu G14: Vorschläge

**Wunsch von Spock:** Beim Spielen fallen auch Dinge auf, die kein Fehler sind, z. B. zu hohe Unterhaltskosten. Beta-Tester und
normale Spieler sind dabei getrennt zu halten, jeder Vorschlag geht in den Kanal seiner Fassung.

- **Wohin auf Discord:** öffentlich nach [stnh_suggestions](https://discord.com/channels/265897918752489472/322387354591428608), als Beta-Tester
  nach [stnh_beta_suggestions](https://discord.com/channels/265897918752489472/1094567094059814912).
- **Nach G13**, weil beide dieselbe Auswahl „Beta / öffentliche Fassung“ brauchen.
- **Vorschlag dazu (Claude für Spock):**
  - Beim neuen Fall wählen: „Fehler“ oder „Vorschlag“. Ein Vorschlag hat nur wenige Felder: Wie ist es jetzt? Was schlage ich vor? Warum?
  - Notizen über mehrere Tage sammeln und am Ende **einen** Beitrag daraus machen. Erledigtes lässt sich herausnehmen.
  - Zahlen aus dem Spielstand anbieten, z. B. Einnahmen je Rohstoff. Das Werkzeug liest sie schon.
  - Die Ampel verlangt bei Vorschlägen keine Schritte zum Nachstellen. „Bitte nachtesten“ gilt für sie nicht.

### Zu G15: Kommt das Bauteil im Spiel vor?

**Wunsch von Spock nach einem Gespräch mit G-Man:** Fehlt einer Waffe der Text, kann sie auch nur im Code stehen und gar nicht eingebaut
sein. Dann lohnt sich keine Meldung.

Ausprobiert mit der Beta 46479a94, dort haben 133 Bauteile weder englischen noch deutschen Text:

- **Bester Beleg: Spielstände.** In zwei Spielständen einer Undine-Partie kommen 23 der 133 in Schiffsdaten vor, z. B. `LARGE_ARC_PLASMA_5`
  und `LARGE_VULCAN_PHASER_5`. Diese Texte fehlen also wirklich im Spiel. Umgekehrt beweist ein fehlender Treffer nichts, eine Partie
  enthält nur rund 740 von 6.543 Bauteilen.
- **„Wird sonst nirgends genannt“ taugt nicht.** Das gilt auch für 4.866 der 6.543 Bauteile, denn das Spiel wählt sie selbst aus.
- **Technik verfolgen hilft wenig.** Bei keinem der 133 fand sich so ein Hinweis, dass es unbenutzt ist (versteckt, Technik fehlt, ist gesperrt oder
  wird nie angeboten). Nicht geprüft: ob es ein Schiff mit passendem Steckplatz gibt.
- **Vorschlag (Claude für Spock):** eine Spalte „Im Spiel?“ mit „ja, im Spielstand gesehen“, „vermutlich nicht“ und „unklar“, jeweils mit
  Begründung. Gesehenes über mehrere Spielstände sammeln. Nichts ausblenden, nur sortieren.

### Zum Fehler nach dem Umschalten

- **Beobachtet:** Nach dem Wechsel auf die öffentliche Fassung steht im Bericht „Report-Version: 46479a94“ (Beta) zusammen mit „Mod Edition: Public“. Oben
  erscheint „Neue Version 46479a94 der öffentlichen Fassung“. Nach einem Neustart stimmt alles. Bei Vorschlägen passiert dasselbe.
- **Gewünscht:** Ist noch nichts eingetragen, zeigt das Feld nach dem Umschalten sofort die Version der gewählten Fassung.
- **Ursache:** `set_edition` in `gui.py` ruft `set_folder` auf, bevor `var_mod` den neuen Ordner hat. `check_mod_version` liest darum noch den alten.

### Zu G19: Debug-Ordner aufräumen

**Wunsch von Spock:** Alte Fälle im Ordner `debug` im Werkzeug aufräumen können. Dort bleibt für jeden Fall ein Ordner liegen, auch für Testfälle und
für verworfene Fälle.

- **Vorschlag (Claude für Spock):** Liste mit Titel, Datum und Größe, mehrere auswählbar, nach einer Rückfrage in den Papierkorb. Ordner ohne
  zugehörigen Fall sind markiert. Der offene Fall lässt sich nicht löschen.

### Zu G20: Einzelspieler oder Mehrspieler

**Wunsch von Spock:** Im Bugreport auswählen, ob der Fehler im Einzelspieler oder im Mehrspieler auftrat.

- **Bezeichnung:** Deutsch „Einzelspieler“ und „Mehrspieler“, Englisch „Singleplayer“ und „Multiplayer“. Nicht mischen.
- **Im Mehrspieler ist die Entwicklerkonsole immer ausgeschaltet.** `debugtooltip` geht dort also nicht. `error.log` und `game.log` gibt es trotzdem.
- **Vorschlag (Claude für Spock):**
  - Bei Mehrspieler nichts verlangen und nichts empfehlen, was die Konsole braucht. Eine fehlende Event-ID ist dort kein Mangel. Stattdessen auf die Logs
    hinweisen.
  - Vorbelegen: Bei Spock beginnt der Ordner einer Mehrspieler-Partie mit `mp`. Ob das immer so ist, bitte prüfen.

### Zu G21: Aus welchem Spielstand?

**Wunsch von Spock:** Bei „ja, im Spielstand gesehen“ ist nicht klar, welcher Spielstand gemeint ist. Eine zusätzliche Spalte oder eine Auswahl mit den
letzten 10 Spielständen würde helfen.

- **Stand heute:** Der Name steht nur rechts bei der Fundstelle und im CSV-Export.

### Zu G22: Vorschläge

- **Leichter zu finden:** „💡 Neuer Vorschlag“ ist unter „Meldungen“ etwas versteckt.
- **Thread:** In beiden Kanälen lässt sich zu einem Beitrag ein Thread anlegen. Spock macht das, weil sich ein Vorschlag so besser verfolgen lässt. Das
  Werkzeug könnte diesen Schritt nennen.
- **Einnahmen aus Spielstand:** mehrere Rohstoffe auf einmal auswählen.

### Zu G23: Tags im öffentlichen Forum

`stnh_bugs_forum` hat laut Spock dieselben Tags wie das Beta-Forum. Statt „passende Tags setzen“ kann dort also auch „Open + Bereich“ stehen.

### Zu G24, G25 und G26: Warum die lokale KI oft danebenliegt

Geprüft an fünf lokalen Analysen, die Claude danach alle korrigiert hat (Modell `qwen3-coder:30b`):

- **Hauptursache: Die entscheidende Stelle fehlte im Prompt**, ganz oder teilweise. Beispiel: Warum lässt sich „Klasse M (Trocken)“ nicht in „Proto Bio-Masse“
  umwandeln? Nötig wäre `common/terraform/STNH_terraforming_links.txt` gewesen. Im Prompt standen stattdessen vier Dateien aus `common/name_lists`.
- **Warum die Suche das nicht fand:**
  - `start_bug_search` nimmt normale Wörter nur aus der Beschreibung. Aus dem Feld „Auftrag“ zählen nur exakte Schlüssel.
  - `search_script` behält höchstens 4 Stellen je Schlüssel, bei gleicher Wertung alphabetisch nach Datei. `pc_arid = {` in einer Namensliste zählt dabei
    als Definition. Auch mit dem Suchbegriff „Proto-Bio-Masse“ kommt die richtige Datei darum nicht hinein.
- **Schwäche des Modells:** Ohne Beleg rät es, statt das zu sagen. Einmal schlug es das Gegenteil von dem vor, was gefragt war.
- **Nicht die Ursache:** Der Kontext reicht (größter Prompt rund 21.800 von 32.768 Token), und das Modell lag immer ganz im Grafikspeicher. Q8 passt nicht auf 24 GB.

### Zu G28: Test der lokalen Modelle mit 1.40.0

Derselbe Fall (Terraforming, siehe oben) mit demselben Prompt auf Spocks PC. Beide Modelle lagen ganz im Grafikspeicher:

| | `qwen3-coder:30b` | `qwen3.8:27b` |
|---|---|---|
| Selbst nachgesehen | 0 Schritte | 11 Schritte |
| Ursache | falsch, erfundene fehlende Bedingung | richtig: kein Link mit `from = "pc_arid"` |
| Eigene Gegenprüfung | „BESTÄTIGT“, obwohl falsch | „BESTÄTIGT“, zu Recht |
| Dauer | 32 s | 131 s |

- **Die 0 Schritte sind kein Fehler im Werkzeug:** `qwen3-coder` bekam die Werkzeuge angeboten und hat sie nicht benutzt.
- **Vorschlag (Claude für Spock):**
  - Eine Analyse ohne einen einzigen Suchschritt gilt nicht. Das Werkzeug fordert einmal zum Nachsehen auf, danach heißt es „Belege fehlen“. Heute kommt
    diese Aufforderung nur, wenn das Modell von sich aus „Belege fehlen“ schreibt.
  - Behauptet die KI, dass etwas fehlt, muss sie danach gesucht haben.
  - „BESTÄTIGT“ durch dasselbe Modell zählt nur, wenn die Belege wirklich nachgesehen wurden.
  - `qwen3.8:27b` in Anleitung und Einrichtung empfehlen. Bisher ist das nur ein Fall, also weiter beobachten.
- **Zwei lokale Modelle im Wechsel (Frage von Spock):** eher nicht. Zusammen passen sie nicht in 24 GB, müssten also bei jedem Wechsel neu geladen werden, und
  das schwächere hat seinen eigenen Fehler bestätigt. Besser: `qwen3.8` analysiert, Claude prüft nur Unklares.

### Zu G29: Nummerierte Schritte

**Wunsch von Spock:** Die Stufen Fortgeschritten und Experte sind schwer zu verstehen. Ziffern von oben nach unten sollen zeigen, was zuerst kommt und was danach.

- **Vorschlag (Claude für Spock):** Überschriften in der Fehlersuche nummerieren: 1. Beschreiben, 2. Bilder und Spielstände, 3. Im Mod suchen, 4. Analysieren,
  5. Bugreport. Was man auslassen kann, heißt „optional“. Der nächste sinnvolle Schritt ist hervorgehoben. Anordnung und Funktionen bleiben, wie sie sind.

### Zu G30: Ähnliche Fehler suchen

**Wunsch von Spock:** Ist ein Fehler verstanden, soll das Werkzeug nach weiteren derselben Art suchen und für jeden geprüften Fund einen eigenen Entwurf anlegen.
Ein einziger Bericht mit allem wäre überladen. **Anlass:** Beim Borg-Event fehlte der Reichsname im Text. Ähnliche Lücken hat Spock bei der Spionage der Undine gesehen
(eigener Fall folgt).

- **Ausprobiert (Claude für Spock), Beta 46479a94, nur gelesen:** 67 Platzhalter in 120 englischen Texten der Mod werden weder irgendwo gespeichert noch in Texten des
  Grundspiels benutzt. Beispiele: `prisonerspecies` in `STH_dominion_flavour.200`, `vulcanleader` in `STH_vulcan_flavour.100`. Das ist ein **Verdacht, kein Beweis**:
  Namen können im Skript zusammengesetzt werden.
- **Grenze:** Die Texte der Undine-Spionage (`STH_espionage_mechanic.152` bis `.193`) benutzen `[From…]` und `[FromFrom…]`. Ob dort ein Name leer bleibt, hängt davon ab, wer
  das Event auslöst. Das findet nur, wer die Auslösekette verfolgt, also die KI.
- **Vorschlag (Claude für Spock):** Zuerst ohne KI eine Liste mit Verdachtsfällen, dann prüft die lokale KI jeden einzeln. Funde mit derselben Ursache kommen in **einen**
  Entwurf, sonst entstünden 13 Fälle für einen fehlenden Namen. Vorher zeigen, wie viele Entwürfe es werden. Sie sind als „automatisch gefunden“ erkennbar. Gemeldet wird
  nie von selbst.

### Zu G31: Mehrere Entwürfe nacheinander

**Wunsch von Spock:** Bei 5 bis 10 Entwürfen soll die lokale KI vorsortieren, bevor etwas an Claude geht. Danach alle übrigen mit einem Klick an Claude geben.

- **Einschätzung (Claude für Spock):** sinnvoll, vor allem zusammen mit G30. Claude liest je Fall mehrere hunderttausend Token, zum größten Teil aus dem Zwischenspeicher.
  Vorsortieren spart also spürbar.
- **Vorschlag:** In „Meldungen“ Entwürfe markieren, dann „Lokal analysieren“. Ergebnis je Fall: „belegt“, „unklar“ oder „Belege fehlen“. „Mit Claude analysieren“ nimmt
  nur die markierten, mit Rückfrage und Anzahl. Immer nur einer zur Zeit. Geht einer schief oder ist das Kontingent leer, bleiben die fertigen erhalten, und man
  macht später dort weiter.
- **Unterschied zu A5:** Die gestrichene Warteschlange betraf das Einfügen in Discord, nicht die Analyse.

### Zu G32: „Nur neue“

Spock hielt die leere Bilderliste für einen Fehler. Der Haken „Nur neue“ war von selbst gesetzt, und es gab nichts Neues. Ist die Liste nur deshalb leer, sollte das dort stehen,
mit einem Knopf „Alle zeigen“. Verglichen wurde außerdem mit `287b59` in der Beta: ein Rest des Umschalt-Fehlers vor 1.33.1 (`staende/bilder_287b59.json`).

### Zum Rest von G24

`STNH_terraforming_links.txt` steht jetzt im Prompt, aber mit dem Block `pc_proto_bio` nach `pc_bioworld` (Zeile 956). Entscheidend sind die vier Links **nach** `pc_proto_bio` ab
Zeile 975. Kommt ein gesuchter Schlüssel in einer Datei mehrfach vor, sollten wenigstens alle Zeilen mit Nummer dastehen.

### Zu G33: Status aus dem Bug-Forum

**Wunsch von Spock:** Falls das Werkzeug einmal an Discord angebunden wird, soll es erkennen, ob ein gemeldeter Fall angenommen, abgelehnt oder gelöst ist.

- **Einschätzung (Claude für Spock):** Ein Webhook kann nur schreiben, nicht lesen. Lesen könnte ein Bot, den das STNH-Team selbst auf seinem Server einrichtet, nur mit
  Leserechten für die Bug-Foren. Mit dem eigenen Benutzerkonto automatisch auszulesen verbietet Discord. Die Entscheidung liegt also beim Team.
- **Ohne Anbindung möglich:** In „Meldungen“ die gemeldeten Fälle nacheinander in Discord öffnen und den Status daneben mit einem Klick setzen.

### Zu G34: Zweiter Monitor

**Wunsch von Spock:** Wer mehr als einen Monitor hat, soll Teile des Werkzeugs auslagern können, um schneller zu arbeiten.

- **Vorschlag (Claude für Spock), vom Einfachen zum Aufwendigen:**
  1. Fenster merken sich Monitor, Lage und Größe. Fehlt der Monitor beim nächsten Start, kommen sie auf den Hauptmonitor zurück.
  2. „⧉ Eigenes Fenster“ für das, was man neben der Arbeit lesen will: KI-Analyse mit Fundstellen und die Vorschau des Bugreports. Als Vorbild gibt es schon das
     große Fenster für Rückfragen, das denselben Text spiegelt.
  3. Kleines Notizfenster zum Spielen: Text tippen, Bild aus der Zwischenablage, neuester Spielstand, „Als Entwurf speichern“. Das Spiel läuft auf dem einen
     Monitor, die Notiz auf dem anderen. Passt zu G31, weil dabei mehrere Entwürfe entstehen.
- **Offen:** Beim Klick auf den zweiten Monitor verkleinert sich ein Spiel im echten Vollbild möglicherweise. Mit „randloses Fenster“ prüfen.

### Zu G27: Erweitertes Logging der Mod

**Hinweis von Spock:** Die Beta hat einen erweiterten Logging-Modus. Man muss ihn im Spiel selbst einschalten, die Daten stehen dann in `game.log`.

- **In den Dateien gefunden:** Event `STH_policy.100` („Country game stats logging options“), normal oder ausführlich, alle 10 Jahre oder jedes Jahr. Im Spiel
  heißt der Eintrag „Advanced country data logging options.“
- **Mögliche Nutzung (Claude für Spock):** Werte über die Jahre für Vorschläge zur Balance auslesen. Noch nicht untersucht, noch nicht bauen.

### Zu G1: Andere KI

- Codex von OpenAI lässt sich ähnlich wie Claude Code aufrufen: `codex exec`, laut Dokumentation standardmäßig nur mit Leserechten.
  Die Anmeldung geht über ein ChatGPT-Konto. **Mit dem Werkzeug noch nicht getestet.**
- Vorschlag: eine Auswahl „KI: Claude / ChatGPT (Codex) / lokal / keine“. Angezeigt wird nur, was auf dem PC installiert ist.
- Für alle anderen gibt es schon „Prompt kopieren“: Text in eine beliebige KI einfügen.

### Noch zu testen

- Gekürzter Beitrag und Kurzfassung mit einer echten KI-Antwort
- „Nur neue“ bei den Log-Fehlern nach der nächsten Beta
- Anfänger-Modus mit einem neuen Tester (Spock sucht jemanden)
