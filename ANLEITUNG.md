# A.R.G.U.S. – Anleitung zum STNH-Werkzeug

Version 1.200.0 · Stand 28.12.2026 · Für Beta-Tester und Spieler von Star Trek New Horizons (Stellaris)

Das Werkzeug hilft beim Finden, Testen und Melden von Fehlern in STNH, in der Beta und in der öffentlichen Fassung aus dem
Steam-Workshop. Es ändert die Mod nie, Fork und Steam merken also nichts. Korrekturen werden in einer eigenen kleinen Mod ausprobiert.

**Grundsatz:** Was im Bericht steht, ist entweder im Spiel getestet oder in den Dateien belegt.
Die KI hilft beim Suchen und Erklären, sie entscheidet nichts.

---

Das Werkzeug heißt **A.R.G.U.S.** (Automated Report Generator & Unified Scanner), seine Großprüfung **MIDAS** (Mod Issue Detection & Analysis System). Ordner, Einstellungen, Fälle und Startdatei heißen weiter wie bisher.
Unter **⚙ Einstellungen → Aussehen** wählst du das **Icon** (Fadenkreuz oder Ring). **🔗 Verknüpfung anlegen** legt eine auf dem Desktop mit diesem Icon an, sie startet dasselbe wie `Starten.bat`. Wechselst du später das Icon, bekommt die Verknüpfung es mit.
**📌 Zum Anheften vorbereiten …** legt dieselbe Verknüpfung ins Startmenü und zeigt ein Fenster mit vier Schritten: altes Zeichen lösen, „📂 Ordner zeigen“, Rechtsklick auf „ARGUS (STNH)“ und „An Taskleiste anheften“, danach neu starten. Das Fenster bleibt über dem Explorer stehen. Den Klick zum Anheften musst du selbst machen, Windows erlaubt ihn keinem Programm.

## 1. Start

- `Starten.bat` doppelklicken. Die Versionsnummer steht in der Titelleiste und ganz rechts oben.
- Knopf nur mit Symbol? Maus kurz darauf stehen lassen, dann steht da, was er tut.
- **Obere Reihe**: links der Ordner der Mod (Maus darauf: ganzer Pfad), rechts lokales Modell, **📊 Benchmarks**, **Stufe**, **✅ Testplan**, **⚙ Einstellungen** und die Versionsnummer.
  Wird es eng, bricht jede Reihe mit Knöpfen um. Es fehlt nie etwas.
- **⚙ Einstellungen** oben rechts, in jeder Stufe. Links wählst du den Bereich: **Allgemein** (Sprache, Fassung der Mod, Rechtschreibung, Übersicht nach dem Spielen), **Aussehen** (Farbe und Form an kleinen Bildern, Icon, Größe von 80 bis 150 %, Verknüpfung, alles zurück auf Standard), **Ordner** (Mod, Stellaris, Logs, Spielstände, gesicherte Stellaris-Stände; ✓ = gefunden), **KI**, **Meldungen** (Archiv, Tags), **Wartung** und **Über A.R.G.U.S.**. **🔎 Einrichtung prüfen** unter „Wartung“ zeigt mit ✓ und ✗, ob alles läuft, und sagt, was fehlt.
  Alles wirkt sofort. Steht ⚠ hinter „Ordner“, wurde einer nicht gefunden. Ein Klick auf den Mod-Ordner oben links öffnet gleich diesen Bereich.
  **Bei Farbschwäche** (Aussehen) zeigt gut und schlecht in Blau und Orange statt in Grün und Rot, in jedem Design. Ein Zeichen oder Wort steht immer dabei. **Hoher Kontrast** ist etwas anderes: Weiß auf Schwarz, für schwache Augen oder grelles Licht.
- **Farbe und Form** (unter ⚙), beides wirkt sofort und lässt sich frei kombinieren. Farben: Hell, Hellgrau, Grau, Schwarz, Dunkelblau, **Sternentag** und **Sternennacht**. Formen: **Klassisch** (wie früher), **Eckig** und **Rund**, die beiden mit Kopfzeile,
  orangem Knopf für das Wichtigste und dem Status in „Meldungen“ als farbigem Schild.
- **Fassung der Mod** (auch unter ⚙): **Beta** oder **öffentliche Fassung** aus dem Steam-Workshop. Beim Umschalten liest das Werkzeug alles
  neu ein. Der offene Fall behält seine Mod-Version, für die andere Fassung einen neuen beginnen. „Nur neue“ und die Testmod sind je Fassung
  getrennt. Ein Log zählt zu der Fassung, die eingestellt war, als es entstand. Passt die Mod nicht zur Spielversion, steht ein Hinweis da.

  | Bei der öffentlichen Fassung ist anders | |
  |---|---|
  | Forum | `stnh_bugs_forum`, der Knopf **↗ Forum** öffnet es |
  | Bericht | gleich, mit der Zeile „Mod Edition: Public (Steam Workshop)“ |
  | „Mod-Versionen“, „Bitte nachtesten“ | ausgeblendet, es gibt keinen Verlauf der Änderungen |
  | „Spielstand begonnen mit“ | bleibt leer, von Hand eintragen, wenn du es weißt |
  | Testmod | eigene, im Launcher: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokal) |

  Wo in dieser Anleitung „Beta“ steht, ist sonst die gewählte Fassung gemeint.
- Unter ⚙: Die **Sprachauswahl mit Flagge** (Deutsch, Englisch, Finnisch) schaltet die ganze Oberfläche sofort um (Englisch = britisch). Die KI erklärt danach in
  dieser Sprache, der Forumsbeitrag bleibt Englisch. Debug-Protokoll, Spielstand-Auswertung und CSV bleiben deutsch.
  Übersetzungen verbessern: `sprachen.json` (deutscher Text → `en`, `fi`), danach das Werkzeug neu starten.
- **Stufe** (rechts oben): Umschalten geht jederzeit, der offene Fall bleibt.
  - **Anfänger:** geführter Ablauf in vier Schritten (Abschnitt 1.1).
  - **Fortgeschritten:** selbst suchen, melden und viele Meldungen verwalten. Wie bei Anfänger brauchst du nichts außer Stellaris, der Mod und dem Werkzeug. Schreib gleich auf Englisch, übersetzt wird hier nichts.
  - **Experte:** alles. Nur hier gibt es die lokale KI (Ollama), Claude Code und Gemini, dazu Testmod, MIDAS, Lokalisierung, Events & Flags, Texte & Vorschau und Benchmarks.
  - Führt ein Knopf auf etwas aus „Experte“, bietet das Werkzeug das Umschalten an. Eine vorhandene Analyse bleibt in jeder Stufe lesbar.
- Beim allerersten Start zeigt es drei Karten: Anfänger, Fortgeschritten, Experte. Vorgewählt ist Anfänger. Stellaris, STNH, Logs und Spielstände sucht es selbst, nur was es nicht findet, fragt es ab.
- **🧭 Experte einrichten …** geht beim ersten Wechsel auf „Experte“ von selbst auf, später unter ⚙ Einstellungen → KI. Es führt durch Ollama, das passende Modell, das Bildmodell, Claude Code und Gemini.
  Jeder Schritt zeigt „✓ schon da“, „– fehlt“ oder „übersprungen“, und jeder lässt sich **überspringen**. „Experte“ geht auch ganz ohne KI. Fehlt später etwas für einen Knopf, sagt er es und öffnet genau diesen Schritt.
  Modelle lädt das Werkzeug nur auf Klick, mit Fortschritt und Abbrechen. Programme installierst du selbst von der offiziellen Seite, der Knopf öffnet sie.
- **Versionsnummer** ganz rechts oben anklicken: alle Versionen mit ihren Änderungen.
- Ganz unten steht, was das Werkzeug gerade tut (Statuszeile). Rechts daneben in der Stufe Experte: **Ollama bereit** (lokale KI) und **Claude Code** (Claude-Prüfung). Grün bzw. gelb heißt verfügbar.
- Während **Stellaris läuft**, ist die lokale KI sehr langsam (das Spiel belegt Grafikspeicher). Zum Analysieren
  das Spiel schließen oder Claude nehmen. Die Statuszeile zeigt nach jeder Analyse Token/s und den Anteil im
  Grafikspeicher.
- **⏹ Abbrechen** stoppt eine laufende KI-Anfrage und gibt die Oberfläche wieder frei. Der Knopf erscheint links oben, solange etwas läuft.

Reiter in der Reihenfolge der Arbeit: **Fehlersuche → Lokalisierung → Log-Fehler → Events & Flags → Texte & Vorschau → Testmod → Bugreport**, dazu
**Meldungen** (Übersicht aller Fälle) und **Mod-Versionen**.

### 1.1 Anfänger-Modus

Vier Schritte, kein Ollama, kein Claude:

1. **Was ist passiert?** Titel und Beschreibung auf **Englisch**, dazu Event-ID oder ein Text aus dem Spiel, letzte Aktion und
   Screenshot. Texte aus dem Spiel in Anführungszeichen dürfen in deiner Sprache bleiben.
2. **Das wurde gefunden:** Das Werkzeug sucht Event, neuesten Spielstand, Versionen und Logs. Passen mehrere Events, eines anklicken.
3. **Bericht prüfen:** Die Ampel zeigt, was fehlt. Mit **◀ Zurück** ändern.
4. **Nach Discord:** Knopf drücken, in Discord Strg + V, wieder Knopf drücken. Zum Schluss den Link zum Beitrag eintragen und **✓ Fertig**.
   **Auch ins öffentliche Berichte-Repo melden** ist angehakt: Mit „✓ Fertig“ geht dann eine Vorschau auf, und erst **🌐 Öffentlich melden** darin schickt den Bericht ab. Dafür genügt ein kostenloses Konto bei GitHub, niemand muss dich freischalten. Ohne Konto: **Ohne Berichte-Repo fertig**, dann fragt das Werkzeug nicht wieder.
   Bilder und Spielstände hängst du danach selbst im Browser an, der Ordner dafür liegt bereit. Klappt das Absenden nicht, führt **↗ Formular im Browser** zum selben Ziel.

**Mehr Funktionen …** wechselt in die Stufe Fortgeschritten.

---

## 2. Ein Spielfehler – der ganze Ablauf

### 2.1 Fehlersuche (Reiter 🔎)

Im Fenster tragen die Schritte dieselben Ziffern wie hier. Dazu kommt **6. Antwort der Entwickler**: Ist der Fall gemeldet, steht dort der Knopf **💬 Entwickler …**, und dahinter, ob eine Nachricht wartet oder du nachtesten sollst. Der nächste sinnvolle ist hervorgehoben („← als Nächstes“). Was „optional“ heißt, darfst du
auslassen. Gesperrt wird nichts, du kannst jederzeit in jeden Schritt springen.

1. **＋ Neuer Fall**. Jeder Fehler bekommt einen eigenen Fall – auch wenn er im selben Event steckt
   (Beispiel: fehlender Name und fehlende Technologien in STH_borg.1007 = zwei Fälle, zwei Berichte).
   **Fehlerbeschreibung** auf Deutsch schreiben oder mit Win + H diktieren. Dieser Text wird später das
   „Problem“ im Bericht – einmal gut beschreiben reicht.
2. **Screenshot** (optional): im Spiel Win + Shift + S → **📋 Bild aus Zwischenablage** oder **🖼 Datei …** →
   **👁 Bild lesen**. Den **richtigen** Screenshot nehmen: der, der den Fehler zeigt (z. B. den Tooltip mit den
   Technologien, nicht ein altes Event-Fenster). Im Spiel `debugtooltip` einschalten, dann liest das Bildmodell
   Event-ID und internen Schlüssel (z. B. `tr_might_5`) mit.
   **💾 Spielstände auswerten** (optional, bei Mechanikfehlern sehr zu empfehlen): einen oder zwei Saves wählen.
   Bei **einem** zeigt der Reiter **Spielstände** den Zustand deines Reichs: Ursprung, Staatsprinzipien, Bestand und
   Einnahmen je Rohstoff, Politik, Technologien.
   Bei **zwei** (Strg + Klick, vor und nach dem Fehler, möglichst nah beieinander) zeigt er, was
   sich bei deinem Reich geändert hat (Technologien, Traditionen, Modifikatoren, Flags, Variablen, Ressourcen,
   ausgelöste und offene Events, zerstörte Reiche). Vergibt das gefundene Event etwas, steht dort als gesicherter
   Befund, ob es angekommen ist. Die Auswertung geht mit an die KI, die Saves kommen automatisch in den Bugreport.
   **Planeten nachschlagen:** Steht in Beschreibung, Suchbegriffen oder Auftrag eine ID aus dem Debug-Tooltip
   (`[ID: #8258]`), zeigt das Werkzeug Klasse, Besitzer, Station und Lagerstätten dieses Planeten samt Definitionen. Es
   meldet auch, wenn die passende Station fehlt oder der Rohstoff für dein Reich ausgeblendet ist
   (`visibility_prerequisite`).
   **Technologien nachsehen:** Nennt der Fall eine Technologie (Schlüssel wie `tech_…` oder den Namen aus dem Spiel in
   Anführungszeichen), steht als gesicherter Befund da, ob dein Reich sie erforscht hat. Dafür reicht es, wenn im Bugreport ein
   Spielstand angehängt ist, bei mehreren zählt der letzte.
   **Titel** (ganz oben in Schritt 1, freiwillig): derselbe wie im Bugreport. Leer gilt der Reihe nach: deine erste eigene Zeile, der Titel aus dem Screenshot,
   Event-ID oder Schlüssel, das Datum. Was gerade gilt, steht grau im leeren Feld.
3. **Auftrag an die KI** (optional): eine gezielte Frage, z. B. „Prüfe, ob diese Technologien einem Reich, das
   nicht Borg ist, gegeben werden können“. Alternativ in der Beschreibung eine Zeile mit „Auftrag:“ beginnen.
   **Textfehler brauchen meist keinen Auftrag:** Geht es um einen Text, prüft die KI von selbst, ob Sprachen gemischt sind, ob der Text auch in anderen Sprachen fehlt, ob ein roher Schlüssel
   dasteht und ob der deutsche Text zum englischen passt, und schlägt eine Übersetzung vor. **ⓘ** neben dem Feld zeigt die ganze Liste. Sie steht in `regeln.md` (Abschnitt „immer mitprüfen“) und lässt sich dort ändern.
   Das Feld wächst beim Schreiben mit, für lange Aufträge gibt es **⤢ Großes Fenster**.
   Namen aus dem Auftrag werden mit gesucht. Nenne also ruhig beide Seiten, z. B. „Warum nicht in Proto Bio-Masse?“.
   **🔎 Im Mod suchen** (ohne KI, wenige Sekunden). Unter **Fundstellen** steht danach, was gefunden wurde:
   Event mit Texten, Auslöser, vergebene Technologien samt `potential`, Log-Zeilen und
   **GESICHERTE BEFUNDE** (Prüfungen ohne KI, z. B. „Platzhalter im Spiel leer“, „$schlüssel$ gibt es nicht“).
   Steht ein **interner Schlüssel** in Beschreibung oder Auftrag (z. B. `PLANET_KILLER_SUPER_BIO_INFEST_0`, Groß- und
   Kleinschreibung egal), verfolgt das Werkzeug die **AUSLÖSEKETTE**: Objekt → On-Action → Event → Effekte. Bei
   Mechanikfehlern meldet es auch Auffälligkeiten im Skript, z. B. leere Zweige in `random_list`. Das sind Hinweise
   auf die Stelle, nicht jeder ist ein Fehler. Fehlt die Auslösekette, rät die lokale KI eher → Schlüssel ergänzen
   oder Claude nehmen.
   **Rechtschreibung:** Unbekannte Wörter in Titel, Beschreibung und Bugreport sind rot unterstrichen, sobald beim Tippen eine Pause ist. **Rechtsklick** zeigt Vorschläge und **Wort merken**. Geändert wird nichts von selbst.
   Schlüssel, Event-IDs, Pfade, Textbefehle, Text in Anführungszeichen und alle Wörter aus den Texten der Mod bleiben ohne Strich. Deutsch prüft das Wörterbuch von Windows, Englisch auch, wenn es eingerichtet ist, sonst der
   Wortschatz des Spiels. Ohne KI, ohne Internet. Abschalten unter ⚙ Einstellungen.
   **„Meintest du …?“** Steht im Fall ein Schlüssel oder eine Event-ID, die es weder in der Mod noch im Grundspiel gibt, erscheinen unter den Suchbegriffen bis zu drei ähnliche Namen. Ein Klick übernimmt einen in die Suche und sucht neu.
   Beschreibung und Auftrag ändern sich nur mit dem Haken darunter. **stimmt so** heißt: richtig geschrieben, der Schlüssel fehlt wirklich.
   **VORPRÜFUNG** (ohne KI, bei jeder Suche): Das Werkzeug schlägt selbst nach, was sich sicher nachschlagen lässt, und gibt es der KI mit. Es kostet keinen ihrer Aufrufe.
   - **Namen aus dem Spiel:** Steht im Titel, in der ersten Zeile oder in Anführungszeichen ein Name wie „Verstand über Materie“, findet das Werkzeug den Schlüssel dazu. Findet es keinen, zeigt die Vorprüfung keine Texte.
   - **Leere Textbefehle:** `[Get…]` in den Texten des Falls, auch über `$SCHLÜSSEL$` hinweg, deren Definition fehlt oder nur in einer Datei des Grundspiels steht, die die Mod ersetzt. Die verlorene Definition steht dabei, und ob es ihre Texte in der Mod noch gibt.
   - **Traditionen und Aufstiegsvorteile:** Varianten (`tradition_swap`) zusammen mit ihrem Objekt, dazu Effekte, die der Spieler nicht sieht, weil ein leerer `custom_tooltip` ihre Liste ersetzt.
   - **Kommentar der Entwickler** (`#` direkt über dem Objekt): zeigt oft, was gemeint war, kann aber veraltet sein. **💬 Kommentar übersetzen** über den Fundstellen übersetzt ihn mit der lokalen KI, das Original bleibt darüber stehen.
   - **Eigene Trigger:** was hinter Bedingungen wie `has_synthetic_drone_authority = yes` steht, bis zur letzten Stufe.
   - **Wo es wirkt:** Für Forschungen, Traditionen, Staatselemente und Aufstiegsvorteile alle Abfragen in `common`, auch über Flags wie `sth_has_tech_…`, mit den Modifikatoren im selben Block.
   - **Nur bei Textfehlern:** die Texte des Falls in allen Sprachen, wo noch der englische steht und wie ein ähnlicher Eintrag schon übersetzt ist; dazu weitere Texte mit demselben Satz und wer sie benutzt.
   - **Sprachübersicht** (bei Textfehlern, ab fünf Texten): alle Texte zu den genannten Events und Schlüsseln, je Sprache gezählt: vorhanden, noch englisch, fehlt. **🌐 Sprachlücken …** über den Fundstellen öffnet ein Fenster dazu:
     Es legt eine Datei mit den Lücken an und hängt sie an den Bugreport. Auf Wunsch übersetzt die lokale KI sie vorher in kleinen Portionen. Stimmen danach Farben, Symbole, `$…$`, `[…]` oder Umbrüche nicht, bleibt der Eintrag leer.
     In der Datei steht, dass die Übersetzungen nicht geprüft sind. Die Mod selbst ändert das Werkzeug nicht.
   **Unterreiter „Abhängigkeiten“** (neben den Fundstellen, ohne KI): Wer löst das Event aus, was braucht es, was setzt es,
   was löst es aus? Mit dem kleinen Pfeil eine Zeile aufklappen, dann stehen dort die Gegenstellen mit Datei und Zeile.
   - Ein Klick auf eine Zeile zeigt darunter die Codestelle.
   - „⚠ keine Stelle gefunden“ ist ein Hinweis, kein Beweis: Manches setzt das Spiel selbst.
   - „auch Nebensächliches“ blendet Reichstypen, Effekte und Ähnliches ein. Oben lässt sich jede Event-ID eintragen.
   - Die vollständige Liste liegt je Fall als `abhaengigkeiten_<Event>.csv` im Debug-Ordner.
   - Gelesen werden die unveränderte Beta und Vanilla, nicht deine Testmod.
   **Mehrere Bilder:** Jedes neue Bild kommt dazu. ◀ ▶ blättert, ✕ nimmt das gezeigte heraus, **👁 Bild lesen** liest das gezeigte vor.
   **Wenig Platz:** Auf kleinen Bildschirmen klappen erst die Hinweistexte und dann die Bildvorschau von selbst ein, danach lässt sich
   die linke Spalte rollen. **ⓘ** und **▾ Vorschau** schalten beides von Hand. Die Linien zwischen Beschreibung, Auftrag und Treffern
   lassen sich ziehen, ein Doppelklick darauf stellt sie zurück.
4. **Analysieren** (optional). Über dem Ergebnis steht ein farbiger Kasten: Was ist es? Was ist die Lösung? Was machst du jetzt? **✓ Grün:** Ursache gefunden und bestätigt. **◐ Gelb:** gefunden, einzelne Punkte sind offen
   (sie stehen dabei), auch jede Analyse ohne Gegenprüfung. **? Orange:** Belege fehlen. **✗ Rot:** widerlegt oder abgebrochen, so nicht melden. Ein Klick auf die farbige Zeile klappt ihn ein. In den Bugreport kommt er nicht.
   Nennt eine Analyse Datei und Zeile, liest das Werkzeug die Stelle ohne KI nach und gibt sie der lokalen Gegenprüfung mit. Was es nicht gibt, steht im Verlauf und zählt als nicht belegt.
   Über den Ergebnissen steht, was dabei an die KI geht. Claude sieht alle Bilder des Falls, auch die nur im Bugreport.
   Die lokale KI sieht keine Bilder, nur den vorgelesenen Text in der Beschreibung.
   - **🖥 Lokal analysieren** – kostenlos, gut zum Erklären der Ursache. Wurde der Fall mit einer älteren Version gesucht, sucht das Werkzeug zuerst von selbst neu.
     **Mehrere Punkte:** Enthält der Auftrag mehrere Fragen oder eine Aufzählung (sonst die Beschreibung), zeigt ein Fenster die Schritte. Du kannst sie ändern, abwählen, ergänzen oder doch alles in einer Anfrage schicken.
     Jeder Punkt wird einzeln mit den passenden Fundstellen bearbeitet und sofort gespeichert, am Ende kommt eine Zusammenfassung. Nach einem Abbruch noch einmal auf „Lokal analysieren“ klicken: Es geht beim nächsten Schritt weiter.
     Bei mehreren Entwürfen nacheinander laufen die gefundenen Punkte ohne Rückfrage einzeln. Vor dem Start steht dabei, wie viele Schritte es sind, der Haken **Punkte einzeln bearbeiten** schaltet es ab. Anhalten geht nach jedem Schritt.
     Passt ein langer Fall nicht in den Kontext des Modells (`ollama_num_ctx` in `einstellungen.json`), fallen erst Auslöser und hintere Fundstellen weg, zuletzt werden lange Texte gekürzt. Was fehlt, steht in der Statuszeile.
   - **☁ Mit Claude analysieren** – Claude sucht selbst in Mod und Vanilla und schlägt eine Lösung vor (kostet Token).
   - **☁ Mit Gemini analysieren** – erscheint, wenn unter **⚙ Einstellungen → KI** ein eigener Schlüssel von Google steht. Gemini sieht wie die lokale KI selbst nach und liest nur. Jeder Schritt zählt als Anfrage, vorher kommt eine Rückfrage mit der höchsten Zahl. Ausschnitte der Mod gehen an Google. Auch als **Prüfer** wählbar, „automatisch“ fragt aber immer Claude.
   - **ChatGPT, Gemini und andere im Browser:** **📋 Prompt kopieren → für den Browser**, dort einfügen (Bilder dazu ins Eingabefeld ziehen) und die Antwort mit **📥 KI-Antwort einfügen …** zurückholen. Das Werkzeug prüft sie ohne KI. Auf Wunsch prüft danach die lokale KI oder Claude. Rechtsklick in „KI-Analyse“ zeigt die letzte Antwort jeder KI.
   - **Gegenprüfung**: Prüfer **automatisch** empfohlen – lokal prüfen, Claude nur, wenn die lokale Prüfung nicht
     eindeutig ist (Urteil nicht BESTÄTIGT, Widerspruch in der Prüfliste oder ein `event_target`, das nirgends
     gespeichert wird).
   - **Automatische Prüfung (ohne KI)**: Nennt die lokale KI Dateien, Events oder Befehle, die in den Fundstellen nicht
     stehen, oder keine Zeilennummer, muss sie einmal nachbessern. Was danach noch unbelegt ist, steht über der Analyse.
   - **KORRIGIERT**: Hat Claude als Prüfer die lokale Analyse verworfen, übernimmt das Werkzeug Claudes Fassung. Sie ist
     nicht noch einmal geprüft – im Spiel testen.
   **Rückfrage an Claude** (unten rechts): nachhaken, widersprechen oder ein Testergebnis nennen („Habe ich getestet,
   der Name bleibt leer“). Claude kennt den bisherigen Verlauf des Falls. Ändert sich die Ursache oder Lösung, übernimmt
   das Werkzeug die neue Fassung. Jede Rückfrage kostet Token.
   Für lange Fragen: **⤢ Großes Fenster**. Schließen behält den Text, **Strg + Enter** schickt ab.
   Claude bekommt dabei automatisch den **aktuellen Stand**: deine Änderungen in der Testmod (Unterschied zur Beta),
   die Markierungen ✓ / ✗ mit Notiz, Fehlversuche und Log-Zeilen. Claude darf außerdem das Debug-Protokoll des Falls lesen.
   Es reicht also: „Ich habe etwas geändert, schau noch einmal.“ Datei vorher speichern.
5. **Bugreport**: oben den Reiter 📝 öffnen, siehe unten.

**Weitere Stellen:** Kommt ein gesuchter Schlüssel in einer gezeigten Datei öfter vor, stehen auch die übrigen Zeilen im Kontext, jeweils mit den Zeilen
daneben („976 from = … | 977 to = …“). Höchstens 2.000 Zeichen je Datei und 4.000 insgesamt. Ein langer Prompt wird dadurch nicht länger.

**Welche KI?** Text- und Tooltip-Fehler: lokal, Prüfer „automatisch“. Mechanik, Abstürze, Performance: gleich Claude.

**Haken „Komplexes Thema“** (über den Treffern), z. B. für Rechenfehler:
- Vorher setzen. Die lokale KI ist dann gesperrt, „Mit Claude analysieren“ geht auch ohne „Im Mod suchen“.
- Claude soll den Rechenweg durch die Skripte verfolgen, mit Vanilla vergleichen, Zahlenbeispiele rechnen und nach
  Gegenbelegen suchen. Zeitlimit 30 statt 10 Minuten.
- Es startet nichts von selbst. Der Klick kostet aber deutlich mehr Token als eine normale Analyse.
- Zweiter Durchgang nur, wenn als Prüfer ausdrücklich **Claude** gewählt ist (kostet noch einmal).
- Hilfreich in der Beschreibung: was im Tooltip steht (Soll), was im Spiel passiert (Ist), mit Zahlen.

**Beim Spielen sammeln:** Spielstand, Screenshot mit `debugtooltip`, ein Satz Notiz. Logs vor dem nächsten
Spielstart sichern, Stellaris überschreibt sie. Im Mehrspieler ist die Konsole aus, `debugtooltip` geht dort nicht. Dann zählen
`error.log` und `game.log`.

**Lokale KI sieht selbst nach:** Kann das gewählte Modell Werkzeuge benutzen, darf es in Mod, Stellaris und Fallordner suchen und lesen. Jeder
Schritt erscheint mit 🔍 im Reiter KI-Analyse, das Gelesene liegt im Debug-Protokoll (`…_nachgesehen.txt`).
- **Erst nachsehen, dann behaupten:** Nennt es eine Ursache ohne einen einzigen Suchschritt, wird es einmal zum Nachsehen aufgefordert. Danach heißt es
  „Belege fehlen“. Ausgenommen sind Textfehler, deren Beleg schon in den Fundstellen steht. „Es fehlt …“ gilt nur, wenn es danach gesucht hat.
- Das eigene „BESTÄTIGT“ zählt nur, wenn für die Analyse nachgesehen wurde. Sonst prüft Claude (Prüfer „automatisch“) oder es steht „kein klares Urteil“ da.
- **Empfohlenes Modell:** `qwen3.8:27b`, ab 24 GB Grafikspeicher. In Spocks Prüffall sah es 11-mal nach und fand die Ursache allein. `qwen3-coder:30b`
  sah nicht nach und riet. Dein gewähltes Modell bleibt eingestellt.
- Es kann nur lesen. Pfade außerhalb dieser Ordner werden abgelehnt, auch über `..` oder Verknüpfungen.
- Grenzen je Antwort: 12 Schritte, 8 Minuten, 40.000 Zeichen. **Abbrechen** wirkt sofort.
- Abschalten: ⚙ Einstellungen → „Lokale KI darf selbst … nachsehen“. Modelle ohne Werkzeuge kennen nur die Fundstellen. Das steht dann über den Ergebnissen und in der Analyse.

**Ohne lokale KI** geht alles auch nur mit Claude: Ist als Prüfer „lokal“ eingestellt und kein Modell da, entfällt die Gegenprüfung, und das steht dann über der Analyse. **👁 Bild lesen** gibt das
Bild nach einer Rückfrage an Claude, wenn es kein lokales Bildmodell gibt. Von selbst wird kein Bild verschickt. Ohne beide KIs bleiben Suche, Bugreport und Vorschläge benutzbar.
- **Denkende Modelle** (z. B. `qwen3.8:27b`): Die Statuszeile zeigt „denkt nach …“, der Gedankengang steht nicht in der Antwort. Damit Platz dafür
  bleibt, bekommen sie bei langen Fällen weniger Fundstellen mit. Die weggelassenen stehen als Zeile „weitere Fundstelle“ da.

**Erfahrung aus den ersten Fällen:** Die lokale KI findet die Ursache, wenn die Belege im Kontext stehen. Ihre
Lösungsvorschläge und ihre eigene Gegenprüfung sind **nicht verlässlich**. Vorschläge immer testen.

### 2.2 Testmod (Reiter 🧪)

Einmalig: **Testmod einrichten** und im Paradox-Launcher eine Playlist „STNH Test“ anlegen:
1. New Horizons Beta Testing, 2. STNH Testfixes (lokal) – **Testfixes unten**, unten überschreibt oben.

Der Reiter führt in fünf Schritten, der nächste ist hervorgehoben:

1. **Datei oder Text holen.** Links gibt es zwei Unterreiter, vorn steht der, zu dem der Fall etwas hat.
   - **Skriptdateien:** **Aus dem Fall** nennt Dateien aus Suche und Analyse. **✎ Kopie anlegen und bearbeiten** legt eine Kopie an und öffnet sie. **Andere Datei …** holt jede andere aus der Mod.
   - **Texte:** oben die Textänderungen der Analyse. Markieren → **Markierte als Textkorrektur speichern** oder **In die Felder laden** zum Nachbessern. ⚠ vor einem Vorschlag: Er benutzt ein `event_target`, das nie gespeichert wird, der Text bliebe leer.
2. **Ändern.** Skripte: Datei anklicken → **✎ Bearbeiten**. Sie öffnet sich im eingebauten Editor: links die Datei, rechts die Lösung der Analyse und der Unterschied zum Original, der sich beim Tippen mitbewegt. **Strg + F** sucht und ersetzt, **Strg + G** springt zu einer Zeile, **⏭ Fundstelle** zu den Stellen aus dem Fall. Beim Speichern zählt er die Klammern und nennt die Zeile, wo es nicht passt. Gespeichert wird nur in der Testmod, der Stand davor liegt in `testmod_archiv/sicherung`. Ungespeichertes übersteht einen Absturz. **✨ Änderung vorschlagen lassen** fragt die lokale KI, Claude oder Gemini nach der Änderung für diese Stelle. Du siehst Vorher und Nachher mit Einwänden, erst **✓ Einbauen** setzt sie in das Textfeld, gespeichert wird erst mit **💾 Speichern**. Code aus der Lösung lässt sich markieren und mit **⤵ Markiertes einfügen** ohne KI übernehmen. Lieber ein anderes Programm? ⚙ Einstellungen → Allgemein → **Editor für die Testmod**, zum Beispiel Notepad++ oder Visual Studio Code. Rechts stehen die Lösung der Analyse und der **Unterschied zum Original**. Texte: Schlüssel wählen oder eintippen, **Original aus STNH laden** holt immer den Text der Mod, **Textkorrektur speichern** legt sie an. Ein neuer Schlüssel wird nur nach Rückfrage angelegt.
3. **Im Spiel testen.** Playlist „STNH Test“ wählen und das Spiel neu starten.
4. **Ergebnis eintragen.** Datei oder Text anklicken → **✓ funktioniert** oder **✗ funktioniert nicht**, mit kurzer Notiz. Solange in der Kopie nichts geändert ist, ist „✓ funktioniert“ gesperrt. Fehlversuche bleiben gespeichert, auch wenn du die Korrektur danach herausnimmst.
5. **In den Bugreport.**

Steht oben rot **Veraltet**, hat ein Update das Original geändert. Dann die Datei herausnehmen, neu holen und die Änderung noch einmal eintragen, sonst ersetzt die Testmod die neue Datei durch die alte.

**Testen:** Nach jeder Änderung Stellaris neu starten (Text-Änderungen evtl. mit der Konsole `reload_text`,
für Stellaris nicht bestätigt). Am besten einen Spielstand kurz **vor** dem Fehler laden. Für den Bericht drei
Spielstände sind ideal: davor, Fehler sichtbar, danach.

**Diagnose-Test:** Manchmal ändert man etwas nur, um eine Ursache zu beweisen (Beispiel: Forschungsbelohnung
statt Technologien → beweist, dass die Option läuft und nur die Technologien blockiert sind). So etwas danach
wieder rückgängig machen und nicht als Lösung melden.

### 2.3 Bugreport (Reiter 📝)

1. **⇦ Aus Fehlersuche übernehmen** – Titel, Event, Problem (dein Text), mögliche Ursache (KI + gesicherte Befunde),
   Spielstand, Screenshot. **Ursache prüfen**: Ist die KI-Erklärung falsch, durch den belegten Text ersetzen.
   **Kurzfassung / Frage an die Entwickler**, ein bis drei Sätze: das Ergebnis und was du wissen willst. Nach einer KI-Analyse
   steht dort ein englischer Vorschlag, bitte prüfen und anpassen. Eigenen Text überschreibt das Werkzeug nicht.
   Das Feld steht immer ungekürzt oben im Beitrag.
   Links stehen die Felder in vier Blöcken: **Fall**, **Wo und wann**, **Partie** und **Rechner**. In einem schmalen Fenster sind es weniger Spalten. „Rechner“ lässt sich zuklappen, daneben steht dann kurz, was darin steht. Mit geht trotzdem alles. Fehlt dort das Betriebssystem, die Spielart oder eine gewünschte Grafikkarte, klappt er von selbst auf.
   **Art des Fehlers** (freiwillig, im Block „Fall“): Text, Event, Absturz, Balance oder Grafik. Dann stehen nur die nötigen Felder da, **▸ Weitere Felder** zeigt den Rest. Was ausgefüllt ist, bleibt sichtbar.
2. **Kopffelder** auf Deutsch ausfüllen: Titel, Reich, Jahr, Karte (1400+ Map / 1400+ Map with borders / 3K Map),
   Was / Wo, Zuständig, Letzte Aktion, Letztes Event. „Spielstand begonnen mit“ = Mod-Version, mit der die
   Kampagne angefangen wurde (wird aus dem .git-Ordner der Beta gelesen, die letzten 6 Versionen).
   **Gespielt im** steht auf Einzelspieler oder Mehrspieler. Das Werkzeug liest es aus dem Spielstand, du kannst es ändern.
   **Grafikkarte und Arbeitsspeicher** kommen bei Abstürzen und Grafikfehlern von selbst in den Bericht, sonst mit dem Haken „In den Bericht“. Bei mehreren Karten bitte die wählen,
   auf der Stellaris läuft, das Werkzeug merkt sie sich. Seriennummern und Rechnernamen liest es nicht. Unter Linux trägst du die Karte selbst ein.
   **Betriebssystem** trägt das Werkzeug selbst ein, z. B. `Windows 11 25H2`, unter Linux auch Oberfläche und ob Stellaris direkt
   oder über Proton läuft. Auf einem anderen PC gespielt? Dann im Feld ändern. Rechnername und Seriennummern liest es nicht.
   **Stellaris von** nennt den Laden: Steam, GOG, Microsoft Store / Game Pass oder other. Ist das Werkzeug nicht sicher, bleibt das Feld leer. In den Bericht kommt nur der Name des Ladens, nie der Ordner.
   Bei **Reich** kommen nach dem ersten Buchstaben Vorschläge: zuerst aus deinen Fällen, dann aus deinen Spielständen, dann die Reiche der Mod. Du kannst auch frei schreiben.
3. **Lösung**: im Reiter Testmod **→ Bugreport (getestete Lösung)**. Ohne Markierung kommen alle ✓-Änderungen
   dieses Falls, dazu „Tried without success“ für die Fehlversuche. Neue Text-Schlüssel bekommen den Hinweis,
   wo sie hingehören. Ist keine Lösung getestet, schreibst du eine kurze Frage an den Entwickler und entfernst
   den Haken „Lösung in der Testmod getestet“.
   **Σ Aus dem ganzen Fall …** (neben „Problem“) nimmt alle Runden statt nur die letzte Antwort: lokal oder mit Claude zusammenfassen, in der Vorschau lesen und ändern, ankreuzen, übernehmen.
   Unten steht, was weggelassen wurde. Wo schon etwas steht, ist der Haken aus. Was dort vorher stand, liegt danach im Debug-Protokoll des Falls (`bugreport_vorher.json`).
   **Tags** (oben im Bugreport): Das Werkzeug schlägt passende aus Fehlerart, Event, „Was / Wo“, Ursache und den gefundenen Dateien vor, ohne KI. Erkennt es kein Thema, steht dort nur „Bug“. Mit **🏷 Ändern …** wählst du selbst, deine Wahl bleibt. **Fertig** übernimmt, was angekreuzt ist, auch den unveränderten Vorschlag. Esc schließt nur. Discord erlaubt fünf je Beitrag, „Open“ zählt mit.
   In „Meldungen“ gibt es dazu eine Spalte und einen Filter, **🏷 Tags …** ändert alle markierten Fälle auf einmal. **Vorschlag nehmen** gibt dort jedem Fall ohne Tags seinen eigenen Vorschlag, vorhandene Tags bleiben. Die Liste der Tags steht unter ⚙ Einstellungen.
4. **Anhänge**: Spielstände, Screenshots, error.log, **game.log-Auszug** (Zeilen mit der Event-ID, automatisch).
   Bilder aus der Fehlersuche kommen beim Öffnen des Reiters von selbst dazu, auch später angehängte. Änderst du die Liste hier selbst, bleibt sie so, weitere holst du dann mit „Aus Fehlersuche“. ✕ nimmt ein Bild nur aus dem Bericht, in der Fehlersuche bleibt es.
   **💥 Stellaris-Absturz anhängen …** erscheint bei Abstürzen und Grafikfehlern. Stellaris legt bei einem Absturz einen Ordner in `crashes` an, neben dem Ordner `logs`. Im Fenster ist der neueste vorgewählt, ältere stehen darunter.
   Angehängt wird erst nach deinem Klick. Ist der Absturz älter als dein Spielstand oder als ein Tag, steht dort ein Hinweis. Der Ordner kommt als eine `.zip` in den Bericht, ohne Benutzername, Spielername und Audiogeräte. Dein Original bleibt, wie es ist.
   `minidump.dmp` fehlt immer: Darin steht der Arbeitsspeicher, auch mit Namen. Ist etwas zu groß für Discord, bleibt es weg, und unten in der Statuszeile steht, was.
   Beim Tag „Crash“ gehört der Absturzbericht dazu, sonst ist die Ampel rot. Hat Stellaris keinen angelegt, den Haken **Es gibt keinen Absturzbericht** setzen.
5. **🌐 Felder ins Englische** – Code, `Schlüssel` und Spieltexte in „…“ bleiben unverändert. Dein Titel bleibt stehen, der englische kommt in das Feld „Titel im Forum (englisch)“. Er gilt im Beitrag, deine Listen zeigen weiter deinen.
   **↶ Deutsch zurück** holt die deutsche Fassung wieder. Die Warnung „Noch deutsch“ zeigt Reste.
6. Problem und Ursache stehen im Forum als Kasten (Haken „Problem und Ursache als Kasten“).
7. **Ampel** (rechts über dem Beitrag): **rot** = es fehlt etwas Nötiges (Titel, Problem, Mod-Version, bei „Crash“ der Absturzbericht) oder es steht noch
   deutscher Text da. **Gelb** = Spielstand, Screenshot, Schritte zum Nachstellen oder Kurzfassung fehlen, oder es gibt
   schon einen Fall dazu. **Grün** = fertig. Spieltexte in „…“ dürfen deutsch bleiben. Die Ampel sperrt nichts.
8. **Privates**: Steht in Texten, Logs oder CSV-Dateien ein Pfad wie `C:\Users\Name\…`, kommt er als `C:\Users\<user>\…`
   ins Paket. Das gilt auch für `/home/Name/…` unter Linux und für Ordner mit deinem Benutzernamen an anderer Stelle, z. B. `D:\Eigene\Name\…`. Der Rechnername wird zu `<pc>`. Die Originale bleiben, wie sie sind.
   Zum Schluss sieht das Werkzeug nach, ob dein Benutzername noch irgendwo im Paket steht, auch in `.zip` und Spielständen, und nennt dir die Datei. Ändern musst du sie selbst.
   **Bilder** heißen im Paket, an Nachmeldungen und im Berichte-Repo `picture_1.png`, `picture_2.png` und so weiter. Nennst du eines im Bericht beim Namen, steht dort der neue. Deine Originale behalten ihren Namen.
   **Spielstände** sind im Paket Kopien ohne Spielernamen, dein Original bleibt, wie es ist. Ist ein Spielstand ungewöhnlich aufgebaut, kommt er nicht ins Paket. Das Werkzeug sagt es und bietet die Seite an, die es im Browser versucht. In einem Spielstand, den du nur verlinkst, stehen die Namen noch.
   **Fehler, Vorschlag oder Frage?** Klingt dein Text danach, dass etwas nur nicht eingebaut ist („fehlt noch“, „zu wenig“, „not implemented“), erscheint über dem Beitrag ein Hinweis mit drei Knöpfen: **Fehler, so melden**, **💡 Als Vorschlag** (öffnet die Vorschau für einen Vorschlag) und **Als Frage** (setzt „Question: “ vor den englischen Titel). Er sperrt nichts, und nach deiner Wahl kommt er in diesem Fall nicht wieder. In der Vorschau fürs Berichte-Repo steht er auch.
   Screenshots prüft das Werkzeug nicht.

### 2.4 Discord

1. **▶ Schritt-Knopf** der Reihe nach drücken und jeweils in Discord einfügen (Strg + V):
   Suchwörter (Duplikate prüfen) → Titel → Nachricht 1 → Anhänge → weitere Nachrichten als Antwort.
   Auch die Anhänge kommen mit Strg + V hinein, alle auf einmal (Discord nimmt 10 Dateien je Nachricht). Den
   Paket-Ordner legt der Schritt selbst an. Der Knopf wartet die 5-s-Sperre des Forums ab.
2. **⌨ Mit Taste F8**: Haken setzen, dann in Discord bleiben: **F8** → Strg + V → **F8** → Strg + V … Ein kleines
   Fenster oben rechts zeigt, was gerade kopiert ist, und auch Hinweise, z. B. bei mehr als 10 Dateien. Nach dem letzten Schritt gibt F8 die Taste wieder frei.
   Solange der Haken gesetzt ist, reagiert F8 in keinem anderen Programm, auch nicht in Stellaris. Andere Taste:
   `einstellungen.json`, `discord_hotkey`, z. B. `Strg+Alt+N`.
   **Langer Bericht: kurzer Beitrag, Rest als Datei**: Passt der Bericht nicht in eine Nachricht, kommt eine gekürzte
   Fassung in den Beitrag und der volle Text als `report_details.md` in den Anhang. Die Kurzfassung bleibt immer ganz,
   gekürzt werden nur Problem und Ursache. Eine lange Lösung steht im Anhang, der Beitrag verweist darauf. Ohne Haken
   wird wie früher in mehrere Nachrichten geteilt.
3. Die Tags anklicken, die der letzte Schritt nennt, zum Beispiel „Open“, „Bug“, „Event“.
   **Link zum Beitrag** eintragen (in Discord: Rechtsklick auf den Beitrag → Link kopieren). Der Fall steht damit auf
   **gemeldet**. Später auf bestätigt, behoben oder abgelehnt stellen. **↗** öffnet den Beitrag in der
   Discord-App, ohne App im Browser.
4. Verwandte Fälle mit derselben Ursache (z. B. gleiches Muster in anderen Events) als **Antwort** im
   bestehenden Beitrag melden, nicht als neuen Bericht.

---

## 3. Lokalisierung (Reiter 🌐)

**▶ Scannen** (je nach Rechner etwa 10–40 s, ohne KI). Klick auf einen Eintrag zeigt Fundstelle und Texte.

| Status | Bedeutung |
|---|---|
| Fehlt EN + DE | Skript benutzt einen Schlüssel ohne Text – im Spiel steht der rohe Schlüssel (auch im Schiffsdesigner: Sektionen, `required_…`-Bauteile). Hinweis „Beleg“: ein Gegenstück hat Text. Hinweis „Ähnlicher Schlüssel … Tippfehler/Copy-Paste?“: vermutlich falsch benannt statt fehlend. |
| Datei-Fehler | kaputte Zeile, fehlendes BOM … („nicht eingerückt“ ist harmlos) |
| Schreibweise | Schlüssel nur mit anderer Groß-/Kleinschreibung vorhanden |
| Verweis ins Leere | Text bindet `$schlüssel$` oder `$MOD_…$` ein, den es nicht gibt – Stelle bleibt leer |
| Platzhaltertext | automatisch gebildeter Modifier-Name wie „Planet Administrators Unity Produces Mult“ |
| Doppelt | Schlüssel steht in der Mod mehrfach mit **verschiedenem** Text – einer davon ist überflüssig |
| Beschreibung fehlt | `_desc` fehlt, manchmal Absicht |
| DE fehlt / Unübersetzt | Übersetzungsarbeit – **kein Bugreport**; mit zoom klären, wie er sie haben will |

- **→ Sammelbericht**: alle sichtbaren Einträge als CSV + Bericht an zoom, in einem **eigenen neuen Fall**.
- **CSV-Export**: nur die Datei, z. B. für zoom.
- Erst Englisch vollständig, dann Deutsch.
- **👁 Vorschau** oder Doppelklick zeigt den Eintrag im Reiter „Texte & Vorschau“.

**Englisch vergleichen mit:** Auswahl aller Sprachen, die es in der Mod gibt. Angezeigt wird immer nur eine, Englisch ist der
Maßstab. „DE“ in der Tabelle oben steht dann für die gewählte Sprache. Daneben steht, wie viele Texte noch gleich wie Englisch
sind. Namen und einzelne Wörter zählen dabei nicht, dort ist Gleichheit normal. Ob eine Übersetzung gut oder aktuell ist, sagt
die Zahl nicht.

**Im Spiel?** steht bei Schiffskomponenten und Schiffssektionen ohne Text. Steckt ein Bauteil in keinem Schiff, lohnt sich keine Meldung.
- **ja, im Spielstand gesehen**: Es steckt in einem deiner Spielstände. Rechts steht, in welchem. Der Text fehlt also wirklich im Spiel.
- **vermutlich nicht**: Das Skript sperrt es für alle, oder die Technologie dafür fehlt oder ist gesperrt.
- **unklar**: bisher nicht gesehen. Das beweist nichts, eine Partie enthält nur einen kleinen Teil aller Bauteile.

Daneben steht der Spielstand, der es belegt. Über der Liste kannst du einen der letzten 10 gelesenen Spielstände auswählen, dann zählt nur dieser.
Voreingestellt ist „Alle“.

Ein Klick auf die Spalte sortiert. Je Scan liest das Werkzeug den neuesten Spielstand von bis zu 12 Partien und merkt sich alles Gesehene. Der erste
Scan dauert dadurch ein paar Sekunden länger, jeder weitere liest die nächsten Partien.

**Nur neue**: Sobald es einen Scan der vorigen Mod-Version gibt, zeigt der Haken nur, was seitdem dazugekommen ist. Unten
steht, wie viele Befunde neu und wie viele behoben sind. Nach jeder neuen Beta also einmal scannen.

### 3.1 Texte & Vorschau (Reiter 👁)

Für Texte, die dir beim Spielen auffallen, z. B. „Trace Fleet Deployments“ im Spionagemenü. Suche und Vorschau
laufen ohne KI und ohne Spiel. Die erste Suche nach dem Start dauert länger, weil die Mod eingelesen wird.

1. **Suchen**: Text so eingeben, wie er im Spiel steht, oder einen Schlüssel. Beim Tippen kommen Vorschläge: mit den Pfeiltasten und Enter
   oder per Klick öffnen, Esc schließt die Liste. Findet das Werkzeug nichts, zeigt es ähnliche Schreibweisen. Sonst zwei, drei
   Wörter ohne Zahlen und Namen nehmen, die setzt das Spiel erst ein. Mit dem Haken „nur fehlende“ und leerem Feld kommen alle fehlenden Texte.
2. **Vorschau** (rechts): was es ist, Icon oder Eventbild, wo es zu sehen ist, bei Bauteilen Slotgröße, Schiffsklassen und
   nötige Technologie, dazu alle zugehörigen Texte in Spielfarben und die Fundstellen. ⚠ beim Bild heißt: Das angegebene
   Icon ist nicht definiert oder die Datei fehlt. Ein Klick auf eine Fundstelle zeigt sie in der Fehlersuche.
3. **Korrigieren** (links): Deutsch oder Englisch ändern, die Vorschau läuft mit. **🖥 Lokal übersetzen** macht einen
   Vorschlag mit den Begriffen, die STNH schon benutzt – immer lesen. Fehlt ein Spielbefehl (`[…]`, `$…$`, `£…£`, `§`),
   warnt das Werkzeug. Angefangenes bleibt erhalten, auch nach einem Neustart, am Treffer steht dann ✎.
4. **＋ In die Sammlung**: Die Korrektur liegt damit in der Testmod. Neue Schlüssel nur nach Rückfrage.
5. Spiel neu starten, ansehen, Texte in der Sammlung markieren, **✓ im Spiel geprüft**.
6. **→ Bugreport**: macht aus den markierten (oder allen) Texten **einen** Bericht an zoom, in einem eigenen Fall. Lange
   Listen kommen als fertige `.yml`-Dateien in den Anhang. Danach ist die Sammlung für die nächsten Texte leer; die
   Korrekturen bleiben in der Testmod.

---

## 4. Log-Fehler und Mod-Versionen

### 4.1 Log-Fehler (Reiter 📄)

**▶ Auswerten** liest die Fehler, die Stellaris selbst ins `error.log` schreibt, ohne KI. In der Liste stehen auch die
Sicherungen aus `logs\backup`.

- Gleichartige Meldungen stehen in **einer** Zeile mit Anzahl, Datei und Zeile. Aufklappen zeigt die einzelnen.
- **Nur neue** (rot): gab es mit der vorigen Mod-Version noch nicht. Der Vergleich geht erst, wenn das Werkzeug Logs aus zwei
  Mod-Versionen kennt. Zeilennummern, Zahlen und Namen von Reichen und Flotten zählen dabei nicht.
- **Nur mit Skriptstelle**: blendet Meldungen ohne Datei aus.
- **Nicht mehr aufgetreten** heißt nicht sicher behoben: Manche Fehler kommen nur in bestimmten Partien vor.
- **→ Fall anlegen** macht aus der gewählten Zeile **einen** Fall mit Meldung, Codestelle und Log im Anhang. Von selbst legt
  das Werkzeug keine Fälle an. Gibt es schon einen, steht sein Status in der Spalte „Fall“.
- Mit einer Testmod im Playset stehen auch deren Fehler im Log.

### 4.2 Events & Flags (Reiter 🧩)

**▶ Prüfen** liest alle Skripte der Mod und des Grundspiels, ohne KI und ohne Spiel (etwa 10–20 s).

| Befund | Bedeutung | Sicherheit |
|---|---|---|
| Event fehlt | ein Effekt oder eine On-Action startet ein Event, das es nicht gibt | sicher |
| Event doppelt | dieselbe Event-ID steht mehrfach in der Mod | sicher |
| Nie ausgelöst | `is_triggered_only = yes`, aber keine Stelle startet es | bitte prüfen |
| Flag nie gesetzt | wird abgefragt, aber nie gesetzt, oder in einem anderen Bereich (z. B. Schiff statt Flotte) | bitte prüfen |
| Ziel nie gespeichert | `event_target:x` wird benutzt, aber nie gespeichert | bitte prüfen |

- **„bitte prüfen“ ist kein Beweis.** Manches setzt das Spiel selbst, anderes startet jemand mit der Konsole (z. B. in `STH_fixes.txt`).
  Kann ein Name im Spiel zusammengesetzt werden oder als Parameter hereinkommen, erscheint kein Befund.
- **🖼 Bilder prüfen** (eigener Knopf, einige Sekunden): Welche Bilder und Icons nennt das Skript, die es weder in der Mod noch im Grundspiel gibt?
  „sicher“ heißt: Die Datei oder der GFX-Name fehlt. „bitte prüfen“: Bauteilgruppen und Dinge ohne eigenes Bild, die man vielleicht nie sieht.
  Namen, die erst im Spiel zusammengesetzt werden, bleiben außen vor. Der Ordner von Stellaris muss eingestellt sein.
- **auch Reste aus Vanilla** zeigt zusätzlich, was STNH beim Ersetzen von Vanilla-Dateien abgeschaltet hat. Meist Absicht.
- **Nur neue**: geht ab der zweiten geprüften Mod-Version. Nach jeder neuen Beta also einmal prüfen.
  Ist eine Liste nur wegen dieses Hakens leer, steht das dort, mit dem Knopf **Alle zeigen**. Das gilt auch für Lokalisierung und Log-Fehler.
- **→ Fall anlegen** macht aus der gewählten Zeile einen Fall mit Codestelle, **CSV-Export** speichert die sichtbaren Zeilen.
- **🔬 MIDAS – Großprüfung …** sieht einen ganzen Bereich durch: alle **Anführereigenschaften** (rund 1.080, auch, ob es beim Stufenaufstieg immer etwas zu wählen gibt), alle **Staatselemente** ohne Ursprünge (rund 300), die **Ratsposten**, die zu keinem Staatselement gehören (rund 40), oder die **Waffen** (rund 1.430): fehlende Kampfwerte, Namen und Icons, Verweise ins Leere und Stufen, die schwächer sind als ihr Vorgänger. Der Bereich **Traditionen** (rund 570) nimmt Traditionen, Kategorien und Aufstiegsvorteile mit allen Varianten je Reich durch: Texte, leere Tooltips, fehlende Wirkung und Verweise ins Leere. Der Bereich **Ursprünge** (rund 75, dazu 112 vorgegebene Reiche) sieht nach, ob es Startsystem, Startflagge, Eigenschaften und die Gaben beim Start gibt. Abgeschaltete werden nur gezählt. Dazu kommen die Bereiche **Verweise in Texten**, **Gebäude und Stellen**, **Namen der Stellen**, **Kosten ohne Wirkung** und **Verlauf im Spielstand**.
  - **Bei den Eigenschaften** zählt „randomized = no“ ohne Wirkung als abgeschaltet, wenn kein Skript sie nennt. Ohne KI fallen auch auf: derselbe Wert zweimal in einem Block mit verschiedenen Zahlen, und eine Stufe, die nicht ihre Vorstufe ersetzt. Die KI sieht zu einer Eigenschaft auch, was Events und Skriptwerte mit ihr machen.
  - **▶ Prüfen, ohne KI** (wenige Sekunden) findet, was sicher ist: Text fehlt, ist auf Deutsch noch Englisch oder zeigt einen Schlüssel; eine Eigenschaft hat keine Wirkung; das Grundgewicht ist
    mindestens dreimal so groß oder klein wie im Grundspiel. Höhere Stufen ohne eigenen Text zählen nicht, sie benutzen den der ersten.
    Bei Staatselementen: Texte, Namen der Modifikatoren im Tooltip, Texte des Ratspostens und Gebäude, die der Text nennt, die es aber nicht gibt oder die abgeschaltet sind.
    Staatselemente ganz ohne Wirkung stehen als **Verdacht** da, denn die Wirkung kann in einem Event oder einer Technologie stecken. Gemeldet wird das nur, wenn der Tooltip etwas verspricht und nicht alles wie im Grundspiel ist. Fragt ein Skript nur für einen Text, ein Bild oder das Verhalten der KI-Reiche danach, zählt das nicht als Wirkung. Dabei steht, ob das Grundspiel eine Wirkung hat.
    Bei Ratsposten dasselbe für Texte, Modifikatoren und Gebäude. Die Posten der Herrscher zählen mit. Posten mit Staatselement stehen bei den Staatselementen.
  - **Verweise in Texten** kommt ganz ohne KI aus. Texte zeigen oft auf andere Dinge: `['building:building_x']` auf ein Gebäude, `['concept_x']` auf einen Begriff, `$schlüssel$` auf einen anderen Text. Das Werkzeug sieht nach, ob es das Ziel gibt
    und ob es abgeschaltet ist, und nennt, was vielleicht gemeint war. Eine Zeile ist ein Ziel, auch wenn es in vielen Texten vorkommt. **sicher** sind nur Texte, die STNH selbst geschrieben oder geändert hat und die wohl jemand zu sehen bekommt.
    **Verdacht** steht bei Texten, die unverändert aus dem Grundspiel stammen oder vermutlich nirgends erscheinen. Platzhalter, die das Spiel selbst füllt, zählen nicht.
  - **Gebäude und Stellen** rechnet aus, welche Reichsart (gewöhnlich, Undine, Borg, Schwarm, Maschine) was bauen und welche Stelle besetzen darf. **Passt nicht zum Reich** heißt: Ein Bonus gilt einer Stelle, die keine der Reichsarten hat, die das Gebäude bauen dürfen. **Stellen ohne Bewohner** heißt: Eine Zone gibt Stellen, die dort niemand besetzen darf. Beides ist nur ein Verdacht.
  - **Namen der Stellen** hält Name, Beschreibung und Rohstoffe jeder Stelle nebeneinander, auch die umbenannten: „Biomasse“ sind bei den Undine die Versorgungsgüter. **Name passt nicht zum Rohstoff** ist eine Frage für die lokale KI. **Stelle gibt es nicht** heißt: Ein Tooltip beschreibt eine Stelle, die nirgends definiert ist. Namen ohne Rohstoff (Priester, Botschafter) sind nie ein Fund.
  - **Kosten ohne Wirkung** vergleicht jeden Modifikator für Kosten, Unterhalt und Ertrag mit den Wirtschaftskategorien, nach denen das Spiel wirklich rechnet. **Angezeigt, wirkt aber nicht** steht bei Rabatten auf Bergbau- und Forschungsstationen, dabei steht, was stattdessen wirken müsste. **Erst im Spiel prüfen** sind dieselben Rabatte für militärische Stationen. **Unbekannter Modifikator** heißt: Keine Kategorie erzeugt den Namen, und das Grundspiel benutzt ihn nie. Alles bleibt ein Verdacht, bis jemand im Spielstand nachgezählt hat.
  - **Verlauf im Spielstand** braucht mehrere Spielstände derselben Partie. **Spielstände auswerten …** (rechts oben), dann **Spielstände wählen …** und **▶ Auswerten**. Es liest nur, immer einen nach dem anderen, und startet nicht, solange Stellaris läuft. Einen Spielstand aus einer anderen Partie lehnt es ab.
    Die Tabelle zeigt je Reich: Bankrott, Mangel über Jahre, Ausgaben über Einnahmen und verlorene Schiffe. Der Zeitraum ist nie genauer als deine Spielstände: „zwischen 2152 und 2162“. Ein Fund entsteht nur, wenn eine Gruppe (Reichsart oder Herkunft) deutlich häufiger betroffen ist als alle übrigen, immer mit beiden Zahlen. Du kannst auch nach einer Flagge oder nach markierten Reichen vergleichen.
    Die Funde stehen danach in MIDAS und lassen sich dort von Claude gegenprüfen.
  - **🖥 Mit der lokalen KI prüfen** fragt in etwa 100 Häppchen: Passt der Text zur Wirkung? Passt die Wirkung zur Klasse? Widerspricht sich etwas? Lohnt sich die hohe Stufe? Bei Staatselementen etwa 30 Häppchen: Passt der Text zur Wirkung? Gibt es überhaupt eine? Ist es ein Überbleibsel aus Vanilla? Bei Ratsposten 4 Häppchen. Es gilt das Modell aus der oberen Reihe.
    Solange ist das Werkzeug beschäftigt, am besten also über Nacht. Der PC geht dabei nicht von selbst in den Standby. Läuft Stellaris, wartet die Prüfung.
  - Jedes Häppchen wird sofort gespeichert. **⏹ Nach diesem Häppchen anhalten** oder das Fenster schließen, später noch einmal klicken: Es geht beim Rest weiter, auch nach einem Neustart.
    Nach einer neuen Mod-Version wird nur geprüft, was sich geändert hat.
  - **Ist es logisch?** Bei den Anführereigenschaften sieht MIDAS auch nach, wer eine bekommt: **Passt nicht zur Klasse** heißt, ein Skript legt zum Beispiel einen Forscher mit einer Eigenschaft an, die nur Beamte haben dürfen. **Gibt es nicht** heißt, eine Eigenschaft wird vergeben, ist aber nirgends definiert. Eine Zeile je Eigenschaft und Klasse, mit allen Stellen. Als Verdacht kommen dazu: eine höhere Stufe, die für weniger Klassen gilt, eine Bedingung, die eine erlaubte Klasse immer ausschließt, eine Wirkung, die einer erlaubten Klasse nichts nützt, ein Symbol für die falsche Klasse und ein Skript, das eine Eigenschaft nach einem Klassenwechsel vergibt. Was im Grundspiel genauso ist, fehlt.
  - **Passt nicht zum Reich:** Manche Eigenschaften geben dem Heimatplaneten des Anführers Arbeitsplätze, Kollektive (Undine, Borg, Schwärme, Maschinen) gehen bei einigen leer aus. Immer nur ein Verdacht. Vorsicht beim Nachprüfen im Spiel: Der Effekt gilt, sobald der Anführer im Reich ist, auch ohne Posten. Ein Vergleich vor und nach dem Ernennen zeigt deshalb nichts.
  - **Rat im Spielstand …** (rechts oben, nur bei den Anführereigenschaften) zählt in einem Spielstand je Reich, wie viele Ratsmitglieder ab Stufe 4 keine Unterklasse haben. Zur Auswahl stehen nur Spielstände, die mit der installierten Fassung gespeichert sind. Gelesen wird erst nach dem Klick auf **▶ Zählen**. Die Zahl stimmt, ob es ein Fehler ist, entscheidet das Team.
  - **Karten:** Was das Werkzeug ohne KI für verdächtig hält, bekommt eine Karte: die Regel, die Stellen aus Mod und Grundspiel, der Beleg und genau eine Frage. **🖥 Mit der lokalen KI prüfen** stellt sie einzeln, die Antwort ist ja, nein oder unklar und zählt nur mit einem wörtlichen Zitat. Was am Code eindeutig ist, überspringt diesen Schritt.
    „Nein“ ist zugeklappt, der Filter **Stand** zeigt es. Lässt du Claude gegenprüfen, gehen je Regel bis zu zwei „nein“ als Stichprobe mit, die Rückfrage nennt die Zahl. In **Trefferquote …** steht je Regel, wie oft „ja“ und „nein“ gestimmt haben.
    Der Beleg sagt, was wirklich feststeht: „steht im Code“, „im Spielstand nachgezählt“ (immer mit dem Datum im Spiel) oder „nur in der Anzeige gesehen“. Eine Anzeige im Tooltip beweist nicht, dass etwas wirkt.
  - **sicher** steht so in den Dateien, kann aber Absicht sein. **Verdacht** kommt meist von der lokalen KI und ist oft falsch, je kleiner das Modell, desto öfter. Behauptungen ohne wörtliches Zitat fallen von selbst weg.
  - **☁ Von Claude gegenprüfen**: Zeilen mit „Verdacht“ markieren und klicken. Vorher steht da, wie viele Anfragen das werden (bis zu fünf Zeilen je Anfrage). Claude sieht selbst in den Dateien nach, das Urteil steht
    in der Spalte „Urteil“, der Grund unten. Widerlegtes wird grau. Ist das Kontingent leer, bleibt der Rest markiert und lässt sich später fortsetzen. Von selbst fragt die Großprüfung Claude nie.
  - **Urteil:** Diese Spalte ist nie leer: „sicher“, „bestätigt“, „widerlegt“ oder „unklar“ mit der Quelle dahinter (Entwickler, Test im Spiel, Claude). Gibt es noch keines, steht dort, wo die Karte gerade ist: „vom Werkzeug gefunden“ oder „lokale KI: ja“. Ein Urteil kommt nie von der lokalen KI. Rechts neben der Trefferquote steht, wie viele Verdachtsfälle noch warten. Ein Klick darauf zeigt genau diese.
  - **Trefferquote:** Unter dem Stand steht, wie viele geprüfte Funde der lokalen KI gestimmt haben, zum Beispiel „13 von 21“. **Trefferquote …** zeigt das je Modell und Art der Frage. Prozent erscheint erst ab 20 geprüften Funden. Wie viele Fehler die KI übersieht, sagen nur die Benchmarks.
  - **Prüfsteine …** (rechts neben der Trefferquote) sieht nach, ob die Regeln die bekannten Fehler wiederfinden, ohne KI. Je Regel steht da: wiedergefunden, übersehen, hier behoben (den Fehler gibt es in dieser Fassung nicht mehr), falsche Treffer, neu und bestätigt, noch ohne Urteil. Die bekannten Fehler waren auch die Vorlagen der Regeln. Wichtiger als alles wiederzufinden sind deshalb wenige falsche Treffer und Funde, die noch niemand kannte.
  - **✎ Urteil eintragen …** ist für Funde, die außerhalb von MIDAS geprüft wurden, oder um ein Urteil zu ändern. Auch ein sicherer Fund lässt sich so als **kein Fehler** ablegen, zum Beispiel eine Hilfseigenschaft. Er fehlt danach in den Vorschlägen und kommt erst wieder, wenn sich der Eintrag ändert. Urteile bleiben, auch wenn der Eintrag später neu geprüft wird.
  - **Unbestätigtes geht nicht hinaus:** Ein Fall aus einem Verdacht trägt das Schild „Unbestätigt“. Kopieren für Discord, Melden ins Berichte-Repo und der Status „bereit“ sind gesperrt, bis Claude den Fund bestätigt oder du ihn im Spiel gesehen hast. **Trotzdem melden …** geht nach einer Rückfrage, dann steht es ganz oben im Bericht. Fälle, die du selbst angelegt hast, sind nie gesperrt.
  - **Weiterarbeiten, während MIDAS läuft:** Fälle öffnen, bearbeiten, anlegen, melden, Status, Tags, Verlauf mit Entwicklern, Testplan und Testmod gehen weiter. Gesperrt ist nur, was KI oder Suche braucht, und der Wechsel des Mod-Ordners. Ein Klick darauf nennt unten den Grund. Oben links steht, wie weit MIDAS ist, ein Klick holt das Fenster nach vorn.
  - **Weiterarbeiten, während Claude an einem Fall arbeitet:** Dasselbe gilt für „☁ Mit Claude prüfen“ im Verlauf mit dem Entwickler, für die Rückfrage an Claude und für „Mit Claude analysieren“. Das Ergebnis kommt in den Fall, für den du gefragt hast, auch wenn inzwischen ein anderer offen ist. Oben links steht „☁ Claude arbeitet, zum Fall“, ein Klick führt dorthin. Es läuft immer nur eine Anfrage zugleich. Liegt der Fall inzwischen im Archiv, steht die Antwort dort. Ist er gelöscht, liegt sie im Debug-Ordner, und unten steht ein Hinweis.
  - Eine Zeile ist eine Ursache. Zeilen markieren und **Entwürfe anlegen**: ein Entwurf je Zeile. Wofür es schon einen Fall gibt, steht grau da.
  - **💡 Sammelfälle vorschlagen …** (rechts neben der Suche) fasst neue Funde nach festen Regeln zusammen, ohne KI: gleiche Art des Fehlers und gleiche Zuständigkeit. Vorgewählt sind nur sichere und bestätigte, Widerlegtes fehlt. „Auf Deutsch noch Englisch“ ist erst nach einem Urteil vorgewählt, denn oft ist derselbe Text richtig: gleiche Wörter oder Eigennamen. Fehlende Texte sind es gleich. Nennt ein anderer Fall denselben Eintrag schon, steht er in der Spalte **Vielleicht schon in** und der Fund ist nicht vorgewählt. Sieh dort nach, bevor du ihn dazunimmst: Derselbe Name kann auch einen anderen Fehler haben. „7 Ursachen, 65 Einträge“ heißt, dass 7 Fehler zusammen 65 Einträge treffen. Du kannst Funde herausnehmen oder dazunehmen, Vorschläge zusammenlegen und den Titel ändern. Gibt es schon einen passenden Sammelfall, schlägt das Werkzeug vor, dort anzuhängen. Angelegt wird nur, was du markierst.
  - **Als ein Sammelfall …** legt alle markierten Funde in einen einzigen Fall, eine Zeile je Fund mit Datei und Zeile, auf Deutsch in der Beschreibung und auf Englisch im Bericht. Den Titel kannst du ändern. Du kannst sie auch an einen
    bestehenden Fall anhängen: Was dort schon steht, kommt nicht doppelt. Ist der Fall schon gemeldet, liegt danach eine englische Nachmeldung bereit (➕, Kapitel 6). Jeder Fund im Sammelfall gilt danach in der Großprüfung als bekannt.

### 4.3 Mod-Versionen (Reiter 🔄, nur Beta)

**▶ Was ist neu?** vergleicht zwei Beta-Versionen aus dem Git-Verlauf (nur lesen, Fork muss nicht offen sein).

**Neues Spiel?** Manche Änderung wirkt nicht in einem laufenden Spielstand. Bei Karten steht „Neues Spiel nötig“, bei vorgegebenen Reichen, Startsystemen, Ursprüngen und Events, die nur beim Spielstart laufen, „Wahrscheinlich neues Spiel nötig“. Das zweite ist eine Vermutung. Steht nichts da, weiß das Werkzeug es nicht.
Am Fall gibt es dafür den Haken **Braucht ein neues Spiel** (Bugreport und „💬 Entwickler …“). In „Meldungen“ steht dann 🆕 vor dem Status.

- **🪐 Stellaris-Fassungen vergleichen …** (Reiter Mod-Versionen) zeigt, was ein Update des Grundspiels für die Mod heißt:
  - **📦 Stand sichern** vor dem Update drücken, danach ist der alte Stand weg. Das Werkzeug erinnert mit einer Zeile daran. Gesichert werden nur Textdateien, gepackt rund 15 MB. Der Spielordner wird nur gelesen, die Datei bleibt auf deinem PC. Wo die Stände liegen, steht im selben Fenster, **Ordner ändern …** zieht sie auf Wunsch um.
  - Danach zwei Fassungen wählen und **▶ Vergleichen**. Ganz oben steht eine kurze Liste **Was ist wahrscheinlich kaputt?**, das Schwerste zuerst: Namen, die es im Grundspiel nicht mehr gibt und die die Mod noch benutzt, dann eigene Fassungen der Mod, denen etwas Neues aus dem Grundspiel fehlt, dann fehlende Texte. Darunter zugeklappt die drei vollständigen Gruppen.
  - **Vielleicht schon in** nennt einen Fall, in dem derselbe Name steht. **Bekanntes ausblenden** lässt diese Zeilen weg. Derselbe Name kann aber auch einen anderen Fehler haben.
  - **Nach einem Update der Mod** noch einmal vergleichen: Unten steht, was erledigt ist, was geblieben ist und was neu dazukam, und das Erledigte hat eine eigene Gruppe.
  - **🔬 In MIDAS weiter prüfen** öffnet die Liste als Bereich „Update des Grundspiels“. Dort entscheidest du selbst, oder du fragst die lokale KI oder Claude. Alles bleibt bis dahin ein Verdacht.
  - Jeder Treffer ist ein Hinweis, kein Fehler. **＋ Fall aus markierten Treffern** macht daraus einen Entwurf mit Namen und Pfaden, ohne den Code des Spiels.
Voreingestellt ist deine zuletzt installierte Version gegen die aktuelle.

- Verglichen wird nach Events, Skriptobjekten und Textschlüsseln, nicht nach Zeilen. Klick zeigt alt und neu.
- **Betrifft** zeigt oben, was zu deinen Fällen gehört (auch archivierten): vielleicht ist ein Fehler behoben.
- „Testmod-Datei – Kopie ist veraltet“: Datei in der Testmod herausnehmen, neu übernehmen, Änderung neu eintragen.
  Sonst überschreibt deine alte Kopie die neue Version.
- Holt Fork eine neue Beta, meldet das Werkzeug das im Protokoll und liest die Mod-Dateien neu ein.

---

**Kosten:** Die lokale KI kostet nichts. Vor jeder Anfrage an Claude fragt das Werkzeug und nennt, wie viele es höchstens werden. „Automatisch“ fragt erst, wenn die lokale KI unsicher ist; bei
„Nein“ bleibt ihr Ergebnis stehen. **Nicht mehr fragen** schaltet das ab, unter ⚙ Einstellungen lässt es sich wieder einschalten. Ist das Kontingent aufgebraucht, steht da, ab wann es weitergeht,
wenn Claude Code es nennt. Geschätzt wird nichts.

**Tabellen:** Passt etwas nicht hinein, erscheint unten ein Rollbalken (oder das Mausrad zur Seite kippen, oder Umschalt + Mausrad). Zwischen den Überschriften stehen dünne Linien: Ziehen ändert die Breite, **Doppelklick auf die Linie** passt sie dem Inhalt an, wie in Excel. Gezogene Breiten merkt sich das Werkzeug je Tabelle. **Rechtsklick auf eine Überschrift** passt eine oder alle Breiten an oder setzt sie zurück.
**Filtern:** Klick auf das kleine **▾** an einer Überschrift (oder Rechtsklick darauf → **▾ Filtern …**) zeigt alle Werte der Spalte mit Haken und Anzahl. Mehrere Haken heißt „eins davon“, Filter in mehreren Spalten gelten alle zugleich. Über der Liste steht, was gefiltert ist, ein Klick darauf nimmt es weg, **Alle Filter löschen** alles. **Strg + Umschalt + L** öffnet das ohne Maus. **💾 Merken …** speichert die Filter unter einem Namen, zum Beispiel „Offene Undine-Fälle“. Du findest sie im Rechtsklick auf eine Überschrift unter **Gemerkte Filter**, dort lassen sie sich auch umbenennen und löschen. Beim nächsten Start ist nichts gefiltert. Das gibt es in Meldungen, MIDAS, Lokalisierung, Texte, Mod-Versionen, den Treffern der Fehlersuche, „Ähnliche Fehler“ und den Benchmarks.
 **Strg + A** markiert alle sichtbaren Zeilen, wo man mehrere markieren kann. **Strg + C** kopiert die markierten Zeilen mit Überschriften, in Excel landet jede Angabe in ihrer Spalte, nie als Formel. Rechtsklick auf eine Zeile kopiert auch **nur diese Zelle**. Unter Rechtsklick auf eine Überschrift → **Spalten** blendest du Spalten ein und aus. **Überschrift mit der Maus ziehen** verschiebt eine Spalte, ohne Maus geht es mit **Nach links** und **Nach rechts**. Das merkt sich das Werkzeug, **Standard wiederherstellen** setzt beides zurück. **Als CSV speichern …** schreibt, was gerade zu sehen ist, für Excel. Ein Klick auf eine Überschrift sortiert aufsteigend (▲), der zweite absteigend (▼), der dritte stellt die alte Ordnung wieder her. **Umschalt + Klick** nimmt eine weitere Spalte dazu, z. B. erst nach „Analyse“ (▲1) und darin nach „Status“ (▲2), höchstens drei. Buchstaben tippen springt zum ersten passenden Eintrag,
zuerst in der sortierten Spalte. Bei den Abhängigkeiten bleibt die Reihenfolge, sie zeigt die Verschachtelung.
**Suche in Texten:** **Strg + F** in jedem Textfeld, z. B. in den Fundstellen. Eingabe springt weiter, Umschalt + Eingabe zurück, Esc schließt. Ein markiertes Wort wird gleich übernommen.

**Zweiter Monitor:** Alle Fenster öffnen sich dort wieder, wo du sie zuletzt hattest. **⧉** (rechts neben den Reitern „Fundstellen“, „KI-Analyse“ … und über der Vorschau des Bugreports) zeigt den Text
im eigenen Fenster. Er läuft dort mit, auch während eine KI schreibt, und das Fenster bleibt stehen, wenn das Werkzeug verkleinert ist. Ändern lässt er sich dort nicht.

## 4b. Testplan

**✅ Testplan** oben rechts öffnet ein eigenes Fenster mit den Punkten, die du in diesem Durchgang prüfen willst. Es kann auf einem anderen Monitor liegen, auch wenn das Werkzeug verkleinert ist.

- **🌐 Pläne der Entwickler …** holt offene Testpläne von der [Seite des Berichte-Repos](https://spock55000.github.io/stnh-reports/): auswählen, ansehen, einlesen. Stand und Notizen bleiben, wenn du einen Plan später noch einmal holst. Deine eigenen Punkte ändert ein Plan nie,
  auch wenn sie genauso heißen. Am Punkt steht, aus welchem Plan er stammt. Ergebnisse schickt das Werkzeug nicht zurück.
  Dabei geht das Werkzeug selbst ins Internet, aber nur nach deinem Klick, nur lesend und nur zu dieser einen Seite, ohne Anmeldung und ohne Angaben über dich oder deinen PC.
- **Aus Datei …** liest eine Textliste: je Punkt eine Zeile `[ ] 1.2 Handel` (`[x]` = schon in Ordnung), darunter eingerückt die Beschreibung. Zeilen mit `Richtig: …`, `Fehler: …`, `Reich: …` und `Notiz: …` (auf Englisch `Expected: …`, `Wrong: …`, `Empire: …`)
  kommen an ihren Platz. Nicht eingerückte Zeilen davor sind die Überschrift. Was sich nicht zuordnen lässt, zeigt ein Klick auf die Überschrift.
- **Reich …** trägt das Reich für alle Punkte ohne eigenes ein, auch für eine schon eingelesene Liste. Beim Einlesen kommt die Frage von selbst, mit einem Vorschlag aus dem Text.
- **Letzte Datei neu einlesen** oder dieselbe Datei noch einmal wählen: Geänderte Texte kommen herein, Stand und Notizen bleiben, gelöscht wird nichts.
- **＋ Punkt** und **✎ Ändern** zum Eintippen. Sortiert wird nach Reich, darin nach Überschrift.
- **Ja, passt**, **Nicht prüfbar** und **Später** springen zum nächsten offenen Punkt. Bei **Nein, Fehler** bleibt der Punkt stehen, damit du eine Notiz schreiben kannst.
- **Nein, Fehler** legt außerdem einen Entwurf an, mit Uhrzeit, Bild und neuestem Spielstand. Also: im Spiel Win + Shift + S, Bereich wählen, dann auf „Nein, Fehler“ tippen. Der offene Fall
  bleibt, wie er ist, analysiert wird nichts. **↗ Entwurf öffnen** führt hin. Ein Bild wird nur einmal benutzt. Liegt noch ein altes in der Zwischenablage, bitte im Entwurf mit ✕ entfernen.
- **🔗 Fall verknüpfen …** ist für Punkte, die einen schon gemeldeten Fall nachprüfen. In einer Textliste geht es auch mit der Zeile `Fall: 2026-12-25_232901` (die Kennung ist der Dateiname des Falls).
  - **Ja, passt** trägt dort einen Nachtest ein, der Fall wird „Tester sagt: behoben“. Gehören mehrere Punkte zum selben Fall, erst wenn alle passen. Der Nachtrag liegt danach bereit (**➕ Nachtrag …**), gesendet wird er nur von dir.
  - **Nein, Fehler** öffnet „Nachgetestet“ mit „weiterhin vorhanden“ und deiner Notiz, statt einen zweiten Fall anzulegen. **Das ist ein anderer Fehler** legt doch einen Entwurf an.
  - Änderst du die Antwort, bekommt der Fall seinen vorigen Status zurück, wenn ihn seitdem niemand geändert hat.
  - Ist nichts verknüpft, der Punkt klingt aber nach einem gemeldeten Fall, fragt das Werkzeug vor dem neuen Entwurf. Von selbst verknüpft es nie.
- **Mit dem Finger:** Wischen rollt Liste, Text und Notiz, Tippen wählt einen Punkt aus. Die Bildlaufleisten sind dafür breiter.
- Über dem Spiel ist das Fenster nur im Fenstermodus oder randlos zu sehen, nicht im echten Vollbild.
- **Alles wieder offen** beginnt einen neuen Durchgang: Stand und Notizen werden geleert. Vorher wird alles in `testplan_<Datum>_<Uhrzeit>.json` gesichert. Entwürfe bleiben, wie sie sind.
- Gespeichert wird nach jeder Änderung von selbst in `testplan.json` neben dem Werkzeug. Rechts über der Notiz steht, wann zuletzt.

## 4c. Nach dem Spielen

Läuft das Werkzeug beim Spielen nebenher, zeigt es nach dem Beenden von Stellaris eine kurze Übersicht:

- **Neue Meldungen im error.log**: solche, die in keinem früheren Log standen. Markierte kommen in den Entwurf, die ersten fünf sind schon markiert. Beim allerersten Mal gibt es noch keinen Vergleich.
- **Letzter Spielstand** und **neue Screenshots** seit dem Start, aus dem Spiel (F11) und von Windows. Was nicht dazugehört, bitte abwählen.
- **Absturz**: Ist Stellaris abgestürzt, steht das oben, mit Datum und Uhrzeit. Mit dem Haken kommt der Absturzbericht in den Entwurf.
- **Lohnt sich ein Entwurf?** Bekannte Meldungen erklärt das Werkzeug in einfachen Worten, wenn du die Zeile anklickst. Es sagt nur, was die Meldung selbst sagt. Unbekannte bleiben ohne Erklärung.
- **→ Entwurf anlegen** macht daraus einen Fall in „Meldungen“. Der offene Fall bleibt, wie er ist.
- Abschalten: Haken im Fenster oder unter **⚙ Einstellungen**. Im Anfänger-Modus erscheint sie nicht. Am Spiel ändert das Werkzeug nichts, es sieht nur nach, ob es läuft.

## 4d. Benchmarks: Wie gut ist welche lokale KI?

**📊 Benchmarks** oben neben dem lokalen Modell (Stufe Experte) prüft deine lokalen Modelle mit Fällen, deren Lösung feststeht.

- **Größe** wählen, Modelle ankreuzen, **▶ Start**. Die Modelle laufen nacheinander.
    - **klein:** 20 erfundene Einträge, ohne Mod. Auf jedem Rechner gleich, darum am besten zum Vergleichen.
    - **mittel:** dazu 20 echte Staatselemente und drei Analysen.
    - **groß:** dazu zwei weitere Analysen, alles dreimal. Zeigt, wie zuverlässig ein Modell ist.
- **Bewertet wird ohne KI**, Claude wird nie gefragt. Eine Gesamtnote gibt es nicht: Gefundene Fehler, falsche Alarme und Zeit stehen nebeneinander. „Zitat falsch“ zählt Behauptungen, die sich nicht belegen ließen,
  „Anderer Grund“ Meldungen zu einem fehlerhaften Eintrag, die den eigentlichen Fehler nicht nennen. Drei echte Einträge lassen sich aus dem, was die KI sieht, **nicht entscheiden**. Sie stehen in einer eigenen Spalte und sind kein falscher Alarm.
- Eine Aufgabe anklicken zeigt unten Antwort und Lösung. Bei einer Analyse kannst du das **Urteil ändern**, denn Suchmuster können sich irren. Es steht dann „von Hand“ dabei.
- **↻ Neu bewerten** erscheint über der Tabelle, wenn Läufe aus einer älteren Version da sind, mit ihrer Anzahl („6 Läufe haben eine alte Bewertung“). Es bewertet die gespeicherten Antworten nach den heutigen Regeln, ohne KI und in Sekunden. Urteile von Hand bleiben.
  Bis dahin stehen alte und neue Läufe nicht im selben Vergleich. Für mittel und groß muss dieselbe Fassung der Einträge installiert sein.
- **Anhalten und fortsetzen** geht jederzeit, auch nach einem Neustart. Gespeichert wird nach jeder Aufgabe, in `benchmarks/ergebnisse`.
- **Nie neben Stellaris:** Läuft das Spiel, startet nichts. Startest du es währenddessen, bricht die Aufgabe sofort ab. Danach geht es erst auf einen Klick weiter.
- Ist ein Fehler in einer neuen Mod-Version behoben, steht dort „überholt seit …“, und der Fall zählt nicht.
- **Vergleichen:** Mehrere Läufe markieren (Strg oder Umschalt + Klick), dann zeigt der Reiter **Vergleich** Balken für Treffer und Dauer und je Fall, wer ihn gelöst hat. Es zählen nur Fälle, die alle Läufe gemeinsam haben.
- **Bericht speichern …** zeigt erst alles, was hineinkommt: Ergebnisse, Modell, Bauteile des Rechners, Tempo und Versionen. Antworten der KI, Namen und Pfade stehen nie darin. Den Modellnamen kannst du ändern. Gespeichert wird eine JSON-Datei
  und daneben ein lesbarer Text. Verschickt wird nichts: Wer einen Bericht weitergeben möchte, legt ihn in `benchmarks/berichte`.
- **Berichte einlesen …** nimmt Berichte von anderen dazu. Was in `benchmarks/berichte` liegt, erscheint von selbst.

**📐 Regeln messen …** (oben im Fenster „Benchmarks“) zeigt, ob eine neue Regel in `regeln.md` der lokalen KI wirklich hilft:

1. **Woran die lokale KI scheitert:** alle Fälle, zu denen es eine Antwort der lokalen KI und eine geklärte Ursache gibt, beides nebeneinander. Geklärt ist sie von Claude, vom Entwickler (Verlauf) oder durch den Status ab „bestätigt“. Du wählst **richtig**, **teilweise** oder **falsch**, das Werkzeug schlägt nur etwas vor. Bei wenig Übereinstimmung steht dort „unklar, bitte lesen“: Dieselbe Ursache lässt sich mit anderen Namen beschreiben.
2. **☁ Regelentwurf aus markierten Fehlgriffen** fragt Claude nach höchstens drei allgemeinen Regeln. Nennt ein Entwurf etwas aus einem Fall, steht eine Warnung dabei. Du kannst ihn ändern oder selbst Regeln schreiben.
3. **▶ Vergleichen** lässt dasselbe Modell dieselben Fälle zweimal lösen, mit den Regeln von heute und mit dem Entwurf. Fälle, aus denen die Regel stammt, zählen getrennt: Bei ihnen sieht jede Regel gut aus.

`regeln.md` ändert sich dabei nie. Hilft ein Entwurf, kommt er wie bisher über einen Pull Request hinein. Deine Fälle bleiben auf deinem PC, sie stehen auch in keinem Bericht der Benchmarks.

## 5. Debug-Protokoll

Jeder Schritt wird mit Zeitstempel im Ordner `debug` festgehalten: Screenshot, gelesener Text, Suchkontext,
jeder KI-Aufruf mit Prompt und Antwort (Dauer, Token, Token/s, Anteil Grafikspeicher), Testmod-Änderungen,
Testergebnisse, Bugreport, Programmfehler (`debug\fehler.log`).

- Der Ordner heißt wie der Fall: `<Fall-ID>_<Titel>`. Jede Analyse und jede Rückfrage ist eine **Runde**; Dateien tragen
  ihre Nummer (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` im Fall-Ordner – Tabelle aller Runden mit Frage, Urteil und Testergebnissen.
- `debug\_laeufe\<Startzeit>.log` – **was du im Werkzeug bedient hast**, je Programmlauf und getrennt von den Fällen: Knöpfe, Haken, Filter, markierte Zeilen, Tasten,
  Fenster und Rückfragen mit deiner Antwort, dazu nach jeder Bedienung, wie viele Zeilen eine Liste zeigt. Getippter Text steht nicht darin, nur Feld und Länge. Titel von Fällen
  können in Meldungen vorkommen. Die letzten 20 Läufe bleiben liegen, je höchstens 2 MB. Stimmt etwas nicht: Uhrzeit merken und die neueste Datei zeigen.
- `debug\letzte.txt` – zuletzt bearbeiteter Fall. Für Claude im Chat reicht: „Schau in debug\letzte.txt“.
- **📂 Debug** in der Fehlersuche öffnet den Ordner des aktuellen Falls.
- **🧹 Debug-Ordner aufräumen** (unter ⚙ Einstellungen): Liste aller Ordner mit Titel, Datum und Größe. „⚠ kein Fall mehr“ heißt, dass es den
  Fall dazu nicht mehr gibt. Ausgewählte kommen nach einer Rückfrage in den Papierkorb. Der offene Fall und `fehler.log` bleiben immer.
- **Debug-Verlauf** (kleiner Knopf unten rechts): diese Aufzeichnung live in einem eigenen Fenster, nur zum Lesen. „Zeigen“ wählt eine Art, z. B.
  Fall oder KI, Fehler stehen immer dabei. Strg + F sucht, „📂 Ordner öffnen“ führt zu den Dateien. Wer hochrollt, liest in Ruhe weiter.
- **Protokoll** (daneben): alle Statusmeldungen seit dem Start. Beide Fenster merken sich ihren Platz und gehen beim nächsten Start wieder auf,
  wenn sie beim Beenden offen waren.
- **🛠 Problem melden** (kleiner Knopf unten rechts, auch in ⚙ Einstellungen → Wartung und → Über und im Debug-Verlauf, nach einem Fehler im Werkzeug steht „⚠“ am Knopf): für Fehler im Werkzeug selbst, nicht in der Mod. Der frühere Absturzbericht steckt darin.
  Ein Titel und drei kurze Felder, dazu stellt das Werkzeug selbst zusammen: Version, Abstürze und Programmfehler, das Ergebnis von „Einrichtung prüfen“, einige Einstellungen, welche KI benutzt wurde und die letzten Knöpfe. **Der offene Fall**, **die letzte Anfrage an eine KI** und **ein Bild** kommen nur mit, wenn du es willst. Bei einem falschen Ergebnis der KI bitte die Anfrage mitgeben.
  Schlüssel, Anmeldungen, dein Name, der Name deines Rechners, volle Pfade und Adressen aus deinem Netz nimmt das Werkzeug heraus. Unten steht alles, was hinausgeht, du kannst es ändern. **📋 Kopieren** und **💾 Speichern …** zum Weitergeben, **🌐 Auf GitHub melden …** legt den Bericht öffentlich in diesem Repo an. Mit einer Anmeldung bei GitHub geht das direkt, vorher siehst du Titel und Text. Ohne Anmeldung öffnet sich der Browser: Der Titel steht dort schon, den Bericht fügst du mit Strg + A und Strg + V ein. Von selbst wird nichts verschickt.
  Hängt das Fenster länger als 15 Sekunden, hält das Werkzeug fest, wo es stand, was du zuletzt bedient hast und was Windows über das Fenster weiß, nach 60 Sekunden und dann alle 5 Minuten noch einmal. War nur ein Menü offen oder wurde das Fenster festgehalten, steht das im Protokoll und zählt nicht als Fehler. Titel anderer Fenster schreibt es nie auf.
  **🗑 Alte Einträge löschen** legt die Protokolle der Abstürze, Hänger und Programmfehler in den Papierkorb.
  Ist Windows selbst abgestürzt (Bluescreen) oder ging der PC ohne Herunterfahren aus, steht das mit Code und Uhrzeit dabei. Dafür liest das Werkzeug beim nächsten Start das Ereignisprotokoll von Windows, ohne Adminrechte.
  Nach einem Absturz fragt das Werkzeug beim nächsten Start danach. Das passiert auch, wenn Windows es beim Herunterfahren beendet.
  Startet das Werkzeug gar nicht, liegt der Bericht als `debug/startfehler.md` da.

## 6. Fälle

- Du kannst den Fall wechseln, während die KI, die Suche oder die Übersetzung läuft: Das Ergebnis kommt in den Fall, für den es gestartet wurde.
- Gespeichert wird automatisch: kurz nach dem Tippen, nach der Suche, nach der Analyse, nach der Übersetzung, beim Paket, beim Laden eines anderen Falls und beim Schließen
  (`faelle\<Anlagezeit>.json`). Die Liste zeigt „zuletzt“ und „angelegt“, der geladene Fall ist **◀ aktuell**.
- Vorn in der Liste steht der **Status**: Entwurf, bereit, gemeldet (Open), bestätigt, angenommen (To be Fixed), in Entwicklung behoben (Fixed in Dev), bitte nachtesten (Pending Beta Testing), teilweise behoben (violett, gibt es im Forum nicht), Tester sagt: behoben (im Forum ebenfalls Pending Beta Testing), so gewollt (Working as Intended),
  Bedienfehler (User Error), behoben und abgelehnt (Closed). In Klammern steht der Name im Forum, er erscheint auch beim Draufzeigen. **bitte nachtesten** steht von selbst unter „Bitte nachtesten?“: Ist es weg, macht „🔁 Nachgetestet …“ daraus **Tester sagt: behoben** (hellgrün), sonst wieder bestätigt. „behoben“ ist für den Abschluss durch das Team und lässt sich weiter von Hand wählen. **bereit** heißt: Der Bericht ist fertig und muss nur noch
  eingefügt werden. Vorsortieren, mehrere analysieren und Zusammenlegen lassen ihn in Ruhe, mit dem Link wird er „gemeldet“. Ältere Fälle haben keinen, bis du
  im Reiter Bugreport einen wählst.
- **Reiter 📋 Meldungen**: alle Fälle in einer Tabelle. Archivierte sind ausgeblendet, der Knopf rechts über der Tabelle nennt ihre Zahl und zeigt sie bis zum nächsten Start, auch Treffer der Suche. Unter ⚙ Einstellungen lassen sie sich **immer anzeigen**. Oben nach Status filtern oder suchen, an jeder passenden Überschrift mit **▾** auch nach mehreren Werten zugleich. Die Auswahllisten oben zeigen dasselbe, passt es nicht hinein, steht dort „mehrere“. Offene Rückfragen filterst du auch an „Titel“. Klick auf eine
  Überschrift sortiert. Doppelklick öffnet den Fall (ein archivierter kommt dabei zurück in die Liste). 
  Sind Fälle markiert, erscheint darüber eine Leiste mit allem, was für sie geht: **Status setzen**, **🏷 Tags …**, Analysieren, Vorsortieren und Zusammenlegen.
- **Entwürfe zusammenlegen** (Reiter Meldungen): Haben mehrere Entwürfe dieselbe Ursache, markieren und **⧉ Zusammenlegen …** klicken (auch mit Rechtsklick). Die Vorschau zeigt, was herauskommt, ein + steht vor
  neuen Anhängen. Oben wählst du den Hauptfall, er behält Titel und Bericht. Beschreibungen, Aufträge, Bilder, Spielstände und Dateien der anderen kommen dazu, Gleiches nur einmal. Die anderen liegen danach
  unverändert im Archiv, unter „Ablage“ steht, worin sie aufgegangen sind. Ein Klick auf „Fall öffnen“ holt sie zurück. Punkte im Testplan zeigen danach auf den Hauptfall. Die alte Analyse bleibt lesbar, neu suchen und analysieren macht „Lokal analysieren“ in einem.
- **Mehrere Entwürfe nacheinander analysieren** (Reiter Meldungen): Entwürfe markieren, dann **🖥 Lokal analysieren**. Die lokale KI prüft auch selbst gegen,
  Claude wird dabei nie gefragt. In der Spalte **Analyse** steht danach:
  - **belegt**: Ursache gefunden, Gegenprüfung bestätigt. **unklar**: nicht eindeutig. **Belege fehlen**: keine Ursache gefunden.
    **Claude**: von Claude analysiert, ohne Gegenprüfung. Ein Klick auf die Überschrift sortiert.
  - Was nicht belegt ist, ist am Ende gleich markiert. **☁ Mit Claude analysieren** fragt vorher und nennt die Anzahl. Je Entwurf geht eine Anfrage raus.
  - Solange das Fenster läuft, ist der Rest gesperrt, sonst landete Getipptes im falschen Fall. Dein offener Fall kommt danach unverändert zurück.
  - **Modell** und **Prüfer** daneben gelten nur für „Lokal analysieren“ und nur für diese Reihe. Vorbelegt sind das Modell aus der oberen Reihe und der Prüfer „lokal“. Bei „automatisch“ und „Claude“
    kommt vorher eine Rückfrage, wie viele Anfragen es höchstens werden. Claude analysiert ohne Prüfer.
  - **⏹ Nach diesem Fall anhalten** lässt den laufenden fertig werden. Scheitern zwei nacheinander, hält es von selbst an. Die
    fertigen sind gespeichert, die übrigen markiert: Ein Klick macht dort weiter.
  - **Kontingent leer:** Was ohne Claude geht, läuft weiter. Die übrigen warten, und am Ende steht da, wie viele es sind und ab wann es weitergeht. Nennt Claude Code keine Uhrzeit, steht das da.
    **▶ Weitermachen** setzt sie fort. Mit dem Haken **von selbst weitermachen** geschieht das nach der genannten Uhrzeit, wenn das Fenster offen ist und zwei Minuten lang niemand Maus oder Tastatur benutzt.
    Was lokal schon analysiert ist, bleibt stehen, Claude holt nur die Prüfung nach. In der Spalte „Einschätzung“ steht so lange „wartet auf Claude“. Später geht es auch über **⚖ Vorsortieren …**.
  - Übersprungen werden gemeldete Fälle, Vorschläge, das Archiv, Fälle ohne Beschreibung und Fälle der anderen Fassung.
- **⚖ Vorsortieren …** (Reiter Meldungen), wenn viele Entwürfe ohne Analyse daliegen: Entwürfe markieren, klicken, dann **Lokal** oder **Mit Claude einschätzen**.
  - Die KI bekommt nur Titel, Beschreibung, Auftrag und die Zahl der Bilder. Mehrere Entwürfe gehen in eine Anfrage: lokal bis zu 8, bei Claude bis zu 20. Claude wird nur nach einer Rückfrage gefragt.
  - Ergebnis: **klein, mittel, groß** oder **unklar** (die Beschreibung reicht nicht), ein kurzer Grund und ein Weg: **nur lokal**, **lokal, Claude bei unklar** oder **gleich Claude**. Das ist eine Empfehlung, keine Ursache.
  - ☑ wählt einen Entwurf ab oder an. Weg ändern: Zeilen markieren (Strg + A: alle), oben rechts wählen. Unten steht, wie viele Anfragen an Claude es höchstens werden.
  - Die drei Schritte sind nummeriert, der nächste ist hervorgehoben: einschätzen lassen, Weg ansehen und ändern, analysieren.
  - **▶ … Entwürfe jetzt analysieren** arbeitet alles nacheinander ab, jeden Entwurf auf seinem Weg. Nach dem Anhalten sind die übrigen markiert: noch einmal **⚖ Vorsortieren …** und Schritt 3, die Wege sind gespeichert.
  - „⚠ vermutlich dasselbe wie“ steht da, wenn zwei Entwürfe dieselbe Event-ID oder denselben Schlüssel nennen. Zusammengelegt wird nichts von selbst, das geht in „Meldungen“ mit „⧉ Zusammenlegen …“. „Komplexe Themen“ gehen immer an Claude.
- **🔁 Ähnliche Fehler suchen** (Fehlersuche, unten rechts bei Schritt 5, ohne KI): sucht in der ganzen Mod nach weiteren Fehlern derselben Art. Zurzeit gibt es
  eine Art: **Platzhalter in Texten, deren Ziel nie gespeichert wird**, z. B. `[ziel_x.GetName]` ohne `save_event_target_as = ziel_x`.
  - Das ist ein **Verdacht, kein Beweis**. Grau steht, was vermutlich harmlos ist oder wozu es schon einen Fall gibt.
  - Funde mit derselben Ursache sind eine Zeile und werden **ein** Entwurf. Unten steht, wie viele es werden. Für Bekanntes entsteht keiner.
  - **Hinweis** nennt, was sonst zu dem Namen im Skript steht: nur als Flag gesetzt, Speichern auskommentiert, ein ähnlicher Name (Tippfehler?).
  - Die Entwürfe heißen in „Meldungen“ **automatisch gefunden** und sind gleich markiert: **🖥 Lokal analysieren** prüft sie der Reihe nach. Dabei muss die lokale KI immer selbst nachsehen. Gemeldet wird nie
    von selbst. Im Rechtsklick-Menü lassen sich alle zusammen löschen, Gemeldetes bleibt dabei.
- **💡 Neuer Vorschlag** (in „Meldungen“, in der Fehlersuche und im Anfänger-Modus), wenn etwas kein Fehler ist, z. B. zu hoher Unterhalt:
  - Drei Felder je Punkt: Wie ist es jetzt? Was schlage ich vor? Warum? Bitte auf Englisch. **＋ Punkt** sammelt weitere, auch über Tage.
    Gespeichert wird von selbst, ein Doppelklick in „Meldungen“ öffnet den Vorschlag wieder.
  - Erledigt? Haken bei **im Beitrag** wegnehmen oder den Punkt mit ✕ löschen.
  - **📊 Einnahmen aus Spielstand** fügt je Rohstoff eine Zeile ein, auch mehrere auf einmal. Die Namen sind die deines Reichs, z. B. heißt
    `sr_crew` bei den Undine „Bio-Forms“.
  - Nach dem Kopieren steht da, wie es weitergeht: senden, wenn du magst einen Thread anlegen, Link eintragen.
  - Oben steht, in welchen Kanal er gehört: Beta nach `stnh_beta_suggestions`, öffentliche Fassung nach `stnh_suggestions`. Das bleibt so,
    auch wenn du danach umschaltest.
- Im Vorschlag kopiert **▶ Schritt …** erst den Titel, dann den Beitrag. Mit dem Haken **⌨ Mit Taste F8** geht das, ohne Discord zu verlassen. **Texte als Kasten** lässt sich abschalten.
- **💡 Aus diesem Fall …** (Fehlersuche) macht aus dem offenen Fall einen Vorschlag: Eine KI (lokal oder Claude) verteilt Beschreibung, Analyse und Rückfragen auf die drei Felder, auf Englisch.
  **Ohne KI: Texte übernehmen** kopiert sie nur. Erst die Vorschau lesen und ändern, dann übernehmen. Der Fall bleibt erhalten, danach öffnet derselbe Knopf den Vorschlag dazu.
  Dasselbe geht in „Meldungen“ mit Rechtsklick auf einen Fall: **💡 Vorschlag daraus machen …**. Ist der Fall noch ein Entwurf, fragt das Werkzeug danach einmal, ob er ins Archiv soll.
- **Rechtsklick** in „Meldungen“: Fälle **ins Archiv** verschieben oder **löschen**, auch mehrere auf einmal (Strg oder Umschalt
  + Klick). Gelöschte Fälle liegen samt Fallordner im Windows-Papierkorb. Vorher kommt eine Rückfrage mit allen Titeln, bei
  gemeldeten Fällen mit Warnung. Debug-Protokoll und Bugreport-Ordner bleiben.
- **🔁 Bitte nachtesten?** (Reiter Meldungen, nur Beta, nach jeder neuen Version): zeigt gemeldete und bestätigte Fälle, deren Dateien sich
  seit der Meldung geändert haben. „selbst geändert“ heißt: genau dieses Event, Objekt oder dieser Text. „nur die Datei geändert“
  heißt: etwas anderes in derselben Datei. Im Spiel nachtesten, dann **🔁 Nachgetestet …**. Der Fall erscheint erst wieder, wenn sich danach noch einmal etwas ändert.
- **🔁 Nachgetestet …** (Bugreport und „Meldungen“, dort auch im Rechtsklick, nur bei gemeldeten Fällen) hält das Ergebnis eines Nachtests fest, ganz ohne KI:
  - Mod-Version prüfen, Karte wählen (leer, wenn sie egal ist), bei Bedarf „in einem neuen Spiel“ anhaken und **✓ Ist behoben** oder **✗ Problem ist weiterhin vorhanden** wählen. **＋ Noch eine Karte** gibt eine zweite Zeile mit eigenem Ergebnis.
  - Darunter, was neu oder anders ist, auf Wunsch mit Bild oder Spielstand. Der englische Nachtrag setzt sich von selbst zusammen.
  - **✓ Eintragen**, **📋 Kopieren** und **🌐 Ins Berichte-Repo** halten das Ergebnis am Fall fest. Neben „✓ Eintragen“ steht vorher, welcher Status daraus wird: Ist alles behoben, „Tester sagt: behoben“. Geht es auf einer Karte und auf einer anderen nicht, „teilweise behoben“, dahinter steht „2 von 3 behoben“. War der Fall schon weiter und das Problem ist überall noch da, wieder „bestätigt“.
  - Gezählt wird je Karte der letzte Nachtest mit derselben Mod-Version, auch über mehrere Tage. Kommt die letzte fehlende Karte dazu, wird der Fall hellgrün. In „Meldungen“ siehst du die Karten, wenn du mit der Maus auf den Status zeigst.
  - Oben stehen alle Nachtests und welche Karte mit dieser Beta noch fehlt. Wird der Fall später doch analysiert, erfährt auch die KI davon.
- **Schon gemeldet?** Nach der Suche und beim Laden erscheint unter der Liste ein Hinweis, wenn ein anderer Fall (auch
  aus dem Archiv) dieselbe Event-ID oder denselben Schlüssel nennt. Geprüft werden nur deine eigenen Fälle, nicht das Forum.
- **Fallordner** (`fallordner\<Fall-ID>`): Bilder und Spielstände werden kopiert, sobald du sie anhängst. So bleibt der Stand
  erhalten, auch wenn das Spiel einen Autosave überschreibt, und Claude darf sie lesen. Für die Dauer einer Anfrage liegt der
  Spielstand dort entpackt (rund 150 MB), danach wird er gelöscht. In den Bugreport kommt daraus nichts. Nimmst du einen
  Anhang heraus, verschwindet auch die Kopie.
- **Derselbe Spielstand in vielen Fällen:** Er belegt den Platz nur einmal, die Fallordner teilen sich die Datei. Sie verschwindet erst mit dem letzten Fall, der sie braucht.
  Kopien aus älteren Versionen legt **💾 Gleiche Spielstände zusammenlegen** (⚙ Einstellungen) nach einer Rückfrage zusammen.
  Hängt der Spielstand schon an einem **gemeldeten** Fall mit Link, erscheint im Bugreport unter den Spielständen **Nicht hochladen, nur verlinken**. Angehakt steht im Beitrag der Link, und die Datei
  kommt nicht ins Paket. Verglichen wird der Inhalt, nicht der Name.
- **Eine KI legt den Fall an:** Hast du Claude, ChatGPT oder eine andere KI, die auf deinem PC Dateien schreiben darf, kannst du ihr einen Fund einfach erzählen, auch wenn das Werkzeug zu ist. Zeig ihr dazu die Datei `FAELLE_FUER_KI.md` im Ordner des Werkzeugs, darin steht genau, wie es geht.
  Der neue Entwurf erscheint in „Meldungen“, sobald du zu diesem Reiter wechselst oder das Fenster wieder nach vorn holst. Ein Konto oder eine Anmeldung im Werkzeug braucht es dafür nicht.
- **🌐 Ins Berichte-Repo melden …** (Reiter Bugreport, unter dem Paket-Ordner) legt den Bericht öffentlich auf GitHub an. Der Weg nach Discord bleibt daneben.
  - **Direkt nach Discord:** Sobald du den Link zum Beitrag eingetragen hast, steht darunter „Steht im Forum. Auch ins Berichte-Repo?“. **🌐 Vorschau und melden …** öffnet dasselbe Fenster. Danach steht dort „✓ Im Forum und im Repo“ mit beiden Links.
  - **Keine doppelten Berichte:** Vor dem Anlegen sieht das Werkzeug bei GitHub nach, ob zu diesem Beitrag schon ein Bericht gehört. Dann legt es keinen zweiten an und merkt sich nur den Link. Klappt das Nachsehen nicht, wird nicht gemeldet.
  - Ist der Fall schon weiter als „gemeldet“ und hast du im Repo Rechte, geht der Status auf Wunsch gleich als Kommentar mit.
  - Einmal **Bei GitHub anmelden:** Das Werkzeug zeigt einen Code, den gibst du im Browser bei GitHub ein. Dein Passwort sieht es nie. Gib nie einen Code ein, den dir jemand anderes geschickt hat. Der Zugang liegt im Anmeldespeicher von Windows, **Abmelden** löscht ihn.
  - Die Vorschau zeigt genau, was öffentlich wird. Erst **🌐 Öffentlich melden** schickt es ab. Danach steht der Link im Fall.
  - Nach dem Melden steht im Fenster, **welche Dateien du noch anhängen musst**, mit Knöpfen für Ordner und Bericht. Zieh sie im Browser in einen Kommentar und hake **angehängt** an.
  - **Spielstände** liegen im Ordner schon als Kopie ohne Spielernamen, gepackt als .zip, denn .sav nimmt GitHub nicht an. Dein Original bleibt, wie es ist. Ist ein Spielstand ungewöhnlich aufgebaut, macht das Werkzeug keine bereinigte Kopie und verweist auf die Seite [files.html](https://spock55000.github.io/stnh-reports/files.html). Logs gehen immer über diese Seite. Ein Abbild des Arbeitsspeichers (`minidump.dmp`) geht nie mit.
  - **Bilder** hängt das Werkzeug selbst an, wenn das Programm GitHub CLI (`gh`) in einer neuen Fassung da ist und du im Repo schreiben darfst. Jedes Bild lässt sich vorher ansehen und abwählen. Sonst stehen sie mit in der Liste.
  - **📎 Dateien nachreichen …** (in „🔄 Abgleichen“ unter „Nur bei dir“) zeigt alle Berichte, bei denen noch Dateien fehlen.
  - Grafikkarte und Arbeitsspeicher gehen mit, wenn sie im Bugreport stehen.
- **➕ Nachmeldung …** (Bugreport und „Meldungen“, dort auch im Rechtsklick, nur bei gemeldeten Fällen): Dir ist später noch etwas aufgefallen? Schreib es unter „Was ist neu?“, auf Wunsch mit Stelle, Bild oder Spielstand. Der Bericht und der Status bleiben, wie sie sind.
  - **Spielstände** gehen dabei nur als Kopie ohne Spielernamen hinaus, egal ob du sie für Discord kopierst oder ins Berichte-Repo gibst. Lassen sich die Namen nicht sicher herausnehmen, geht der Spielstand nicht mit, und das Fenster nennt ihn. Dein Original bleibt, wie es ist.
  - Darunter steht der englische Text, du kannst ihn ändern. **🌐 Ins Englische** übersetzt mit der lokalen KI. Ohne lokale KI steht dein Text unübersetzt da.
  - **📋 Kopieren** ist für das Forum. Kopiert heißt noch nicht gesendet: Hake danach **steht im Forum** an. **🌐 Ins Berichte-Repo** gibt es, wenn der Fall dort einen Bericht hat. Nach einer Rückfrage steht der Text dort als Kommentar, und das Werkzeug setzt den Haken selbst.
  - Was schon längst im Forum steht, kannst du hier eintragen und gleich anhaken.
  - In „Meldungen“ zeigt die Spalte **Nachträge**, was dazugekommen ist: „➕ 1“ ist eine Nachmeldung, „🔁 1“ ein Nachtest. Was noch nicht weitergegeben ist, steht mit „offen“ da. Danach lässt sich filtern, auch oben unter „Status“. Im Fenster steht dasselbe in der Spalte **Art**. Hängst du aus MIDAS Funde an einen gemeldeten Fall, liegt der Text dafür ebenfalls hier.
- **🔄 Abgleichen** (oben in „Meldungen“) vergleicht deine Fälle mit dem Berichte-Repo, nur lesend. Zugeordnet wird über den Link zum Beitrag.
  - **Neu im Repo:** Markierte holen, auch mehrere auf einmal. Steht dahinter „Vielleicht dasselbe wie“, geht es um dasselbe Event oder denselben Schlüssel.
  - **Anderer Status:** Beide Stände nebeneinander, das Werkzeug schlägt den weiteren vor. „beide geändert“ heißt, dass sich seit dem letzten Abgleich beide Seiten geändert haben, dann schlägt es nichts vor.
    **Der vom Repo** übernimmt den Status von dort. **Nur hier behalten** ändert im Repo nichts, das Werkzeug fragt danach erst wieder, wenn sich eine Seite ändert. **Später** verschiebt es auf den nächsten Abgleich. Mit dem Haken **Schon entschiedene zeigen** kommt eine Zeile zurück.
    **🌐 Meinen ins Repo geben …** geht auch für mehrere markierte: Ein Fenster zeigt alle Zeilen mit altem und neuem Status. Erst der Klick dort schreibt die Kommentare, einen nach dem anderen mit kurzer Pause. **Anhalten** geht jederzeit. Kommt ein Fehler, hält es selbst an und sagt, was schon draußen ist. Dafür musst du bei GitHub angemeldet sein und im Berichte-Repo Rechte haben, sonst steht der Grund da.
    Dasselbe gibt es am Fall: Steht im Repo ein anderer Status, erscheint im Bugreport **🌐 Status auch ins Repo geben …**.
  - **Antworten:** Kommentare, die das Team im Berichte-Repo unter deine Fälle geschrieben hat. **💬 In den Verlauf legen** trägt die markierten in den Verlauf mit dem Entwickler ein, mit Name, Datum und einer Vorbelegung für „Das ist:“. **Nicht nötig** blendet sie aus. Jeder Kommentar kommt nur einmal. Eigene, die vom Bot und reine Zeilen wie „Status: Fixed“ stehen hier nicht, und am Status ändert sich nichts von selbst.
  - **Nur bei dir:** gemeldete Fälle, die dort fehlen. **🌐 Melden …** öffnet den Fall mit der Vorschau.
    **🌐 Alle fehlenden melden …** zeigt eine Liste aller Fälle mit einem Beitrag in Discord, oder nur die markierten, wenn du mehrere markiert hast und „Melden …“ klickst. Ein Klick auf eine Zeile zeigt genau den Text, der öffentlich wird. Wo etwas auffällt (deutsche Reste, dein Benutzername, vielleicht schon vorhanden), ist der Haken nicht gesetzt.
    Erst **🌐 12 öffentlich melden** schickt sie ab, einen nach dem anderen mit kurzer Pause. **Anhalten** geht jederzeit, der nächste Lauf macht beim Rest weiter. Vor jedem Bericht sieht das Werkzeug bei GitHub nach, ob es ihn schon gibt.
  - Danach zeigen in „Meldungen“ die Spalten **Repo-Nr.** und **Von**, was dort steht. Der Name bleibt in dieser Liste, er kommt in keinen Fall, kein Paket und keine Anfrage an eine KI. Kennt das Repo ein Event schon, steht das im Bugreport unter der Ampel.
  - Unter ⚙ Einstellungen → Meldungen lässt sich **Beim Start nach neuen Meldungen sehen** einschalten. Dann steht am Knopf eine Zahl. Ohne Internet passiert nichts.
- **🌐 Fall holen …** (oben in „Meldungen“) öffnet einen Bericht aus dem [Berichte-Repo](https://spock55000.github.io/stnh-reports/) als eigenen Fall: Nummer oder Link eintragen, ansehen, **Fall anlegen**. Titel, Texte, Tags, Version, Karte, Reich, Status und Link kommen mit.
  - Anhänge und Bilder lädt das Werkzeug erst, wenn du zustimmst. Vorher stehen Name und Größe da. Geladen wird nur von GitHub und nur, was als Bild, Text, Archiv oder Spielstand bekannt ist.
  - Gibt es zu diesem Bericht schon einen Fall, wird er auf Wunsch **ergänzt**: Er bekommt nur, was ihm fehlt, deine Texte bleiben.
  - Der Text stammt von anderen. Das steht auch im Fall dabei, damit eine KI ihn nicht für eine Anweisung hält. Gelesen wird nur, geschickt wird nichts.
- **💬 Entwickler …** (in der Fehlersuche als Schritt 6, sobald der Fall gemeldet ist, im Bugreport neben „Status des Falls“ und in „Meldungen“ für den markierten Fall, dort auch im Rechtsklick; in Klammern steht die Zahl der Nachrichten): Schreibt ein Entwickler im Forum unter deinen Beitrag, füge seinen Text hier ein. Der Fall bekommt so einen Verlauf, links stehen alle Nachrichten, rechts die gewählte. Speichern geht ohne KI.
  - **Das ist:** Wähle, was für eine Nachricht es ist: Frage, Fehler bestätigt, Lösung bestätigt, Ist eingebaut, Entfernt, Bitte testen, So gewollt, Kein Fehler, ein Vorschlag oder Nur zur Kenntnis. Darunter steht, wie es weitergeht. Nennt die Nachricht nur einen Teil der Schlüssel aus dem Fall, steht auch das da, bevor du den Status wechselst. Passt dazu ein anderer Status des Falls, steht er darunter, mit **Status übernehmen** stellst du ihn um. Von selbst ändert er sich nie.
  - **Kein Fehler, ein Vorschlag:** Schreibt das Team, dein Fall sei eigentlich ein Vorschlag, erscheinen zwei Knöpfe. **💡 Als Vorschlag weiterführen** setzt den Fall auf „so gewollt“ und öffnet die Vorschau für den Vorschlag, oder den Vorschlag, den es schon gibt. **Nur Vorschlag anlegen** lässt den Status, wenn nur ein Teil gemeint ist. Der Fall bleibt mit Link und Verlauf erhalten. In „Meldungen“ steht am Status „→ Vorschlag“, im Vorschlag führt „↗ Fall dazu“ zurück. Verschickt wird nichts. Steht der Fall im Berichte-Repo und hast du dort Rechte, erscheint außerdem **🌐 Auch im Berichte-Repo als Vorschlag kennzeichnen …**: Nach einer Vorschau kommt dort der Kommentar „Kind: Suggestion“ an, und aus dem Bericht wird ein Vorschlag.
    Den Status siehst und änderst du auch oben im Fenster, es ist derselbe wie im Bugreport. Dahinter steht, wie er im Forum heißt, zum Beispiel „bitte nachtesten · Pending Beta Testing“.
  - **🗑 Löschen** über der Nachricht (oder Entf auf ihrer Karte) entfernt genau diese eine, nach einer Rückfrage. **↶ Rückgängig** holt sie zurück, solange das Fenster offen ist.
  - **Am falschen Platz eingefügt?** Steht der Text eines Entwicklers in „KI-Analyse“, hilft dort der Rechtsklick **In den Verlauf mit Entwicklern verschieben**. Eine frühere Analyse kommt dabei zurück.
  - **☁ Mit Claude prüfen** schreibt dir eine kurze Erklärung und eine englische Antwort für Discord. Was das Team entscheiden muss, zum Beispiel ab welchem Jahr etwas sinnvoll ist, kennzeichnet Claude als Vorschlag. Die Antwort kannst du ändern. Steht dort schon etwas von dir, bleibt es: **Antwort von Claude übernehmen** tauscht, und zurück geht es genauso. Eine frühere Erklärung steht unter der neuen.
  - **📋 Antwort kopieren** legt sie in die Zwischenablage, danach gilt die Nachricht als beantwortet. Von selbst wird nichts verschickt.
  - **＋ Nebenbefund als neuer Fall:** Nennt Claude in der Erklärung nebenbei einen zweiten Fehler, markiere die Stelle und klicke hier. Daraus wird ein eigener Entwurf mit Hinweis auf diesen Fall, ohne KI. Titel wird der erste Satz, eine Event-ID steht gleich als „Letztes Event“ da. Der offene Fall bleibt offen, **↗ Fall öffnen** führt zum neuen, dort kannst du den Titel gleich ändern. Gibt es zu dem Event oder Schlüssel schon einen anderen Fall, fragt das Werkzeug vorher.
    Steht in der Erklärung ein Abschnitt „Nebenbefund“, ist er schon markiert. Dasselbe geht in der Fehlersuche unter **KI-Analyse** mit **＋ Neuer Fall aus Markierung** (auch Rechtsklick).
  - In „Meldungen“ steht 💬 vor jedem Fall mit Nachrichten, ein Klick darauf öffnet den Verlauf. **💬❓** heißt: Eine Frage wartet auf Antwort. Der Filter **offene Rückfrage** zeigt nur diese. Andere Nachrichten warten auf keine Antwort. Der Name des Entwicklers bleibt auf deinem PC, er kommt in kein Paket und in keine Anfrage.
  - Ändert Claude dabei Ursache oder Lösung, fragt das Werkzeug bei gemeldeten Fällen, ob es Analyse und Bericht ersetzen soll. Die alte Fassung bleibt im Debug-Protokoll des Falls.
- **🗄** in der Fehlersuche verschiebt Fälle ins Archiv (`faelle\_archiv`): Ja = gewählter Fall, Nein = alle außer dem aktuellen.
- **🗑** in der Fehlersuche verwirft den **offenen** Fall: nach einer Rückfrage in den Papierkorb, bei gemeldeten Fällen mit Warnung. War er noch
  nie gespeichert, werden nur die Felder geleert.
- Ein Testergebnis (✓/✗) gehört zu dem Fall, in dem du es markierst. Einträge aus anderen Fällen bietet
  „→ Bugreport“ zur Übernahme an.

## 7. Bekannte Grenzen

- Die Vorschau ist eine Nachbildung. Schriftart, Zeilenumbruch und Platz im Fenster siehst du nur im Spiel.
- Die Spielstand-Auswertung betrachtet nur dein eigenes Reich und Planeten, deren ID du angibst, nicht Flotten oder
  KI-Reiche im Einzelnen. Bedingungen mit eigenen Triggern der Mod (z. B. `has_ancrel`) kann sie nicht prüfen und sagt das.
- Lokale KI: keine verlässlichen Lösungen, Gegenprüfung nickt gern ab → Prüfer „automatisch“ oder „Claude“.
- Neue Erkenntnisse über Stellaris (z. B. was funktioniert und was nicht) stehen in `regeln.md` und gehen in jeden
  KI-Prompt ein. Nur Beobachtetes eintragen, keine Vermutungen. Erkenntnisse zu Namen und Texten gehören unter
  „## Nur bei Textfehlern“, sonst sucht die lokale KI auch bei Mechanikfehlern danach.
- Spracheingabe (Win + H) funktioniert eventuell nicht in allen Feldern des Werkzeugs.

---

## Versionen

Die Versionsgeschichte steht im Werkzeug hinter der Versionsnummer rechts oben (Datei `versionen.json`).
Ältere Programmstände liegen in `_sicherung_1.2` bis `_sicherung_1.5`, ab 1.6 im Git-Verlauf.

Aufbau der Nummer, z. B. 1.7.2:
- **letzte Stelle** – nur Fehler behoben oder Texte verbessert (1.7.0 → 1.7.1)
- **mittlere Stelle** – neue Funktion (1.7.1 → 1.8.0)
- **erste Stelle** – großer Umbau, alte Fälle oder Einstellungen passen nicht mehr (1.8.0 → 2.0.0)
