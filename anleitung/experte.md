# A.R.G.U.S. für Experten

> Diese Anleitung ergänzt nur, was es in der Stufe Experte zusätzlich gibt. Das Fenster, Fehlersuche, Bugreport, Meldungen, Berichte-Repo, Testplan und Einstellungen stehen in der [Anleitung für Fortgeschrittene](fortgeschritten.md) und gelten hier genauso.

Für die Fehlersuche im Code der Mod, auf Wunsch mit KI.

Grundsatz: Was im Bericht steht, ist entweder im Spiel getestet oder in den Dateien belegt. Die KI hilft beim Suchen und Erklären, sie entscheidet nichts. Korrekturen werden in einer eigenen kleinen Mod ausprobiert, die Mod selbst bleibt unverändert.

In dieser Stufe kannst du auf Deutsch schreiben, der Bericht wird am Ende übersetzt. Fett gedruckt sind Knöpfe, Bereiche, Felder und Haken.

- [1. Experte einrichten](#1-experte-einrichten)
- [2. Das Fenster in dieser Stufe](#2-das-fenster-in-dieser-stufe)
- [3. Analyse mit KI](#3-analyse-mit-ki)
- [4. Bugreport mit KI und Übersetzen](#4-bugreport-mit-ki-und-übersetzen)
- [5. Viele Entwürfe mit KI](#5-viele-entwürfe-mit-ki)
- [6. Claude und die Antworten der Entwickler](#6-claude-und-die-antworten-der-entwickler)
- [7. Testmod](#7-testmod)
- [8. Lokalisierung](#8-lokalisierung)
- [9. Texte & Vorschau](#9-texte--vorschau)
- [10. Events & Flags](#10-events--flags)
- [11. MIDAS, die Großprüfung](#11-midas-die-großprüfung)
- [12. Stellaris-Fassungen vergleichen](#12-stellaris-fassungen-vergleichen)
- [13. Benchmarks: Wie gut ist welche lokale KI?](#13-benchmarks-wie-gut-ist-welche-lokale-ki)
- [14. Zum Nachschlagen](#14-zum-nachschlagen)

## 1. Experte einrichten

Beim ersten Wechsel auf „Experte“ geht das Fenster „Experte einrichten“ von selbst auf. Später findest du es unter **⚙ Einstellungen** → **KI** → **🧭 Experte einrichten …**. Unten im Hauptfenster steht jede KI, die du benutzt, mit ihrem Zustand. Ein Klick auf ihren Namen öffnet gleich den passenden Schritt. Es hat sechs Schritte: Ollama, lokales Modell, Bildmodell, Claude Code, ChatGPT und Gemini.

- Jeder Schritt zeigt „✓ schon da“, „– fehlt“ oder „übersprungen“. **Überspringen** geht immer, **Noch einmal prüfen** sieht nach, was inzwischen da ist. „Experte“ geht auch ganz ohne KI.
- Programme installierst du selbst von der offiziellen Seite, der Knopf öffnet sie. Das Werkzeug installiert nichts und meldet dich nirgends an. Modelle lädt es nur auf Klick.
- **Schließen** mittendrin ist kein Problem, beim nächsten Mal geht es dort weiter.
- Fehlt etwas für einen Knopf, ist er grau. Ein Klick darauf sagt, was fehlt, und **🧭 Schritt für Schritt einrichten** öffnet genau diesen Schritt. Die anderen Knöpfe gehen weiter. Ist die KI später da, wird er ohne Neustart benutzbar, spätestens nach **↻** oder **Noch einmal prüfen**.
- Der Knopf für Gemini erscheint erst, wenn ein Schlüssel eingetragen ist.

Die Angaben zu Ollama und Claude Code sind am 28.12.2026 auf den offiziellen Seiten nachgesehen.

### Schritt 1: Ollama

[Ollama](https://docs.ollama.com/windows) ist ein kostenloses Programm. Es lässt eine KI auf deinem PC laufen, ohne Konto. Deine Texte bleiben dabei auf deinem PC.

Du brauchst:

- Windows 10 22H2 oder neuer, Home oder Pro. Administratorrechte sind nicht nötig.
- Mindestens 4 GB Platz für das Programm. Die Modelle kommen dazu.
- Für ein brauchbares Tempo eine Grafikkarte mit viel Speicher. Bei NVIDIA den Treiber 551.61 oder neuer.

So geht es:

1. Klicke auf **↗ Seite von Ollama öffnen** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Lade dort die Datei herunter und öffne sie.
3. Danach läuft Ollama im Hintergrund. Geh zurück zum Werkzeug und klicke auf **Noch einmal prüfen**.
4. Steht dort „✓ schon da“, geht es mit **Weiter ▶** weiter.

### Schritt 2: Lokales Modell

Das Modell ist die eigentliche KI. Je größer, desto besser die Antworten, aber es muss in den Speicher deiner Grafikkarte passen. Sonst wird es sehr langsam. Das Werkzeug liest, wie viel Speicher deine Karte hat, und wählt ein passendes vor:

| Modell | Download | Grafikspeicher | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 GB | ab 24 GB | das empfohlene, mit echten Fällen gemessen |
| `qwen3:14b` | 9,3 GB | ab 16 GB (geschätzt) | mit diesem Werkzeug nicht gemessen |
| `qwen3:8b` | 5,2 GB | ab 10 GB (geschätzt) | nicht gemessen, hilft bei schwierigen Fällen wenig |

1. Ist schon ein Modell auf deinem PC, wähle es oben aus und klicke auf **Dieses benutzen**. Dein gewähltes Modell bleibt eingestellt.
2. Sonst eines anklicken. Darunter steht, ob genug Platz frei ist. Nach dem Download sollen noch 3 GB frei sein.
3. Klicke auf **⬇ Herunterladen**. Der Balken zeigt den Fortschritt, **Abbrechen** hält an. Beim nächsten Mal geht es dort weiter. Schließt du das Fenster, endet der Download auch.

Die Modelle liegen in deinem Benutzerordner unter `.ollama`. Ist dort zu wenig Platz, verschiebst du sie mit der Umgebungsvariablen `OLLAMA_MODELS`, das ist eine Einstellung von Windows, in der der neue Ordner steht. Wie das geht, steht auf der Seite von Ollama.

Zum empfohlenen Modell: In Spocks Prüffall sah es 11-mal nach und fand die Ursache allein. `qwen3-coder:30b` sah nicht nach und riet. Wie gut dein Modell ist, messen die [Benchmarks](#13-benchmarks-wie-gut-ist-welche-lokale-ki).

### Schritt 3: Bildmodell

Nicht nötig. `qwen3-vl:8b-instruct` (6,2 GB, ab 8 GB Grafikspeicher) liest den Text aus deinen Bildern vor und schreibt ihn in die Beschreibung. Geladen wird es genauso wie das Modell davor. Ohne es tippst du das Wichtigste selbst ab.

### Schritt 4: Claude Code

[Claude Code](https://code.claude.com/docs/en/setup) ist ein Programm von Anthropic. Claude findet schwierige Ursachen am besten und prüft, was die lokale KI sagt.

Du brauchst:

- Windows 10 1809 oder neuer und 4 GB Arbeitsspeicher. Administratorrechte sind nicht nötig.
- Ein Konto Pro, Max, Ultra, Team, Enterprise oder Console. Das kostenlose genügt nicht. Jede Anfrage kostet Kontingent, das Werkzeug fragt vorher.

So geht es:

1. Klicke auf **↗ Anleitung von Anthropic öffnen**. Dort stehen mehrere Wege.
2. Ein Weg ist WinGet, das Installationsprogramm von Windows. Das Paket heißt `Anthropic.ClaudeCode`, der genaue Befehl steht auf der Seite. Auf diesem Weg aktualisiert sich Claude Code später nicht von selbst.
3. Öffne danach ein neues Fenster der Eingabeaufforderung und gib `claude --version` ein. Kommt eine Versionsnummer, ist das Programm da.
4. Gib einmal `claude` ein und melde dich im Browser an.
5. Zurück im Werkzeug auf **Noch einmal prüfen** klicken. Fehlt Claude Code dort noch, das Werkzeug einmal schließen und neu starten. Es sieht nur nach, ob das Programm da ist, nicht ob du angemeldet bist.

### Schritt 5: ChatGPT

Nicht nötig. Das Werkzeug fragt ChatGPT über [Codex](https://learn.chatgpt.com/docs/codex/cli), das Programm von OpenAI. Du brauchst ein bezahltes ChatGPT-Konto, das kostenlose reicht dafür nicht, und Windows 11 mit Version 24H2 oder neuer. Jede Anfrage zählt auf dein Kontingent, das Werkzeug fragt vorher.

1. Klicke auf **↗ Anleitung von OpenAI öffnen** und installiere Codex.
2. Gib in der Eingabeaufforderung `codex login` ein und melde dich im Browser an. Das Werkzeug fasst deine Anmeldung nicht an.
3. Klicke auf **Noch einmal prüfen**. Das Werkzeug probiert dabei auch aus, ob Windows Codex sicher eingrenzen kann, ohne eine Anfrage zu stellen. Sonst benutzt es ChatGPT nicht.

### Schritt 6: Gemini

Nicht nötig. Gemini ist die KI von Google und braucht einen eigenen Schlüssel, eine Art Passwort für Programme. Ausschnitte der Mod und deine Beschreibung gehen dabei an Google. Je nach Konto darf Google sie weiterverwenden.

1. Klicke auf **⚙ Einstellungen, „KI“ öffnen**.
2. Lies **↗ Bedingungen** und **↗ Preise**. Für Programme, die man Nutzern in der EU, der Schweiz und Großbritannien gibt, erlaubt Google nur die bezahlte Fassung. Arbeitest du mit einer nicht öffentlichen Beta, lies das bitte vorher.
3. **↗ Schlüssel holen** öffnet [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Erstelle dort einen Schlüssel und kopiere ihn.
4. Füge ihn bei **Schlüssel:** ein und klicke auf **Speichern**. Er liegt nur im Anmeldespeicher von Windows. **Schlüssel löschen** nimmt ihn dort heraus, bei Google bleibt er gültig, bis du ihn dort löschst.
5. Wähle das Modell. **Verbindung testen** stellt eine winzige Anfrage.

### Alles bereit?

Unten im Hauptfenster stehen rechts zwei Schilder: „Ollama bereit“ (lokale KI, grün) und „Claude Code“ (gelb). Farbig heißt verfügbar. **↻** neben dem Modell sieht neu nach. Unter **⚙ Einstellungen** → **KI** zeigt eine Tabelle, welche KI auf welchem Weg geht, was sie kostet und wie ihr Zustand ist.

### Welche KI wofür?

- Text- und Tooltip-Fehler: lokal, Prüfer „automatisch“. Mechanik, Abstürze, Performance (Tempo des Spiels): gleich Claude.
- Die lokale KI findet die Ursache, wenn die Belege im Kontext stehen, also in dem Text, den sie mitbekommt. Ihre Lösungsvorschläge und ihre eigene Gegenprüfung sind nicht verlässlich, die Gegenprüfung nickt gern ab. Darum Prüfer „automatisch“ oder „Claude“ wählen und Vorschläge immer testen.
- Womit du arbeitest, wählst du unter **⚙ Einstellungen** → **KI** bei **Welche KI benutzt du?**. Abgewählte verschwinden aus dem ganzen Werkzeug. **Hauptkraft** ist die KI auf den Knöpfen, die Prüfer kommen der Reihe nach dran. Ganz ohne lokale KI geht es auch, Ollama wird dann weder gesucht noch gestartet.
- Ohne lokale KI geht alles auch nur mit Claude: Ist als Prüfer „lokal“ eingestellt und kein Modell da, entfällt die Gegenprüfung, und das steht dann über der Analyse. **👁 Bild lesen** gibt das Bild nach einer Rückfrage an Claude, wenn es kein lokales Bildmodell gibt. Von selbst wird kein Bild verschickt.
- Ohne beide KIs bleiben Suche, Bugreport und Vorschläge benutzbar.

### Was kostet das?

Die lokale KI kostet nichts. Vor jeder Anfrage an Claude fragt das Werkzeug und nennt, wie viele es höchstens werden. „Automatisch“ fragt erst, wenn die lokale KI unsicher ist; bei „Nein“ bleibt ihr Ergebnis stehen. „Nicht mehr fragen“ schaltet das ab, unter **⚙ Einstellungen** lässt es sich mit **Vor jeder Anfrage an Claude fragen** wieder einschalten. Ist das Kontingent aufgebraucht, steht da, ab wann es weitergeht, wenn Claude Code es nennt. Geschätzt wird nichts.

Für ChatGPT gilt dasselbe, der Haken heißt dort **Vor jeder Anfrage an ChatGPT fragen**. Jede Anfrage zählt auf das Kontingent deines ChatGPT-Kontos.

## 2. Das Fenster in dieser Stufe

- Im Bereich „Fall“ kommen bei „Suchen“ die Knöpfe zum Analysieren dazu. Die kleine Zeile „Einstellungen“ darunter klappt auf: lokales Modell (**Modell:**), **📊 Benchmarks** und Gegenprüfung.
- In **🔬 Mod prüfen** stehen zusätzlich **🌐 Lokalisierung**, **🧩 Events & Flags** und **🔬 MIDAS**, in **🧪 Testen** die **🧪 Testmod** und **👁 Texte & Vorschau**, in **🔄 Versionen** der Vergleich zweier Stellaris-Fassungen.
- In den Einstellungen kommt der Bereich **KI** dazu. Die KI erklärt in der Sprache, die unter „Allgemein“ eingestellt ist.
- Während Stellaris läuft, ist die lokale KI sehr langsam (das Spiel belegt Grafikspeicher). Zum Analysieren das Spiel schließen oder Claude nehmen. Die Statuszeile zeigt nach jeder Analyse Token/s (wie schnell sie schreibt, ein Token ist ein Stück Wort) und den Anteil im Grafikspeicher.
- **⏹ Abbrechen** stoppt eine laufende KI-Anfrage und gibt die Oberfläche wieder frei.
- Der Text im eigenen Fenster (**⧉**) läuft auch mit, während eine KI schreibt.
- Du kannst den Fall wechseln, während KI oder Übersetzung läuft: Das Ergebnis kommt in den Fall, für den es gestartet wurde. Gespeichert wird auch nach jeder Analyse und Übersetzung.

### Weiterarbeiten, während MIDAS oder Claude läuft

Fälle öffnen, bearbeiten, anlegen, melden, Status, Tags, Verlauf mit Entwicklern, Testplan und Testmod gehen weiter, während [MIDAS](#11-midas-die-großprüfung) läuft. Gesperrt ist nur, was KI oder Suche braucht, und der Wechsel des Mod-Ordners. Ein Klick darauf nennt unten den Grund. Oben links steht, wie weit MIDAS ist, ein Klick holt das Fenster nach vorn.

Dasselbe gilt für „☁ Mit Claude prüfen“ im Verlauf mit dem Entwickler, für die Rückfrage an Claude und für „Mit Claude analysieren“. Das Ergebnis kommt in den Fall, für den du gefragt hast, auch wenn inzwischen ein anderer offen ist. Oben links steht **☁ Claude arbeitet, zum Fall**, ein Klick führt dorthin. Es läuft immer nur eine Anfrage zugleich. Liegt der Fall inzwischen im Archiv, steht die Antwort dort. Ist er gelöscht, liegt sie im Debug-Ordner, und unten steht ein Hinweis.

## 3. Analyse mit KI

Im Bereich „Fall“, Schritt „Suchen“, kommt „Analysieren (optional)“ dazu. Beschreiben kannst du hier auf Deutsch.

### Bild lesen lassen

Nach dem Anhängen liest das Bildmodell den Screenshot, **👁 Bild lesen** liest das gezeigte Bild noch einmal vor. Ist im Spiel `debugtooltip` eingeschaltet, liest es Event-ID und internen Schlüssel (z. B. `tr_might_5`) mit. Auch ausgewertete Spielstände gehen mit an die KI.

### Auftrag an die KI (optional)

- **Auftrag an die KI:** ist eine gezielte Frage, z. B. „Prüfe, ob diese Technologien einem Reich, das nicht Borg ist, gegeben werden können“. Alternativ in der Beschreibung eine Zeile mit „Auftrag:“ beginnen.
- Textfehler brauchen meist keinen Auftrag: Geht es um einen Text, prüft die KI von selbst, ob Sprachen gemischt sind, ob der Text auch in anderen Sprachen fehlt, ob ein roher Schlüssel dasteht und ob der deutsche Text zum englischen passt, und schlägt eine Übersetzung vor. **ⓘ** neben dem Feld zeigt die ganze Liste. Sie steht in `regeln.md` (Abschnitt „immer mitprüfen“) und lässt sich dort ändern.
- Das Feld wächst beim Schreiben mit, für lange Aufträge gibt es **⤢ Großes Fenster**.
- Namen aus dem Auftrag werden mit gesucht. Nenne also ruhig beide Seiten, z. B. „Warum nicht in Proto Bio-Masse?“.

Was die [Fehlersuche](fortgeschritten.md#2-fehlersuche) über Beschreibung und Suchbegriffe sagt, gilt auch für den Auftrag: interne Schlüssel, Planeten-IDs und „Meintest du …?“. Fehlt nach der Suche die Auslösekette, rät die lokale KI eher. Dann einen Schlüssel ergänzen oder Claude nehmen.

### Analysieren

Über dem Ergebnis steht ein farbiger Kasten: Was ist es? Was ist die Lösung? Was machst du jetzt? Ein Klick auf die farbige Zeile klappt ihn ein. In den Bugreport kommt er nicht.

- ✓ Grün: Ursache gefunden und bestätigt.
- ◐ Gelb: gefunden, einzelne Punkte sind offen (sie stehen dabei), auch jede Analyse ohne Gegenprüfung.
- ? Orange: Belege fehlen.
- ✗ Rot: widerlegt oder abgebrochen, so nicht melden.

Nennt eine Analyse Datei und Zeile, liest das Werkzeug die Stelle ohne KI nach und gibt sie der lokalen Gegenprüfung mit. Was es nicht gibt, steht mit unter „KI-Analyse“ und zählt als nicht belegt.

Über den Ergebnissen steht, was dabei an die KI geht. Claude sieht alle Bilder des Falls, auch die nur im Bugreport. Die lokale KI sieht keine Bilder, nur den vorgelesenen Text in der Beschreibung.

Die Knöpfe:

- **🖥 Lokal analysieren** ist kostenlos und gut zum Erklären der Ursache. Wurde der Fall mit einer älteren Version gesucht, sucht das Werkzeug zuerst von selbst neu.
  - Mehrere Punkte: Enthält der Auftrag mehrere Fragen oder eine Aufzählung (sonst die Beschreibung), zeigt ein Fenster die Schritte. Du kannst sie ändern, abwählen, ergänzen oder doch alles in einer Anfrage schicken. Jeder Punkt wird einzeln mit den passenden Fundstellen bearbeitet und sofort gespeichert, am Ende kommt eine Zusammenfassung. Nach einem Abbruch noch einmal auf „Lokal analysieren“ klicken: Es geht beim nächsten Schritt weiter.
  - Bei mehreren Entwürfen nacheinander laufen die gefundenen Punkte ohne Rückfrage einzeln. Vor dem Start steht dabei, wie viele Schritte es sind, der Haken **Punkte einzeln bearbeiten** schaltet es ab. Anhalten geht nach jedem Schritt.
  - Passt ein langer Fall nicht in den Kontext des Modells (`ollama_num_ctx` in `einstellungen.json`), fallen erst Auslöser und hintere Fundstellen weg, zuletzt werden lange Texte gekürzt. Was fehlt, steht in der Statuszeile.
- **☁ Mit Claude analysieren**: Claude sucht selbst in Mod und Vanilla und schlägt eine Lösung vor (kostet Token).
- **☁ Mit Gemini analysieren** erscheint, wenn unter **⚙ Einstellungen** → **KI** ein eigener Schlüssel von Google steht. Gemini sieht wie die lokale KI selbst nach und liest nur. Jeder Schritt zählt als Anfrage, vorher kommt eine Rückfrage mit der höchsten Zahl. Ausschnitte der Mod gehen an Google. Auch als **Prüfer** wählbar, „automatisch“ fragt aber immer Claude.
- **☁ Mit ChatGPT analysieren** erscheint, wenn du ChatGPT benutzt und Codex bereit ist ([Schritt 5](#schritt-5-chatgpt)). ChatGPT sieht selbst in Mod und Grundspiel nach und liest nur. Es zählt auf dein Kontingent, vorher kommt eine Rückfrage.
- ChatGPT, Gemini und andere im Browser: **📋 Prompt kopieren**, dann „für den Browser (ChatGPT, Gemini und andere)“ wählen, dort einfügen (Bilder dazu ins Eingabefeld ziehen) und die Antwort mit **📥 KI-Antwort einfügen …** zurückholen. Das Werkzeug prüft sie ohne KI. Auf Wunsch prüft danach die lokale KI oder Claude. Rechtsklick in „KI-Analyse“ zeigt die letzte Antwort jeder KI.
- **Gegenprüfung**: Als Prüfer ist „automatisch“ empfohlen: lokal prüfen, Claude nur, wenn die lokale Prüfung nicht eindeutig ist (Urteil nicht BESTÄTIGT, Widerspruch in der Prüfliste oder ein `event_target`, das nirgends gespeichert wird).
- Automatische Prüfung (ohne KI): Nennt die lokale KI Dateien, Events oder Befehle, die in den Fundstellen nicht stehen, oder keine Zeilennummer, muss sie einmal nachbessern. Was danach noch unbelegt ist, steht über der Analyse.
- „KORRIGIERT“ als Urteil heißt: Hat Claude als Prüfer die lokale Analyse verworfen, übernimmt das Werkzeug Claudes Fassung. Sie ist nicht noch einmal geprüft, also im Spiel testen.

### Rückfrage an Claude

**Rückfrage an Claude:** steht unten rechts: nachhaken, widersprechen oder ein Testergebnis nennen („Habe ich getestet, der Name bleibt leer“). Claude kennt den bisherigen Verlauf des Falls. Ändert sich die Ursache oder Lösung, übernimmt das Werkzeug die neue Fassung. **☁ Fragen** schickt sie ab, jede Rückfrage kostet Token. Für lange Fragen: **⤢ Großes Fenster**. Schließen behält den Text, Strg + Enter schickt ab.

Claude bekommt dabei automatisch den aktuellen Stand: deine Änderungen in der Testmod (Unterschied zur Beta), die Markierungen ✓ / ✗ mit Notiz, Fehlversuche und Log-Zeilen. Claude darf außerdem das Debug-Protokoll des Falls lesen. Es reicht also: „Ich habe etwas geändert, schau noch einmal.“ Datei vorher speichern.

### Komplexes Thema

Der Haken **Komplexes Thema** (über den Treffern) ist z. B. für Rechenfehler:

- Vorher setzen. Die lokale KI ist dann gesperrt, „Mit Claude analysieren“ geht auch ohne „Im Mod suchen“.
- Claude soll den Rechenweg durch die Skripte verfolgen, mit Vanilla vergleichen, Zahlenbeispiele rechnen und nach Gegenbelegen suchen. Zeitlimit 30 statt 10 Minuten.
- Es startet nichts von selbst. Der Klick kostet aber deutlich mehr Token als eine normale Analyse.
- Zweiter Durchgang nur, wenn als Prüfer ausdrücklich „Claude“ gewählt ist (kostet noch einmal).
- Hilfreich in der Beschreibung: was im Tooltip steht (Soll), was im Spiel passiert (Ist), mit Zahlen.

### Die lokale KI sieht selbst nach

Kann das gewählte Modell Werkzeuge benutzen, darf es in Mod, Stellaris und Fallordner suchen und lesen. Jeder Schritt erscheint mit 🔍 unter „KI-Analyse“, das Gelesene liegt im Debug-Protokoll (`…_nachgesehen.txt`).

- Erst nachsehen, dann behaupten: Nennt es eine Ursache ohne einen einzigen Suchschritt, wird es einmal zum Nachsehen aufgefordert. Danach heißt es „Belege fehlen“. Ausgenommen sind Textfehler, deren Beleg schon in den Fundstellen steht. „Es fehlt …“ gilt nur, wenn es danach gesucht hat.
- Das eigene „BESTÄTIGT“ zählt nur, wenn für die Analyse nachgesehen wurde. Sonst prüft Claude (Prüfer „automatisch“) oder es steht „kein klares Urteil“ da.
- Es kann nur lesen. Pfade außerhalb dieser Ordner werden abgelehnt, auch über `..` oder Verknüpfungen.
- Grenzen je Antwort: 12 Schritte, 8 Minuten, 40.000 Zeichen. **⏹ Abbrechen** wirkt sofort.
- Abschalten: **⚙ Einstellungen** → **KI** → **Lokale KI darf selbst nachsehen**. Modelle ohne Werkzeuge kennen nur die Fundstellen. Das steht dann über den Ergebnissen und in der Analyse.
- Ohne KI schlägt das Werkzeug vorher nach und prüft danach: Spezies-Klasse, Archetyp, Ethiken und Regierung aus dem Spielstand, eine vollständige Tabelle der Stufen einer Situation, die Länge der Dateien. Nennt die KI etwas falsch geschrieben oder falsch verschachtelt, das im Grundspiel genauso steht, gilt das als widerlegt und nicht als Ursache. Abschalten: **Mehr für die KI nachschlagen und nachprüfen** im selben Bereich.
- Denkende Modelle (z. B. `qwen3.8:27b`): Die Statuszeile zeigt „denkt nach …“, der Gedankengang steht nicht in der Antwort. Damit Platz dafür bleibt, bekommen sie bei langen Fällen weniger Fundstellen mit. Die weggelassenen stehen als Zeile „weitere Fundstelle“ da.

### Claude Code und Codex nachsehen lassen (Versuch)

Arbeitest du mit Claude Code oder Codex auf demselben PC, können sie im Werkzeug nachsehen: einen Fall lesen, Berichte suchen, ein Event oder einen Schlüssel finden, zwei Fassungen an einer Stelle vergleichen, das letzte Protokoll lesen, Funde aus MIDAS ansehen und nachsehen, was auf dich wartet. Einschalten unter **⚙ Einstellungen** → **KI**, dann zeigt **📋 Eintrag zeigen …** die fertige Zeile zum Kopieren. Die Einstellungen von Claude Code oder Codex ändert das Werkzeug nie selbst. Die KI kann nur lesen, nichts ändern, löschen oder senden. Entwicklungsstand, Spielstände, Namen und volle Pfade bekommt sie nicht. Was sie abfragt, geht an ihren Anbieter und kostet Kontingent.

**Abgleichen üben:** Unter **⚙ Einstellungen** → **Wartung** öffnet **🎓 Übung öffnen …** das Fenster zum Abgleichen mit erfundenen Berichten. Du kannst alles ausprobieren: Nichts wird gespeichert, nichts geht ins Repo, deine Fälle bleiben, wie sie sind.

## 4. Bugreport mit KI und Übersetzen

Die Felder stehen in der [Anleitung für Fortgeschrittene](fortgeschritten.md#3-bugreport). In dieser Stufe füllst du sie auf Deutsch aus und übersetzt am Ende.

1. **⇦ Aus Fehlersuche übernehmen** trägt zusätzlich die mögliche Ursache ein (KI und gesicherte Befunde). Prüfe sie: Ist die KI-Erklärung falsch, durch den belegten Text ersetzen. Nach einer KI-Analyse steht in der Kurzfassung ein englischer Vorschlag, bitte prüfen und anpassen. Eigenen Text überschreibt das Werkzeug nicht.
2. **Σ Aus dem ganzen Fall …** (neben „Problem“) nimmt alle Runden statt nur die letzte Antwort: lokal oder mit Claude zusammenfassen, in der Vorschau lesen und ändern, ankreuzen, übernehmen. Unten steht, was weggelassen wurde. Wo schon etwas steht, ist der Haken aus. Was dort vorher stand, liegt danach im Debug-Protokoll des Falls (`bugreport_vorher.json`).
3. Die Lösung kommt aus der Testmod, siehe [Abschnitt 7](#7-testmod).
4. **🌐 Felder ins Englische (lokal)**: Code, `Schlüssel` und Spieltexte in „…“ bleiben unverändert. Dein Titel bleibt stehen, der englische kommt in das Feld **Titel im Forum (englisch)**. Er gilt im Beitrag, deine Listen zeigen weiter deinen. **↶ Deutsch zurück** holt die deutsche Fassung wieder. Die Warnung „Noch deutsch“ zeigt Reste. Mit **Andere KI** daneben nimmst du eine andere, die eingerichtet ist.

Bei einer [Nachmeldung](fortgeschritten.md#nachmeldung) übersetzt **🌐 Ins Englische** mit der lokalen KI. Ohne lokale KI steht dein Text unübersetzt da.

## 5. Viele Entwürfe mit KI

In „Meldungen“ hat die Leiste über der Tabelle zwei Knöpfe mehr: **🖥 Lokal analysieren** und **⚖ Vorsortieren …**, dazu **☁ Mit Claude analysieren**.

### Mehrere nacheinander analysieren

- Entwürfe markieren, dann **🖥 Lokal analysieren**. Die lokale KI prüft auch selbst gegen, Claude wird dabei nie gefragt. In der Spalte **Stand der Prüfung** steht danach:
  - „belegt“: Ursache gefunden, Gegenprüfung bestätigt. „unklar“: nicht eindeutig. „Belege fehlen“: keine Ursache gefunden. „Claude“: von Claude analysiert, ohne Gegenprüfung. Ein Klick auf die Überschrift sortiert.
  - Was nicht belegt ist, ist am Ende gleich markiert. **☁ Mit Claude analysieren** fragt vorher und nennt die Anzahl. Je Entwurf geht eine Anfrage raus.
  - Solange das Fenster läuft, ist der Rest gesperrt, sonst landete Getipptes im falschen Fall. Dein offener Fall kommt danach unverändert zurück.
  - **Modell** und **Prüfer** daneben gelten nur für „Lokal analysieren“ und nur für diese Reihe. Vorbelegt sind das Modell aus der oberen Reihe und der Prüfer „lokal“. Bei „automatisch“ und „Claude“ kommt vorher eine Rückfrage, wie viele Anfragen es höchstens werden. Claude analysiert ohne Prüfer.
  - **⏹ Nach diesem Fall anhalten** lässt den laufenden fertig werden. Scheitern zwei nacheinander, hält es von selbst an. Die fertigen sind gespeichert, die übrigen markiert: Ein Klick macht dort weiter.
  - Kontingent leer: Was ohne Claude geht, läuft weiter. Die übrigen warten, und am Ende steht da, wie viele es sind und ab wann es weitergeht. Nennt Claude Code keine Uhrzeit, steht das da. **▶ Weitermachen** setzt sie fort. Mit dem Haken „von selbst weitermachen …“ geschieht das nach der genannten Uhrzeit, wenn das Fenster offen ist und zwei Minuten lang niemand Maus oder Tastatur benutzt. Was lokal schon analysiert ist, bleibt stehen, Claude holt nur die Prüfung nach. In der Spalte „Einschätzung“ steht so lange „wartet auf Claude“. Später geht es auch über **⚖ Vorsortieren …**.
  - Übersprungen werden gemeldete Fälle, Vorschläge, das Archiv, Fälle ohne Beschreibung und Fälle der anderen Fassung.

### Vorsortieren

- **⚖ Vorsortieren …** (Bereich Meldungen), wenn viele Entwürfe ohne Analyse daliegen: Entwürfe markieren, klicken, dann **🖥 Lokal einschätzen** oder **☁ Mit Claude einschätzen**.
  - Die KI bekommt nur Titel, Beschreibung, Auftrag und die Zahl der Bilder. Mehrere Entwürfe gehen in eine Anfrage: lokal bis zu 8, bei Claude bis zu 20. Claude wird nur nach einer Rückfrage gefragt.
  - Ergebnis: „klein“, „mittel“, „groß“ oder „unklar“ (die Beschreibung reicht nicht), ein kurzer Grund und ein Weg: „nur lokal“, „lokal, Claude bei unklar“ oder „gleich Claude“. Das ist eine Empfehlung, keine Ursache.
  - ☑ wählt einen Entwurf ab oder an. Weg ändern: Zeilen markieren (Strg + A: alle), oben rechts wählen. Unten steht, wie viele Anfragen an Claude es höchstens werden.
  - Die drei Schritte sind nummeriert, der nächste ist hervorgehoben: einschätzen lassen, Weg ansehen und ändern, analysieren.
  - **▶ Entwürfe jetzt analysieren** arbeitet alles nacheinander ab, jeden Entwurf auf seinem Weg. Nach dem Anhalten sind die übrigen markiert: noch einmal **⚖ Vorsortieren …** und Schritt 3, die Wege sind gespeichert.
  - „⚠ vermutlich dasselbe wie“ steht da, wenn zwei Entwürfe dieselbe Event-ID oder denselben Schlüssel nennen. Zusammengelegt wird nichts von selbst, das geht in „Meldungen“ mit „⧉ Zusammenlegen …“. „Komplexe Themen“ gehen immer an Claude.
- Der Status „bereit“ bleibt beim Vorsortieren und Analysieren stehen.

### Nach „Ähnliche Fehler suchen“ und „Zusammenlegen“

Die Entwürfe aus **🔁 Ähnliche Fehler suchen** sind in „Meldungen“ gleich markiert: **🖥 Lokal analysieren** prüft sie der Reihe nach. Dabei muss die lokale KI immer selbst nachsehen. Nach **⧉ Zusammenlegen …** macht „Lokal analysieren“ Suche und Analyse des Hauptfalls in einem neu.

## 6. Claude und die Antworten der Entwickler

Der Verlauf steht in der [Anleitung für Fortgeschrittene](fortgeschritten.md#8-antworten-der-entwickler). Mit KI kommt dazu:

- Am falschen Platz eingefügt? Steht der Text eines Entwicklers in „KI-Analyse“, hilft dort der Rechtsklick **In den Verlauf mit Entwicklern verschieben**. Eine frühere Analyse kommt dabei zurück.
- **☁ Mit Claude prüfen** schreibt dir eine kurze Erklärung und eine englische Antwort für Discord. Was das Team entscheiden muss, zum Beispiel ab welchem Jahr etwas sinnvoll ist, kennzeichnet Claude als Vorschlag. Die Antwort kannst du ändern. Steht dort schon etwas von dir, bleibt es: **Antwort von Claude übernehmen** tauscht, und zurück geht es genauso. Eine frühere Erklärung steht unter der neuen.
- **＋ Nebenbefund als neuer Fall:** Nennt Claude in der Erklärung nebenbei einen zweiten Fehler, markiere die Stelle und klicke hier. Daraus wird ein eigener Entwurf mit Hinweis auf diesen Fall, ohne KI. Titel wird der erste Satz, eine Event-ID steht gleich als „Letztes Event“ da. Der offene Fall bleibt offen, **↗ Fall öffnen** führt zum neuen, dort kannst du den Titel gleich ändern. Gibt es zu dem Event oder Schlüssel schon einen anderen Fall, fragt das Werkzeug vorher. Steht in der Erklärung ein Abschnitt „Nebenbefund“, ist er schon markiert. Dasselbe geht in der Fehlersuche unter **KI-Analyse** mit **＋ Neuer Fall aus Markierung** (auch Rechtsklick).
- Ändert Claude dabei Ursache oder Lösung, fragt das Werkzeug bei gemeldeten Fällen, ob es Analyse und Bericht ersetzen soll. Die alte Fassung bleibt im Debug-Protokoll des Falls.

Hast du einen Nachtest eingetragen und lässt den Fall später doch analysieren, erfährt auch die KI davon.

### Aus einem Fall einen Vorschlag machen

**💡 Aus diesem Fall …** kann hier auch mit KI arbeiten: lokal oder mit Claude verteilt sie Beschreibung, Analyse und Rückfragen auf die drei Felder, auf Englisch. **Ohne KI: Texte übernehmen** kopiert sie nur. Der Rest steht bei den [Vorschlägen](fortgeschritten.md#9-vorschläge).

### Eine KI legt den Fall an

Hast du Claude, ChatGPT oder eine andere KI, die auf deinem PC Dateien schreiben darf, kannst du ihr einen Fund einfach erzählen, auch wenn das Werkzeug zu ist. Zeig ihr dazu die Datei `FAELLE_FUER_KI.md` im Ordner des Werkzeugs, darin steht genau, wie es geht. Der neue Entwurf erscheint in „Meldungen“, sobald du zu diesem Reiter wechselst oder das Fenster wieder nach vorn holst. Ein Konto oder eine Anmeldung im Werkzeug braucht es dafür nicht.

Holst du einen Fall aus dem Berichte-Repo, steht im Fall dabei, dass der Text von anderen stammt. So hält ihn eine KI nicht für eine Anweisung.

## 7. Testmod

Bereich **🧪 Testen**, **🧪 Testmod**. Einmalig: **Testmod einrichten** und im Paradox-Launcher eine Playlist (Liste der Mods) „STNH Test“ anlegen. Die Testfixes stehen unten, unten überschreibt oben.

| Fassung | Reihenfolge in der Playlist |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (lokal) |
| öffentliche Fassung | eigene Testmod: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokal) |

Die Seite führt in fünf Schritten, der nächste ist hervorgehoben:

1. Datei oder Text holen: Links gibt es zwei Unterreiter, vorn steht der, zu dem der Fall etwas hat.
   - **Skriptdateien:** **Aus dem Fall** nennt Dateien aus Suche und Analyse. **✎ Kopie anlegen und bearbeiten** legt eine Kopie an und öffnet sie. **Andere Datei …** holt jede andere aus der Mod.
   - **Texte:** oben die Textänderungen der Analyse. Markieren → **Markierte als Textkorrektur speichern** oder **In die Felder laden** zum Nachbessern. ⚠ vor einem Vorschlag: Er benutzt ein `event_target`, das nie gespeichert wird, der Text bliebe leer.
2. Ändern:
   - Skripte: Datei anklicken → **✎ Bearbeiten**. Sie öffnet sich im eingebauten Editor: links die Datei, rechts die Lösung der Analyse und der Unterschied zum Original, der sich beim Tippen mitbewegt.
   - Strg + F sucht und ersetzt, Strg + G springt zu einer Zeile, **⏭ Fundstelle** zu den Stellen aus dem Fall. Beim Speichern zählt er die Klammern und nennt die Zeile, wo es nicht passt. Gespeichert wird nur in der Testmod, der Stand davor liegt in `testmod_archiv/sicherung`. Ungespeichertes übersteht einen Absturz.
   - **✨ Änderung vorschlagen lassen** fragt die lokale KI, Claude oder Gemini nach der Änderung für diese Stelle. Du siehst Vorher und Nachher mit Einwänden, erst **✓ Einbauen** setzt sie in das Textfeld, gespeichert wird erst mit **💾 Speichern**. Code aus der Lösung lässt sich markieren und mit **⤵ Markiertes einfügen** ohne KI übernehmen.
   - Lieber ein anderes Programm? **⚙ Einstellungen** → **Allgemein** → **Editor für die Testmod**, zum Beispiel Notepad++ oder Visual Studio Code. Rechts in der Testmod stehen die Lösung der Analyse und der Unterschied zum Original.
   - Texte: Schlüssel wählen oder eintippen, **Original aus STNH laden** holt immer den Text der Mod, **Textkorrektur speichern** legt sie an. Ein neuer Schlüssel wird nur nach Rückfrage angelegt.
3. Im Spiel testen: Playlist „STNH Test“ wählen und das Spiel neu starten.
4. Ergebnis eintragen: Datei oder Text anklicken → **✓ funktioniert** oder **✗ funktioniert nicht**, mit kurzer Notiz. Solange in der Kopie nichts geändert ist, ist „✓ funktioniert“ gesperrt. Fehlversuche bleiben gespeichert, auch wenn du die Korrektur danach herausnimmst.
5. In den Bugreport: **→ Bugreport (getestete Lösung)**. Ohne Markierung kommen alle ✓-Änderungen dieses Falls, dazu „Tried without success“ für die Fehlversuche. Neue Text-Schlüssel bekommen den Hinweis, wo sie hingehören. Ein Testergebnis (✓/✗) gehört zu dem Fall, in dem du es markierst. Einträge aus anderen Fällen bietet der Knopf zur Übernahme an.

Steht oben rot „Veraltet“, hat ein Update das Original geändert. Dann die Datei herausnehmen, neu holen und die Änderung noch einmal eintragen, sonst ersetzt die Testmod die neue Datei durch die alte.

Denselben Hinweis gibt es im Bereich „Versionen“ („Kopie ist veraltet“).

So testest du: Nach jeder Änderung Stellaris neu starten (Text-Änderungen evtl. mit der Konsole `reload_text`, für Stellaris nicht bestätigt). Am besten einen Spielstand kurz vor dem Fehler laden. Für den Bericht drei Spielstände sind ideal: davor, Fehler sichtbar, danach.

Zur Diagnose: Manchmal ändert man etwas nur, um eine Ursache zu beweisen (Beispiel: Forschungsbelohnung statt Technologien → beweist, dass die Option läuft und nur die Technologien blockiert sind). So etwas danach wieder rückgängig machen und nicht als Lösung melden.

## 8. Lokalisierung

Lokalisierung heißen die Texte der Mod in allen Sprachen. Bereich **🔬 Mod prüfen**, **🌐 Lokalisierung**, alles ohne KI.

**▶ Scannen** dauert je nach Rechner etwa 10 bis 40 Sekunden. Klick auf einen Eintrag zeigt Fundstelle und Texte. An die KI geht auf Wunsch der markierte Befund mit seinen Texten und der Codestelle.

| Status | Bedeutung |
|---|---|
| Fehlt EN + DE | Skript benutzt einen Schlüssel ohne Text, im Spiel steht der rohe Schlüssel (auch im Schiffsdesigner: Sektionen, `required_…`-Bauteile). Hinweis „Beleg“: ein Gegenstück hat Text. Hinweis „Ähnlicher Schlüssel … Tippfehler/Copy-Paste?“: vermutlich falsch benannt statt fehlend. |
| Datei-Fehler | kaputte Zeile, fehlendes BOM … („nicht eingerückt“ ist harmlos) |
| Schreibweise | Schlüssel nur mit anderer Groß-/Kleinschreibung vorhanden |
| Verweis ins Leere | Text bindet `$schlüssel$` oder `$MOD_…$` ein, den es nicht gibt, die Stelle bleibt leer |
| Platzhaltertext | automatisch gebildeter Modifier-Name wie „Planet Administrators Unity Produces Mult“ |
| Doppelt | Schlüssel steht in der Mod mehrfach mit verschiedenem Text, einer davon ist überflüssig |
| Beschreibung fehlt | `_desc` fehlt, manchmal Absicht |
| DE fehlt / Unübersetzt | Übersetzungsarbeit, kein Bugreport; mit zoom klären, wie er sie haben will |

- **→ Sammelbericht**: alle sichtbaren Einträge als CSV + Bericht an zoom, in einem eigenen neuen Fall.
- **CSV-Export**: nur die Datei, z. B. für zoom.
- Erst Englisch vollständig, dann Deutsch.
- **👁 Vorschau** oder Doppelklick zeigt den Eintrag in „Texte & Vorschau“.

**Englisch vergleichen mit:** Auswahl aller Sprachen, die es in der Mod gibt. Angezeigt wird immer nur eine, Englisch ist der Maßstab. „DE“ in der Tabelle oben steht dann für die gewählte Sprache. Daneben steht, wie viele Texte noch gleich wie Englisch sind. Namen und einzelne Wörter zählen dabei nicht, dort ist Gleichheit normal. Ob eine Übersetzung gut oder aktuell ist, sagt die Zahl nicht.

Die Spalte **Im Spiel?** steht bei Schiffskomponenten und Schiffssektionen ohne Text. Steckt ein Bauteil in keinem Schiff, lohnt sich keine Meldung.

- „ja, im Spielstand gesehen“: Es steckt in einem deiner Spielstände. Rechts steht, in welchem. Der Text fehlt also wirklich im Spiel.
- „vermutlich nicht“: Das Skript sperrt es für alle, oder die Technologie dafür fehlt oder ist gesperrt.
- „unklar“: bisher nicht gesehen. Das beweist nichts, eine Partie enthält nur einen kleinen Teil aller Bauteile.

Daneben steht der Spielstand, der es belegt. Über der Liste kannst du einen der letzten 10 gelesenen Spielstände auswählen, dann zählt nur dieser. Voreingestellt ist „Alle“.

Ein Klick auf die Spalte sortiert. Je Scan liest das Werkzeug den neuesten Spielstand von bis zu 12 Partien und merkt sich alles Gesehene. Der erste Scan dauert dadurch ein paar Sekunden länger, jeder weitere liest die nächsten Partien.

**Nur neue**: Sobald es einen Scan der vorigen Mod-Version gibt, zeigt der Haken nur, was seitdem dazugekommen ist. Unten steht, wie viele Befunde neu und wie viele behoben sind. Nach jeder neuen Beta also einmal scannen.

## 9. Texte & Vorschau

Bereich **🧪 Testen**, **👁 Texte & Vorschau**. Für Texte, die dir beim Spielen auffallen, z. B. „Trace Fleet Deployments“ im Spionagemenü. Suche und Vorschau laufen ohne KI und ohne Spiel. Die erste Suche nach dem Start dauert länger, weil die Mod eingelesen wird.

1. **Suchen**: Text so eingeben, wie er im Spiel steht, oder einen Schlüssel. Beim Tippen kommen Vorschläge: mit den Pfeiltasten und Enter oder per Klick öffnen, Esc schließt die Liste. Findet das Werkzeug nichts, zeigt es ähnliche Schreibweisen. Sonst zwei, drei Wörter ohne Zahlen und Namen nehmen, die setzt das Spiel erst ein. Mit dem Haken „nur fehlende“ und leerem Feld kommen alle fehlenden Texte.
2. **Vorschau** (rechts): was es ist, Icon oder Eventbild, wo es zu sehen ist, bei Bauteilen Slotgröße, Schiffsklassen und nötige Technologie, dazu alle zugehörigen Texte in Spielfarben und die Fundstellen. ⚠ beim Bild heißt: Das angegebene Icon ist nicht definiert oder die Datei fehlt. Ein Klick auf eine Fundstelle zeigt sie in der Fehlersuche.
3. Links korrigieren: Deutsch oder Englisch ändern, die Vorschau läuft mit. **🖥 Lokal übersetzen** macht einen Vorschlag mit den Begriffen, die STNH schon benutzt. Immer lesen. Fehlt ein Spielbefehl (`[…]`, `$…$`, `£…£`, `§`), warnt das Werkzeug. Angefangenes bleibt erhalten, auch nach einem Neustart, am Treffer steht dann ✎.
4. **＋ In die Sammlung**: Die Korrektur liegt damit in der Testmod. Neue Schlüssel nur nach Rückfrage.
5. Spiel neu starten, ansehen, Texte in der Sammlung markieren, **✓ im Spiel geprüft**.
6. **→ Bugreport**: macht aus den markierten (oder allen) Texten einen Bericht an zoom, in einem eigenen Fall. Lange Listen kommen als fertige `.yml`-Dateien in den Anhang. Danach ist die Sammlung für die nächsten Texte leer; die Korrekturen bleiben in der Testmod.

Die Vorschau ist eine Nachbildung. Schriftart, Zeilenumbruch und Platz im Fenster siehst du nur im Spiel.

## 10. Events & Flags

Bereich **🔬 Mod prüfen**, **🧩 Events & Flags**. **▶ Prüfen** liest alle Skripte der Mod und des Grundspiels, ohne KI und ohne Spiel (etwa 10 bis 20 Sekunden).

| Befund | Bedeutung | Sicherheit |
|---|---|---|
| Event fehlt | ein Effekt oder eine On-Action startet ein Event, das es nicht gibt | sicher |
| Event doppelt | dieselbe Event-ID steht mehrfach in der Mod | sicher |
| Nie ausgelöst | `is_triggered_only = yes`, aber keine Stelle startet es | bitte prüfen |
| Flag nie gesetzt | wird abgefragt, aber nie gesetzt, oder in einem anderen Bereich (z. B. Schiff statt Flotte) | bitte prüfen |
| Ziel nie gespeichert | `event_target:x` wird benutzt, aber nie gespeichert | bitte prüfen |

- „bitte prüfen“ ist kein Beweis. Manches setzt das Spiel selbst, anderes startet jemand mit der Konsole (z. B. in `STH_fixes.txt`). Kann ein Name im Spiel zusammengesetzt werden oder als Parameter hereinkommen, erscheint kein Befund.
- **🖼 Bilder prüfen** (eigener Knopf, einige Sekunden): Welche Bilder und Icons nennt das Skript, die es weder in der Mod noch im Grundspiel gibt? „sicher“ heißt: Die Datei oder der GFX-Name fehlt. „bitte prüfen“: Bauteilgruppen und Dinge ohne eigenes Bild, die man vielleicht nie sieht. Namen, die erst im Spiel zusammengesetzt werden, bleiben außen vor. Der Ordner von Stellaris muss eingestellt sein.
- **auch Reste aus Vanilla** zeigt zusätzlich, was STNH beim Ersetzen von Vanilla-Dateien abgeschaltet hat. Meist Absicht.
- **Nur neue**: geht ab der zweiten geprüften Mod-Version. Nach jeder neuen Beta also einmal prüfen. Ist eine Liste nur wegen dieses Hakens leer, steht das dort, mit dem Knopf **Alle zeigen**. Das gilt auch für Lokalisierung und Log-Fehler.
- **→ Fall anlegen** macht aus der gewählten Zeile einen Fall mit Codestelle, **CSV-Export** speichert die sichtbaren Zeilen.

## 11. MIDAS, die Großprüfung

**🔬 MIDAS** im Bereich **🔬 Mod prüfen** sieht einen ganzen Teil der Mod durch. Dasselbe öffnet **🔬 MIDAS – Großprüfung …** in „Events & Flags“ und die Karte auf „Start“. MIDAS steht für Mod Issue Detection & Analysis System. Die Bereiche:

- Alle Anführereigenschaften (rund 1.080, auch, ob es beim Stufenaufstieg immer etwas zu wählen gibt).
- Alle Staatselemente ohne Ursprünge (rund 300).
- Die Ratsposten, die zu keinem Staatselement gehören (rund 40).
- Die Waffen (rund 1.430): fehlende Kampfwerte, Namen und Icons, Verweise ins Leere und Stufen, die schwächer sind als ihr Vorgänger.
- Die Leistung: Skripte, die jeden Monat oder jedes Jahr laufen und dabei viel durchgehen, Events ohne `is_triggered_only`, teure Prüfungen vor billigen und Ausgaben ins Log. Bei jedem Fund stehen die Quelle und ein vermutetes Gewicht. Es ist immer nur ein Verdacht, ob es wirklich Zeit kostet, zeigt erst eine Messung.
- Traditionen (rund 570), dazu Kategorien und Aufstiegsvorteile mit allen Varianten je Reich: Texte, leere Tooltips, fehlende Wirkung und Verweise ins Leere.
- Ursprünge (rund 75, dazu 112 vorgegebene Reiche): ob es Startsystem, Startflagge, Eigenschaften und die Gaben beim Start gibt. Abgeschaltete werden nur gezählt.
- Dazu Verweise in Texten, Gebäude und Stellen, Namen der Stellen, Kosten ohne Wirkung und Verlauf im Spielstand.

### Prüfen ohne KI

- **▶ Prüfen, ohne KI** (wenige Sekunden) findet, was sicher ist: Text fehlt, ist auf Deutsch noch Englisch oder zeigt einen Schlüssel; eine Eigenschaft hat keine Wirkung; das Grundgewicht ist mindestens dreimal so groß oder klein wie im Grundspiel. Höhere Stufen ohne eigenen Text zählen nicht, sie benutzen den der ersten. Bei Staatselementen: Texte, Namen der Modifikatoren im Tooltip, Texte des Ratspostens und Gebäude, die der Text nennt, die es aber nicht gibt oder die abgeschaltet sind. Staatselemente ganz ohne Wirkung stehen als „Verdacht“ da, denn die Wirkung kann in einem Event oder einer Technologie stecken. Gemeldet wird das nur, wenn der Tooltip etwas verspricht und nicht alles wie im Grundspiel ist. Fragt ein Skript nur für einen Text, ein Bild oder das Verhalten der KI-Reiche danach, zählt das nicht als Wirkung. Dabei steht, ob das Grundspiel eine Wirkung hat. Bei Ratsposten dasselbe für Texte, Modifikatoren und Gebäude. Die Posten der Herrscher zählen mit. Posten mit Staatselement stehen bei den Staatselementen.
- Bei den Eigenschaften zählt „randomized = no“ ohne Wirkung als abgeschaltet, wenn kein Skript sie nennt. Ohne KI fallen auch auf: derselbe Wert zweimal in einem Block mit verschiedenen Zahlen, und eine Stufe, die nicht ihre Vorstufe ersetzt. Die KI sieht zu einer Eigenschaft auch, was Events und Skriptwerte mit ihr machen.

Einzelne Bereiche:

- **Verweise in Texten** kommt ganz ohne KI aus. Texte zeigen oft auf andere Dinge: `['building:building_x']` auf ein Gebäude, `['concept_x']` auf einen Begriff, `$schlüssel$` auf einen anderen Text. Das Werkzeug sieht nach, ob es das Ziel gibt und ob es abgeschaltet ist, und nennt, was vielleicht gemeint war. Eine Zeile ist ein Ziel, auch wenn es in vielen Texten vorkommt. „sicher“ sind nur Texte, die STNH selbst geschrieben oder geändert hat und die wohl jemand zu sehen bekommt. „Verdacht“ steht bei Texten, die unverändert aus dem Grundspiel stammen oder vermutlich nirgends erscheinen. Platzhalter, die das Spiel selbst füllt, zählen nicht.
- **Gebäude und Stellen** rechnet aus, welche Reichsart (gewöhnlich, Undine, Borg, Schwarm, Maschine) was bauen und welche Stelle besetzen darf. „Passt nicht zum Reich“ heißt: Ein Bonus gilt einer Stelle, die keine der Reichsarten hat, die das Gebäude bauen dürfen. „Stellen ohne Bewohner“ heißt: Eine Zone gibt Stellen, die dort niemand besetzen darf. Beides ist nur ein Verdacht.
- **Namen der Stellen** hält Name, Beschreibung und Rohstoffe jeder Stelle nebeneinander, auch die umbenannten: „Biomasse“ sind bei den Undine die Versorgungsgüter. „Name passt nicht zum Rohstoff“ ist eine Frage für die lokale KI. „Stelle gibt es nicht“ heißt: Ein Tooltip beschreibt eine Stelle, die nirgends definiert ist. Namen ohne Rohstoff (Priester, Botschafter) sind nie ein Fund.
- **Kosten ohne Wirkung** vergleicht jeden Modifikator für Kosten, Unterhalt und Ertrag mit den Wirtschaftskategorien, nach denen das Spiel wirklich rechnet. „Angezeigt, wirkt aber nicht“ steht bei Rabatten auf Bergbau- und Forschungsstationen, dabei steht, was stattdessen wirken müsste. „Erst im Spiel prüfen“ sind dieselben Rabatte für militärische Stationen. „Unbekannter Modifikator“ heißt: Keine Kategorie erzeugt den Namen, und das Grundspiel benutzt ihn nie. Alles bleibt ein Verdacht, bis jemand im Spielstand nachgezählt hat.

### Spielstände auswerten

- **Verlauf im Spielstand** braucht mehrere Spielstände derselben Partie. **Spielstände auswerten …** (rechts oben), dann **Spielstände wählen …** und **▶ Auswerten**. Es liest nur, immer einen nach dem anderen, und startet nicht, solange Stellaris läuft. Einen Spielstand aus einer anderen Partie lehnt es ab. Die Tabelle zeigt je Reich: Bankrott, Mangel über Jahre, Ausgaben über Einnahmen und verlorene Schiffe. Der Zeitraum ist nie genauer als deine Spielstände: „zwischen 2152 und 2162“. Ein Fund entsteht nur, wenn eine Gruppe (Reichsart oder Herkunft) deutlich häufiger betroffen ist als alle übrigen, immer mit beiden Zahlen. Du kannst auch nach einer Flagge oder nach markierten Reichen vergleichen. Die Funde stehen danach in MIDAS und lassen sich dort von Claude gegenprüfen.
- **Rat im Spielstand …** (rechts oben, nur bei den Anführereigenschaften) zählt in einem Spielstand je Reich, wie viele Ratsmitglieder ab Stufe 4 keine Unterklasse haben. Zur Auswahl stehen nur Spielstände, die mit der installierten Fassung gespeichert sind. Gelesen wird erst nach dem Klick auf **▶ Zählen**. Die Zahl stimmt, ob es ein Fehler ist, entscheidet das Team.

### Mit der lokalen KI prüfen

- **🖥 Mit der lokalen KI prüfen** fragt in etwa 100 Häppchen: Passt der Text zur Wirkung? Passt die Wirkung zur Klasse? Widerspricht sich etwas? Lohnt sich die hohe Stufe? Bei Staatselementen etwa 30 Häppchen: Passt der Text zur Wirkung? Gibt es überhaupt eine? Ist es ein Überbleibsel aus Vanilla? Bei Ratsposten 4 Häppchen. Es gilt das Modell aus der oberen Reihe. Solange ist das Werkzeug beschäftigt, am besten also über Nacht. Der PC geht dabei nicht von selbst in den Standby. Läuft Stellaris, wartet die Prüfung.
- Jedes Häppchen wird sofort gespeichert. **⏹ Nach diesem Häppchen anhalten** oder das Fenster schließen, später noch einmal klicken: Es geht beim Rest weiter, auch nach einem Neustart. Nach einer neuen Mod-Version wird nur geprüft, was sich geändert hat.

### Ist es logisch?

- Bei den Anführereigenschaften sieht MIDAS auch nach, wer eine bekommt: „Passt nicht zur Klasse“ heißt, ein Skript legt zum Beispiel einen Forscher mit einer Eigenschaft an, die nur Beamte haben dürfen. „Gibt es nicht“ heißt, eine Eigenschaft wird vergeben, ist aber nirgends definiert. Eine Zeile je Eigenschaft und Klasse, mit allen Stellen. Als Verdacht kommen dazu: eine höhere Stufe, die für weniger Klassen gilt, eine Bedingung, die eine erlaubte Klasse immer ausschließt, eine Wirkung, die einer erlaubten Klasse nichts nützt, ein Symbol für die falsche Klasse und ein Skript, das eine Eigenschaft nach einem Klassenwechsel vergibt. Was im Grundspiel genauso ist, fehlt.
- „Passt nicht zum Reich“: Manche Eigenschaften geben dem Heimatplaneten des Anführers Arbeitsplätze, Kollektive (Undine, Borg, Schwärme, Maschinen) gehen bei einigen leer aus. Immer nur ein Verdacht. Vorsicht beim Nachprüfen im Spiel: Der Effekt gilt, sobald der Anführer im Reich ist, auch ohne Posten. Ein Vergleich vor und nach dem Ernennen zeigt deshalb nichts.

### Karten und Sicherheit

- Was das Werkzeug ohne KI für verdächtig hält, bekommt eine Karte: die Regel, die Stellen aus Mod und Grundspiel, der Beleg und genau eine Frage. **🖥 Mit der lokalen KI prüfen** stellt sie einzeln, die Antwort ist ja, nein oder unklar und zählt nur mit einem wörtlichen Zitat. Was am Code eindeutig ist, überspringt diesen Schritt. „Nein“ ist zugeklappt, der Filter **Stand** zeigt es. Lässt du Claude gegenprüfen, gehen je Regel bis zu zwei „nein“ als Stichprobe mit, die Rückfrage nennt die Zahl. In **Trefferquote …** steht je Regel, wie oft „ja“ und „nein“ gestimmt haben. Der Beleg sagt, was wirklich feststeht: „steht im Code“, „im Spielstand nachgezählt“ (immer mit dem Datum im Spiel) oder „nur in der Anzeige gesehen“. Eine Anzeige im Tooltip beweist nicht, dass etwas wirkt.
- „sicher“ steht so in den Dateien, kann aber Absicht sein. „Verdacht“ kommt meist von der lokalen KI und ist oft falsch, je kleiner das Modell, desto öfter. Behauptungen ohne wörtliches Zitat fallen von selbst weg.

### Urteile und Gegenprüfung

- **☁ Von Claude gegenprüfen**: Zeilen mit „Verdacht“ markieren und klicken. Vorher steht da, wie viele Anfragen das werden (bis zu fünf Zeilen je Anfrage). Claude sieht selbst in den Dateien nach, das Urteil steht in der Spalte „Urteil“, der Grund unten. Widerlegtes wird grau. Ist das Kontingent leer, bleibt der Rest markiert und lässt sich später fortsetzen. Von selbst fragt die Großprüfung Claude nie. Neben beiden Knöpfen lässt **Andere KI** eine andere für diesen Lauf ran, deine Einstellung bleibt.
- **Urteil:** Diese Spalte ist nie leer: „sicher“, „bestätigt“, „widerlegt“ oder „unklar“ mit der Quelle dahinter (Entwickler, Test im Spiel, Claude). Gibt es noch keines, steht dort, wo die Karte gerade ist: „vom Werkzeug gefunden“ oder „lokale KI: ja“. Ein Urteil kommt nur dann von der lokalen KI, wenn du sie unter **Andere KI** selbst dafür wählst. Rechts neben der Trefferquote steht, wie viele Verdachtsfälle noch warten. Ein Klick darauf zeigt genau diese.
- Trefferquote: Unter dem Stand steht, wie viele geprüfte Funde gestimmt haben, zum Beispiel „13 von 21“. **Trefferquote …** zeigt das je Quelle und Art der Frage. Prozent erscheint erst ab 20 geprüften Funden. Frühere Funde einer lokalen KI zählen nicht mehr mit, deine Urteile dazu bleiben gespeichert. Wie viele Fehler die KI übersieht, sagen nur die Benchmarks.
- **Prüfsteine …** (rechts neben der Trefferquote) sieht nach, ob die Regeln die bekannten Fehler wiederfinden, ohne KI. Je Regel steht da: wiedergefunden, übersehen, hier behoben (den Fehler gibt es in dieser Fassung nicht mehr), falsche Treffer, neu und bestätigt, noch ohne Urteil. Die bekannten Fehler waren auch die Vorlagen der Regeln. Wichtiger als alles wiederzufinden sind deshalb wenige falsche Treffer und Funde, die noch niemand kannte.
- **✎ Urteil eintragen …** ist für Funde, die außerhalb von MIDAS geprüft wurden, oder um ein Urteil zu ändern. Auch ein sicherer Fund lässt sich so als „kein Fehler“ ablegen, zum Beispiel eine Hilfseigenschaft. Er fehlt danach in den Vorschlägen und kommt erst wieder, wenn sich der Eintrag ändert. Urteile bleiben, auch wenn der Eintrag später neu geprüft wird.
- Unbestätigtes geht nicht hinaus: Ein Fall aus einem Verdacht trägt das Schild „Unbestätigt“. Kopieren für Discord, Melden ins Berichte-Repo und der Status „bereit“ sind gesperrt, bis Claude den Fund bestätigt oder du ihn im Spiel gesehen hast. **Trotzdem melden …** geht nach einer Rückfrage, dann steht es ganz oben im Bericht. Fälle, die du selbst angelegt hast, sind nie gesperrt.

### Fälle aus Funden anlegen

- Eine Zeile ist eine Ursache. Zeilen markieren und **Entwürfe anlegen**: ein Entwurf je Zeile. Wofür es schon einen Fall gibt, steht grau da.
- **💡 Sammelfälle vorschlagen …** (rechts neben der Suche) fasst neue Funde nach festen Regeln zusammen, ohne KI: gleiche Art des Fehlers und gleiche Zuständigkeit. Vorgewählt sind nur sichere und bestätigte, Widerlegtes fehlt. „Auf Deutsch noch Englisch“ ist erst nach einem Urteil vorgewählt, denn oft ist derselbe Text richtig: gleiche Wörter oder Eigennamen. Fehlende Texte sind es gleich. Nennt ein anderer Fall denselben Eintrag schon, steht er in der Spalte **Vielleicht schon in** und der Fund ist nicht vorgewählt. Sieh dort nach, bevor du ihn dazunimmst: Derselbe Name kann auch einen anderen Fehler haben. „7 Ursachen, 65 Einträge“ heißt, dass 7 Fehler zusammen 65 Einträge treffen. Du kannst Funde herausnehmen oder dazunehmen, Vorschläge zusammenlegen und den Titel ändern. Gibt es schon einen passenden Sammelfall, schlägt das Werkzeug vor, dort anzuhängen. Angelegt wird nur, was du markierst.
- **Als ein Sammelfall …** legt alle markierten Funde in einen einzigen Fall, eine Zeile je Fund mit Datei und Zeile, auf Deutsch in der Beschreibung und auf Englisch im Bericht. Den Titel kannst du ändern. Du kannst sie auch an einen bestehenden Fall anhängen: Was dort schon steht, kommt nicht doppelt. Ist der Fall schon gemeldet, liegt danach eine englische Nachmeldung bereit (➕, siehe [Nachmeldung](fortgeschritten.md#nachmeldung)). Jeder Fund im Sammelfall gilt danach in der Großprüfung als bekannt.

Fälle bearbeiten und melden geht weiter, während MIDAS läuft, siehe [Abschnitt 2](#2-das-fenster-in-dieser-stufe).

### Messlauf: Ist eine Fassung langsamer?

**⏱ Messlauf …** in „Partien“ vergleicht zwei Fassungen der Mod mit demselben Spielstand. Wähle A und B, dann **▶ Neu beginnen**. Das Fenster sagt, welche Fassung dran ist: laden, schnellste Geschwindigkeit, ein ganzes Jahr laufen lassen, beenden. Nach zwei bis drei Läufen je Fassung steht da, ob B länger braucht oder ob der Unterschied nur die Schwankung ist. Noch genauer misst das Spiel selbst: In seiner Konsole schaltet `script_profiler` die Messung ein, derselbe Befehl noch einmal schreibt das Ergebnis. Das Werkzeug sichert es mit der Partie. Liegt im Spielordner eine fremde Datei, die das Spiel beschleunigt, steht es im Fenster und im Bericht.

## 12. Stellaris-Fassungen vergleichen

**🪐 Stellaris-Fassungen vergleichen …** im Bereich **🔄 Versionen** zeigt, was ein Update des Grundspiels für die Mod heißt:

- **📦 Stand sichern** vor dem Update drücken, danach ist der alte Stand weg. Das Werkzeug erinnert mit einer Zeile daran. Gesichert werden nur Textdateien, gepackt rund 15 MB. Der Spielordner wird nur gelesen, die Datei bleibt auf deinem PC. Wo die Stände liegen, steht im selben Fenster, **Ordner ändern …** zieht sie auf Wunsch um.
- Danach zwei Fassungen wählen und **▶ Vergleichen**. Ganz oben steht eine kurze Liste **Was ist wahrscheinlich kaputt?**, das Schwerste zuerst: Namen, die es im Grundspiel nicht mehr gibt und die die Mod noch benutzt, dann eigene Fassungen der Mod, denen etwas Neues aus dem Grundspiel fehlt, dann fehlende Texte. Darunter zugeklappt die drei vollständigen Gruppen.
- **Vielleicht schon in** nennt einen Fall, in dem derselbe Name steht. **Bekanntes ausblenden** lässt diese Zeilen weg. Derselbe Name kann aber auch einen anderen Fehler haben.
- Nach einem Update der Mod noch einmal vergleichen: Unten steht, was erledigt ist, was geblieben ist und was neu dazukam. Das Erledigte hat eine eigene Gruppe.
- **🔬 In MIDAS weiter prüfen** öffnet die Liste als Bereich „Update des Grundspiels“. Dort entscheidest du selbst, oder du fragst die lokale KI oder Claude. Bis dahin ist alles nur ein Verdacht.
- Jeder Treffer ist ein Hinweis, kein Fehler. **＋ Fall aus markierten Treffern** macht daraus einen Entwurf mit Namen und Pfaden, ohne den Code des Spiels.

## 13. Benchmarks: Wie gut ist welche lokale KI?

**📊 Benchmarks** neben dem lokalen Modell (im Bereich „Fall“ bei „Suchen“, sonst unter **⚙ Einstellungen** → **KI**) prüft deine lokalen Modelle mit Fällen, deren Lösung feststeht.

- **Größe** wählen, Modelle ankreuzen, **▶ Start**. Die Modelle laufen nacheinander.
  - „klein“: 20 erfundene Einträge, ohne Mod. Auf jedem Rechner gleich, darum am besten zum Vergleichen.
  - „mittel“: dazu 20 echte Staatselemente und drei Analysen.
  - „groß“: dazu zwei weitere Analysen, alles dreimal. Zeigt, wie zuverlässig ein Modell ist.
- Bewertet wird ohne KI, Claude wird nie gefragt. Eine Gesamtnote gibt es nicht: Gefundene Fehler, falsche Alarme und Zeit stehen nebeneinander. „Zitat falsch“ zählt Behauptungen, die sich nicht belegen ließen, „Anderer Grund“ Meldungen zu einem fehlerhaften Eintrag, die den eigentlichen Fehler nicht nennen. Drei echte Einträge lassen sich aus dem, was die KI sieht, nicht entscheiden. Sie stehen in einer eigenen Spalte und sind kein falscher Alarm.
- Eine Aufgabe anklicken zeigt unten Antwort und Lösung. Bei einer Analyse kannst du das Urteil ändern, denn Suchmuster können sich irren. Es steht dann „von Hand“ dabei.
- **↻ Neu bewerten** erscheint über der Tabelle, wenn Läufe aus einer älteren Version da sind, mit ihrer Anzahl („6 Läufe haben eine alte Bewertung“). Es bewertet die gespeicherten Antworten nach den heutigen Regeln, ohne KI und in Sekunden. Urteile von Hand bleiben. Bis dahin stehen alte und neue Läufe nicht im selben Vergleich. Für mittel und groß muss dieselbe Fassung der Einträge installiert sein.
- Anhalten und fortsetzen geht jederzeit, auch nach einem Neustart. Gespeichert wird nach jeder Aufgabe, in `benchmarks/ergebnisse`.
- Nie neben Stellaris: Läuft das Spiel, startet nichts. Startest du es währenddessen, bricht die Aufgabe sofort ab. Danach geht es erst auf einen Klick weiter.
- Ist ein Fehler in einer neuen Mod-Version behoben, steht dort „überholt seit …“, und der Fall zählt nicht.
- Vergleichen: Mehrere Läufe markieren (Strg oder Umschalt + Klick), dann zeigt der Reiter **Vergleich** Balken für Treffer und Dauer und je Fall, wer ihn gelöst hat. Es zählen nur Fälle, die alle Läufe gemeinsam haben.
- **Bericht speichern …** zeigt erst alles, was hineinkommt: Ergebnisse, Modell, Bauteile des Rechners, Tempo und Versionen. Antworten der KI, Namen und Pfade stehen nie darin. Den Modellnamen kannst du ändern. Gespeichert wird eine JSON-Datei und daneben ein lesbarer Text. Verschickt wird nichts: Wer einen Bericht weitergeben möchte, legt ihn in `benchmarks/berichte`.
- **Berichte einlesen …** nimmt Berichte von anderen dazu. Was in `benchmarks/berichte` liegt, erscheint von selbst.

### Regeln messen

**📐 Regeln messen …** (oben im Fenster „Benchmarks“) zeigt, ob eine neue Regel in `regeln.md` der lokalen KI wirklich hilft:

1. **Woran die lokale KI scheitert:** alle Fälle, zu denen es eine Antwort der lokalen KI und eine geklärte Ursache gibt, beides nebeneinander. Geklärt ist sie von Claude, vom Entwickler (Verlauf) oder durch den Status ab „bestätigt“. Du wählst „richtig“, „teilweise“ oder „falsch“, das Werkzeug schlägt nur etwas vor. Bei wenig Übereinstimmung steht dort „unklar, bitte lesen“: Dieselbe Ursache lässt sich mit anderen Namen beschreiben.
2. **☁ Regelentwurf aus markierten Fehlgriffen** fragt Claude nach höchstens drei allgemeinen Regeln. Nennt ein Entwurf etwas aus einem Fall, steht eine Warnung dabei. Du kannst ihn ändern oder selbst Regeln schreiben.
3. **▶ Vergleichen** lässt dasselbe Modell dieselben Fälle zweimal lösen, mit den Regeln von heute und mit dem Entwurf. Fälle, aus denen die Regel stammt, zählen getrennt: Bei ihnen sieht jede Regel gut aus.

`regeln.md` ändert sich dabei nie. Hilft ein Entwurf, kommt er wie bisher über einen Pull Request hinein. Deine Fälle bleiben auf deinem PC, sie stehen auch in keinem Bericht der Benchmarks.

## 14. Zum Nachschlagen

### Die Vorprüfung im Einzelnen

Sie läuft bei jeder Suche in der Fehlersuche, ohne KI, und steht unter **Fundstellen**. Die KI bekommt sie mit. Es kostet keinen ihrer Aufrufe.

- Namen aus dem Spiel: Steht im Titel, in der ersten Zeile oder in Anführungszeichen ein Name wie „Verstand über Materie“, findet das Werkzeug den Schlüssel dazu. Findet es keinen, zeigt die Vorprüfung keine Texte.
- Leere Textbefehle: `[Get…]` in den Texten des Falls, auch über `$SCHLÜSSEL$` hinweg, deren Definition fehlt oder nur in einer Datei des Grundspiels steht, die die Mod ersetzt. Die verlorene Definition steht dabei, und ob es ihre Texte in der Mod noch gibt.
- Traditionen und Aufstiegsvorteile: Varianten (`tradition_swap`) zusammen mit ihrem Objekt, dazu Effekte, die der Spieler nicht sieht, weil ein leerer `custom_tooltip` ihre Liste ersetzt.
- Kommentar der Entwickler (`#` direkt über dem Objekt): zeigt oft, was gemeint war, kann aber veraltet sein. **💬 Kommentar übersetzen** über den Fundstellen übersetzt ihn mit der lokalen KI, das Original bleibt darüber stehen.
- Eigene Trigger: was hinter Bedingungen wie `has_synthetic_drone_authority = yes` steht, bis zur letzten Stufe.
- Wo es wirkt: Für Forschungen, Traditionen, Staatselemente und Aufstiegsvorteile alle Abfragen in `common`, auch über Flags wie `sth_has_tech_…`, mit den Modifikatoren im selben Block.
- Nur bei Textfehlern: die Texte des Falls in allen Sprachen, wo noch der englische steht und wie ein ähnlicher Eintrag schon übersetzt ist; dazu weitere Texte mit demselben Satz und wer sie benutzt.
- Sprachübersicht (bei Textfehlern, ab fünf Texten): alle Texte zu den genannten Events und Schlüsseln, je Sprache gezählt: vorhanden, noch englisch, fehlt. **🌐 Sprachlücken …** über den Fundstellen öffnet ein Fenster dazu: Es legt eine Datei mit den Lücken an und hängt sie an den Bugreport. Auf Wunsch übersetzt die lokale KI sie vorher in kleinen Portionen. Stimmen danach Farben, Symbole, `$…$`, `[…]` oder Umbrüche nicht, bleibt der Eintrag leer. In der Datei steht, dass die Übersetzungen nicht geprüft sind. Die Mod selbst ändert das Werkzeug nicht.

### Was die KI von den Fundstellen bekommt

Kommt ein gesuchter Schlüssel in einer gezeigten Datei öfter vor, stehen auch die übrigen Zeilen im Kontext, jeweils mit den Zeilen daneben („976 from = … | 977 to = …“). Höchstens 2.000 Zeichen je Datei und 4.000 insgesamt. Ein langer Prompt (die Anfrage an die KI) wird dadurch nicht länger.

Claude darf die Bilder und Spielstände im Fallordner lesen. Für die Dauer einer Anfrage liegt der Spielstand dort entpackt (rund 150 MB), danach wird er gelöscht. In den Bugreport kommt daraus nichts.

### Der Debug-Ordner

Jeder Schritt wird mit Zeitstempel im Ordner `debug` festgehalten: Screenshot, gelesener Text, Suchkontext, jeder KI-Aufruf mit Prompt und Antwort (Dauer, Token, Token/s, Anteil Grafikspeicher), Testmod-Änderungen, Testergebnisse, Bugreport, Programmfehler (`debug\fehler.log`).

- Der Ordner heißt wie der Fall: `<Fall-ID>_<Titel>`. Jede Analyse und jede Rückfrage ist eine Runde; Dateien tragen ihre Nummer (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` im Fall-Ordner: Tabelle aller Runden mit Frage, Urteil und Testergebnissen.
- `debug\_laeufe\<Startzeit>.log`: was du im Werkzeug bedient hast, je Programmlauf und getrennt von den Fällen: Knöpfe, Haken, Filter, markierte Zeilen, Tasten, Fenster und Rückfragen mit deiner Antwort, dazu nach jeder Bedienung, wie viele Zeilen eine Liste zeigt. Getippter Text steht nicht darin, nur Feld und Länge. Titel von Fällen können in Meldungen vorkommen. Die letzten 20 Läufe bleiben liegen, je höchstens 2 MB. Stimmt etwas nicht: Uhrzeit merken und die neueste Datei zeigen.
- `debug\letzte.txt`: zuletzt bearbeiteter Fall. Für Claude im Chat reicht: „Schau in debug\letzte.txt“.
- Der Debug-Verlauf zeigt dieselbe Aufzeichnung live. Bei „Zeigen“ gibt es dort auch die Art „KI“.

### Problem melden, wenn die KI beteiligt war

Zum Bericht über **🛠 Problem melden** gehört auch, welche KI benutzt wurde. Die letzte Anfrage an eine KI kommt nur mit, wenn du es willst. Bei einem falschen Ergebnis der KI bitte die Anfrage mitgeben.

### Hänger und Abstürze

Hängt das Fenster länger als 15 Sekunden, hält das Werkzeug fest, wo es stand, was du zuletzt bedient hast und was Windows über das Fenster weiß, nach 60 Sekunden und dann alle 5 Minuten noch einmal. War nur ein Menü offen oder wurde das Fenster festgehalten, steht das im Protokoll und zählt nicht als Fehler. Titel anderer Fenster schreibt es nie auf.

**🗑 Alte Einträge löschen** legt die Protokolle der Abstürze, Hänger und Programmfehler in den Papierkorb.

Ist Windows selbst abgestürzt (Bluescreen) oder ging der PC ohne Herunterfahren aus, steht das mit Code und Uhrzeit dabei. Dafür liest das Werkzeug beim nächsten Start das Ereignisprotokoll von Windows, ohne Adminrechte.

### Die Regeln für die KI

Neue Erkenntnisse über Stellaris (z. B. was funktioniert und was nicht) stehen in `regeln.md` und gehen in jeden KI-Prompt ein. Nur Beobachtetes eintragen, keine Vermutungen. Erkenntnisse zu Namen und Texten gehören unter „## Nur bei Textfehlern“, sonst sucht die lokale KI auch bei Mechanikfehlern danach.

### Tabellen im Einzelnen

- Sortieren: Ein Klick auf eine Überschrift sortiert aufsteigend (▲), der zweite absteigend (▼), der dritte stellt die alte Ordnung wieder her. Umschalt + Klick nimmt eine weitere Spalte dazu, z. B. erst nach „Stand der Prüfung“ (▲1) und darin nach „Status“ (▲2), höchstens drei. Buchstaben tippen springt zum ersten passenden Eintrag, zuerst in der sortierten Spalte. Bei den Abhängigkeiten bleibt die Reihenfolge, sie zeigt die Verschachtelung.
- Filtern: Klick auf das kleine **▾** an einer Überschrift (oder Rechtsklick darauf → **▾ Filtern …**) zeigt alle Werte der Spalte mit Haken und Anzahl. Mehrere Haken heißt „eins davon“, Filter in mehreren Spalten gelten alle zugleich. Über der Liste steht, was gefiltert ist, ein Klick darauf nimmt es weg, **Alle Filter löschen** alles. Strg + Umschalt + L öffnet das ohne Maus.
- Filter merken: **💾 Merken …** speichert sie unter einem Namen, zum Beispiel „Offene Undine-Fälle“. Du findest sie im Rechtsklick auf eine Überschrift unter **Gemerkte Filter**, dort lassen sie sich auch umbenennen und löschen. Beim nächsten Start ist nichts gefiltert. Filter gibt es in Meldungen, Mod-Versionen, den Treffern der Fehlersuche und „Ähnliche Fehler“, für Experten auch in MIDAS, Lokalisierung, Texte und den Benchmarks.
- Breite: Passt etwas nicht hinein, erscheint unten ein Rollbalken (oder das Mausrad zur Seite kippen, oder Umschalt + Mausrad). Zwischen den Überschriften stehen dünne Linien: Ziehen ändert die Breite, Doppelklick passt sie dem Inhalt an, wie in Excel. Rechtsklick auf eine Überschrift passt eine oder alle Breiten an oder setzt sie zurück.
- Spalten: Unter Rechtsklick auf eine Überschrift → **Spalten** blendest du sie ein und aus. Die Überschrift mit der Maus ziehen verschiebt eine Spalte, ohne Maus geht es mit **Nach links** und **Nach rechts**. **Standard wiederherstellen** setzt beides zurück. Breiten, Auswahl und Reihenfolge merkt sich das Werkzeug je Tabelle.
- Kopieren: Strg + A markiert alle sichtbaren Zeilen, wo man mehrere markieren kann. Strg + C kopiert die markierten mit Überschriften, in Excel landet jede Angabe in ihrer Spalte, nie als Formel. Rechtsklick auf eine Zeile hat auch **Nur diese Zelle kopieren**. **Als CSV speichern …** schreibt, was gerade zu sehen ist, für Excel.

### Aussehen im Einzelnen

Alles steht unter **⚙ Einstellungen** im Bereich **Aussehen** und gilt in jeder Stufe.

- **Farbe** (Hell, Hellgrau, Grau, Schwarz, Dunkelblau, Sternentag, Sternennacht, Hoher Kontrast) und **Form** lassen sich frei kombinieren. **Klassisch** ist wie früher, **Eckig** und **Rund** haben eine Kopfzeile, einen orangen Knopf für das Wichtigste und den Status in „Meldungen“ als farbiges Schild.
- **Bei Farbschwäche: Blau und Orange statt Grün und Rot** gilt in jedem Design. Ein Zeichen oder Wort steht immer dabei. **Hoher Kontrast** ist etwas anderes: Weiß auf Schwarz, für schwache Augen oder grelles Licht.
- **Größe** geht von 80 bis 150 %. **Auf Standard zurücksetzen** stellt das ganze Aussehen zurück.
- **Icon**: **Fadenkreuz** oder **Ring**. **🔗 Verknüpfung anlegen** legt eine auf dem Desktop mit diesem Icon an, sie startet dasselbe wie `Starten.bat`. Wechselst du später das Icon, bekommt die Verknüpfung es mit.
- **📌 Zum Anheften vorbereiten …** legt dieselbe Verknüpfung ins Startmenü und zeigt ein Fenster mit vier Schritten: altes Zeichen lösen, **📂 Ordner zeigen**, Rechtsklick auf „ARGUS (STNH)“ und „An Taskleiste anheften“, danach neu starten. Das Fenster bleibt über dem Explorer stehen. Den Klick zum Anheften musst du selbst machen, Windows erlaubt ihn keinem Programm.

### Format der Textliste

Für **Aus Datei …** im Fenster **✅ Testplan**:

- Je Punkt eine Zeile `[ ] 1.2 Handel` (`[x]` = schon in Ordnung), darunter eingerückt die Beschreibung.
- Zeilen mit `Richtig: …`, `Fehler: …`, `Reich: …` und `Notiz: …` (auf Englisch `Expected: …`, `Wrong: …`, `Empire: …`) kommen an ihren Platz.
- Nicht eingerückte Zeilen davor sind die Überschrift. Was sich nicht zuordnen lässt, zeigt ein Klick auf die Überschrift.
