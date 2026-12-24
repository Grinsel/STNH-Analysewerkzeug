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
| 1 | G18 | Knöpfe, die nur ein Symbol zeigen, erklären sich beim Draufzeigen mit der Maus | neu |
| 2 | G17 + E5 | Mehrere Bilder je Fall, Claude sieht alle; vor dem Aufruf steht da, was an die KI geht | neu |
| 3 | G15 | Lokalisierung: Gegenprobe, ob ein Bauteil ohne Text im Spiel überhaupt vorkommt | freigegeben, siehe unten |
| 4 | G14 | Neben Fehlern auch Vorschläge schreiben, getrennt für Beta-Tester und normale Spieler | freigegeben, siehe unten |
| 5 | B5 | Fehlende Bilder und Icons in der ganzen Mod | freigegeben |

### Später

| Punkt | Was | Stand |
|---|---|---|
| G2 | Werkzeug in weiteren Sprachen: Russisch, dann Spanisch und Französisch | neu, braucht G5 und je Sprache jemanden zum Gegenlesen |
| C2 | Vorlagen je Fehlerart | offen |
| G4 | Grafikkarte und Treiber, nur bei Grafikfehlern und Abstürzen | neu, zusammen mit C2 |
| G1 | Andere KI statt Claude, z. B. ChatGPT über Codex | neu |
| D3 | Übersicht nach dem Spielen | offen |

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

### Zu G1: Andere KI

- Codex von OpenAI lässt sich ähnlich wie Claude Code aufrufen: `codex exec`, laut Dokumentation standardmäßig nur mit Leserechten.
  Die Anmeldung geht über ein ChatGPT-Konto. **Mit dem Werkzeug noch nicht getestet.**
- Vorschlag: eine Auswahl „KI: Claude / ChatGPT (Codex) / lokal / keine“. Angezeigt wird nur, was auf dem PC installiert ist.
- Für alle anderen gibt es schon „Prompt kopieren“: Text in eine beliebige KI einfügen.

### Noch zu testen

- Gekürzter Beitrag und Kurzfassung mit einer echten KI-Antwort
- „Nur neue“ bei den Log-Fehlern nach der nächsten Beta
- Anfänger-Modus mit einem neuen Tester (Spock sucht jemanden)
