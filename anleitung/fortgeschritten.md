# A.R.G.U.S. für Fortgeschrittene

Für alle, die in der Mod Star Trek: New Horizons (STNH) selbst suchen und viele Meldungen verwalten. Du brauchst nichts außer Stellaris, der Mod und dem Werkzeug. Herunterladen, Starten und der erste Bericht stehen in der [Anleitung für Anfänger](anfaenger.md). Alles mit KI und die Einzelheiten zum Nachschlagen stehen in der [Anleitung für Experten](experte.md).

Ordner, Einstellungen, Fälle und Startdatei heißen auch unter dem Namen A.R.G.U.S. weiter wie bisher. Das Werkzeug ändert die Mod nie. Fork (ein Programm, mit dem man die Beta holt) und Steam merken also nichts. Grundsatz: Was im Bericht steht, ist entweder im Spiel getestet oder in den Dateien belegt.

Schreib gleich auf Englisch, übersetzt wird in dieser Stufe nichts. Texte aus dem Spiel in „…“ dürfen in deiner Sprache bleiben. Fett gedruckt sind hier Knöpfe, Reiter, Felder und Haken.

- [1. Das Fenster](#1-das-fenster)
- [2. Fehlersuche](#2-fehlersuche)
- [3. Bugreport](#3-bugreport)
- [4. Discord](#4-discord)
- [5. Log-Fehler](#5-log-fehler)
- [6. Meldungen verwalten](#6-meldungen-verwalten)
- [7. Nachtest und Nachmeldung](#7-nachtest-und-nachmeldung)
- [8. Antworten der Entwickler](#8-antworten-der-entwickler)
- [9. Vorschläge](#9-vorschläge)
- [10. Berichte-Repo](#10-berichte-repo)
- [11. Mod-Versionen](#11-mod-versionen)
- [12. Testplan](#12-testplan)
- [13. Nach dem Spielen](#13-nach-dem-spielen)
- [14. Einstellungen](#14-einstellungen)
- [15. Tabellen und Fenster](#15-tabellen-und-fenster)
- [16. Protokoll und Probleme mit dem Werkzeug](#16-protokoll-und-probleme-mit-dem-werkzeug)
- [17. Bekannte Grenzen](#17-bekannte-grenzen)

## 1. Das Fenster

- Obere Reihe: links der Ordner der Mod (Maus darauf: ganzer Pfad), rechts **Stufe:**, **✅ Testplan**, **⚙ Einstellungen** und die Versionsnummer. Die Nummer steht auch in der Titelleiste. Ein Klick auf sie zeigt alle Versionen mit ihren Änderungen. Wird es eng, bricht jede Reihe mit Knöpfen um. Es fehlt nie etwas.
- Knopf nur mit Symbol? Maus kurz darauf stehen lassen, dann steht da, was er tut.
- Reiter in der Reihenfolge der Arbeit: **🔎 Fehlersuche**, **📄 Log-Fehler**, **📝 Bugreport**, dazu **📋 Meldungen** (Übersicht aller Fälle) und **🔄 Mod-Versionen**.
- Ganz unten steht, was das Werkzeug gerade tut (Statuszeile). **⏹ Abbrechen** erscheint oben, solange etwas läuft, das sich stoppen lässt.
- **Stufe:** lässt sich jederzeit umschalten, der offene Fall bleibt. Führt ein Knopf auf etwas aus „Experte“, bietet das Werkzeug das Umschalten an. Eine vorhandene Analyse bleibt in jeder Stufe lesbar.

### Beta oder öffentliche Fassung

Unter **⚙ Einstellungen** wählst du bei **Fassung der Mod** die Beta oder die öffentliche Fassung aus dem Steam-Workshop. Beim Umschalten liest das Werkzeug alles neu ein. Der offene Fall behält seine Mod-Version, für die andere Fassung einen neuen beginnen. „Nur neue“ ist je Fassung getrennt. Ein Log zählt zu der Fassung, die eingestellt war, als es entstand. Passt die Mod nicht zur Spielversion, steht ein Hinweis da.

| Bei der öffentlichen Fassung ist anders | |
|---|---|
| Forum | `stnh_bugs_forum`, der Knopf **↗ Forum** öffnet es |
| Bericht | gleich, mit der Zeile „Mod Edition: Public (Steam Workshop)“ |
| „Mod-Versionen“, „Bitte nachtesten?“ | ausgeblendet, es gibt keinen Verlauf der Änderungen |
| „Spielstand begonnen mit“ | bleibt leer, von Hand eintragen, wenn du es weißt |

Wo in den Anleitungen „Beta“ steht, ist sonst die gewählte Fassung gemeint.

## 2. Fehlersuche

Reiter **🔎 Fehlersuche**. Die Schritte sind nummeriert, der nächste sinnvolle ist hervorgehoben („← als Nächstes“). Was „optional“ heißt, darfst du auslassen. Gesperrt wird nichts, du kannst jederzeit in jeden Schritt springen.

### Schritt 1: Beschreiben

- **＋ Neuer Fall**: Jeder Fehler bekommt einen eigenen Fall, auch wenn er im selben Event (Ereignis im Spiel) steckt. Beispiel: fehlender Name und fehlende Technologien in STH_borg.1007 sind zwei Fälle und zwei Berichte.
- Beschreibe den Fehler oder diktiere mit Win + H. Das geht eventuell nicht in allen Feldern. Dieser Text wird später das „Problem“ im Bericht, einmal gut beschreiben reicht.
- **Titel:** ist freiwillig und derselbe wie im Bugreport. Leer gilt der Reihe nach: deine erste eigene Zeile, der Titel aus dem Screenshot, Event-ID oder Schlüssel, das Datum. Was gerade gilt, steht grau im leeren Feld. Ein Schlüssel ist der interne Name, unter dem die Mod etwas führt, zum Beispiel `tr_might_5`.
- Rechtschreibung: Unbekannte Wörter in Titel, Beschreibung und Bugreport sind rot unterstrichen, sobald beim Tippen eine Pause ist. Rechtsklick zeigt Vorschläge und **Wort merken**. Geändert wird nichts von selbst. Schlüssel, Event-IDs, Pfade, Textbefehle, Text in Anführungszeichen und alle Wörter aus den Texten der Mod bleiben ohne Strich. Deutsch prüft das Wörterbuch von Windows, Englisch auch, wenn es eingerichtet ist, sonst der Wortschatz des Spiels. Alles ohne Internet.
- „Schon gemeldet?“ Nach der Suche und beim Laden erscheint unter der Liste der Fälle ein Hinweis, wenn ein anderer Fall (auch aus dem Archiv) dieselbe Event-ID oder denselben Schlüssel nennt. Geprüft werden nur deine eigenen Fälle, nicht das Forum.

### Schritt 2: Bilder und Spielstände (optional)

- Im Spiel Win + Shift + S, dann **📋 Bild aus Zwischenablage** oder **🖼 Datei …**. Nimm den richtigen Screenshot: den, der den Fehler zeigt, also zum Beispiel den Tooltip (das kleine Fenster unter der Maus) mit den Technologien und nicht ein altes Event-Fenster. Schalte im Spiel vorher `debugtooltip` in der Konsole ein, dann sind Event-ID und interner Schlüssel mit zu sehen. Tippe das Wichtigste aus dem Bild in die Beschreibung.
- Jedes neue Bild kommt dazu. ◀ ▶ blättert, ✕ nimmt das gezeigte heraus.
- **💾 Spielstände auswerten …** ist bei Fehlern in der Spielmechanik sehr zu empfehlen.
  - Bei einem Spielstand zeigt der Reiter **Spielstände** den Zustand deines Reichs: Ursprung, Staatsprinzipien, Bestand und Einnahmen je Rohstoff, Politik, Technologien.
  - Bei zwei (Strg + Klick, vor und nach dem Fehler, möglichst nah beieinander) zeigt er, was sich bei deinem Reich geändert hat: Technologien, Traditionen, Modifikatoren, Flags (Merker im Skript), Variablen, Ressourcen, ausgelöste und offene Events, zerstörte Reiche. Vergibt das gefundene Event etwas, steht dort als gesicherter Befund, ob es angekommen ist. Die Spielstände kommen automatisch in den Bugreport.
  - Planeten: Steht in Beschreibung oder Suchbegriffen eine ID aus dem Debug-Tooltip (`[ID: #8258]`), zeigt das Werkzeug Klasse, Besitzer, Station und Lagerstätten dieses Planeten samt Definitionen. Es meldet auch, wenn die passende Station fehlt oder der Rohstoff für dein Reich ausgeblendet ist (`visibility_prerequisite`).
  - Technologien: Nennt der Fall eine Technologie (Schlüssel wie `tech_…` oder den Namen aus dem Spiel in Anführungszeichen), steht als gesicherter Befund da, ob dein Reich sie erforscht hat. Dafür reicht ein Spielstand am Bugreport, bei mehreren zählt der letzte.

Beim Spielen sammeln: Spielstand, Screenshot mit `debugtooltip`, ein Satz Notiz. Logs vor dem nächsten Spielstart sichern, Stellaris überschreibt sie. Im Mehrspieler ist die Konsole aus, `debugtooltip` geht dort nicht. Dann zählen `error.log` und `game.log`.

### Schritt 3: Im Mod suchen

**🔎 Im Mod suchen** dauert wenige Sekunden. Die **Suchbegriffe:** zieht das Werkzeug aus der Beschreibung, du kannst sie ändern. Unter **Fundstellen** steht danach, was gefunden wurde:

- das Event mit Texten, Auslöser, vergebenen Technologien samt `potential` (Bedingung, unter der es sie gibt) und Log-Zeilen;
- „GESICHERTE BEFUNDE“, zum Beispiel „Platzhalter im Spiel leer“ oder „$schlüssel$ gibt es nicht“;
- die „AUSLÖSEKETTE“, wenn ein interner Schlüssel in der Beschreibung steht (z. B. `PLANET_KILLER_SUPER_BIO_INFEST_0`, Groß- und Kleinschreibung egal): Objekt → On-Action (Auslöser im Spiel) → Event → Effekte. Bei Mechanikfehlern meldet sie auch Auffälligkeiten im Skript, z. B. leere Zweige in `random_list`. Das sind Hinweise auf die Stelle, nicht jeder ist ein Fehler;
- die „VORPRÜFUNG“: Das Werkzeug schlägt bei jeder Suche selbst nach, was sich sicher nachschlagen lässt. Was genau, steht im [Nachschlageteil für Experten](experte.md#die-vorprüfung-im-einzelnen).

„Meintest du …?“ Steht im Fall ein Schlüssel oder eine Event-ID, die es weder in der Mod noch im Grundspiel gibt, erscheinen unter den Suchbegriffen bis zu drei ähnliche Namen. Ein Klick übernimmt einen in die Suche und sucht neu. Die Beschreibung ändert sich nur mit dem Haken darunter. **stimmt so** heißt: richtig geschrieben, der Schlüssel fehlt wirklich.

Der Reiter **Abhängigkeiten** neben den Fundstellen zeigt: Wer löst das Event aus, was braucht es, was setzt es, was löst es aus?

- Mit dem kleinen Pfeil eine Zeile aufklappen, dann stehen dort die Gegenstellen mit Datei und Zeile. Ein Klick auf eine Zeile zeigt darunter die Codestelle.
- „⚠ keine Stelle gefunden“ ist ein Hinweis, kein Beweis: Manches setzt das Spiel selbst.
- **auch Nebensächliches** blendet Reichstypen, Effekte und Ähnliches ein. Oben lässt sich jede Event-ID eintragen.
- Die vollständige Liste liegt je Fall als `abhaengigkeiten_<Event>.csv` im Debug-Ordner.
- Gelesen werden die unveränderte Mod und das Grundspiel (Vanilla), nicht deine Testmod.

Wenig Platz: Auf kleinen Bildschirmen klappen erst die Hinweistexte und dann die Bildvorschau von selbst ein, danach lässt sich die linke Spalte rollen. **ⓘ** und **▾ Vorschau** schalten beides von Hand. Die Linien zwischen Beschreibung und Treffern lassen sich ziehen, ein Doppelklick darauf stellt sie zurück.

### Schritt 4 und 5: Bugreport und Antwort

Weiter geht es oben im Reiter **📝 Bugreport**. Ist der Fall gemeldet, steht als letzter Schritt **💬 Entwickler …** da, und dahinter, ob eine Nachricht wartet oder du nachtesten sollst ([Abschnitt 8](#8-antworten-der-entwickler)).

### Ähnliche Fehler suchen

**🔁 Ähnliche Fehler suchen** (unten rechts) sucht in der ganzen Mod nach weiteren Fehlern derselben Art. Zurzeit gibt es eine Art: Platzhalter in Texten, deren Ziel nie gespeichert wird, z. B. `[ziel_x.GetName]` ohne `save_event_target_as = ziel_x`.

- Das ist ein Verdacht, kein Beweis. Grau steht, was vermutlich harmlos ist oder wozu es schon einen Fall gibt.
- Funde mit derselben Ursache sind eine Zeile und werden ein einziger Entwurf. Unten steht, wie viele es werden. Für Bekanntes entsteht keiner.
- **Hinweis** nennt, was sonst zu dem Namen im Skript steht: nur als Flag gesetzt, Speichern auskommentiert, ein ähnlicher Name (Tippfehler?).
- Die Entwürfe heißen in „Meldungen“ **automatisch gefunden**. Gemeldet wird nie von selbst. Im Rechtsklick-Menü lassen sich alle zusammen löschen, Gemeldetes bleibt dabei.

## 3. Bugreport

Reiter **📝 Bugreport**. Links stehen die Felder in vier Blöcken: „Fall“, „Wo und wann“, „Partie“ und „Rechner“. In einem schmalen Fenster sind es weniger Spalten.

1. **⇦ Aus Fehlersuche übernehmen** holt Titel, Event, Problem (dein Text), Spielstand und Screenshot. Gesicherte Befunde bleiben hier unter **Fundstellen**, denn sie sind deutsch.
2. Fülle die Felder auf Englisch aus.
   - **Art des Fehlers** (freiwillig): Text, Event, Absturz, Balance oder Grafik. Dann stehen nur die nötigen Felder da, **▸ Weitere Felder** zeigt den Rest. Was ausgefüllt ist, bleibt sichtbar.
   - **Reich**: Nach dem ersten Buchstaben kommen Vorschläge, zuerst aus deinen Fällen, dann aus deinen Spielständen, dann die Reiche der Mod. Du kannst auch frei schreiben.
   - Dazu Jahr, Karte (1400+ Map, 1400+ Map with borders oder 3K Map), „Was / Wo“, „Zuständig“, letzte Aktion und letztes Event.
   - **Spielstand begonnen mit** ist die Mod-Version, mit der die Kampagne angefangen wurde. Sie wird aus dem .git-Ordner der Beta gelesen (dort steht der Verlauf der Mod), die letzten 6 Versionen.
   - **Gespielt im** steht auf Einzelspieler oder Mehrspieler. Das Werkzeug liest es aus dem Spielstand, du kannst es ändern.
   - **Betriebssystem** trägt das Werkzeug selbst ein, z. B. `Windows 11 25H2`, unter Linux auch Oberfläche und ob Stellaris direkt oder über Proton läuft. Auf einem anderen PC gespielt? Dann im Feld ändern.
   - **Stellaris von** nennt den Laden: Steam, GOG, Microsoft Store / Game Pass oder other. Ist das Werkzeug nicht sicher, bleibt das Feld leer. In den Bericht kommt nur der Name des Ladens, nie der Ordner.
   - **Grafikkarte** und **Arbeitsspeicher** kommen bei Abstürzen und Grafikfehlern von selbst in den Bericht, sonst mit dem Haken **In den Bericht**. Bei mehreren Karten bitte die wählen, auf der Stellaris läuft, das Werkzeug merkt sie sich. Unter Linux trägst du die Karte selbst ein. Seriennummern und Rechnernamen liest das Werkzeug nicht.
   - „Rechner“ lässt sich zuklappen, daneben steht dann kurz, was darin steht. Mit geht trotzdem alles. Fehlt dort das Betriebssystem, die Spielart oder eine gewünschte Grafikkarte, klappt er von selbst auf.
   - **Braucht ein neues Spiel**: ankreuzen, wenn eine Korrektur in einem laufenden Spielstand nicht wirkt, siehe [Abschnitt 11](#11-mod-versionen).
3. Schreibe die Texte.
   - Die Kurzfassung oder Frage an die Entwickler sind ein bis drei Sätze: das Ergebnis und was du wissen willst. Sie steht immer ungekürzt oben im Beitrag.
   - **Mögliche Ursache** nur, wenn du sie belegen kannst. Ist keine Lösung getestet, schreibst du eine kurze Frage an den Entwickler und entfernst den Haken **Lösung in der Testmod getestet**.
   - Problem und Ursache stehen im Forum als Kasten (Haken **Problem und Ursache als Kasten**).
4. **Tags** sind die Schlagwörter im Forum. Das Werkzeug schlägt passende aus Fehlerart, Event, „Was / Wo“, Ursache und den gefundenen Dateien vor. Erkennt es kein Thema, steht dort nur „Bug“. Mit **🏷 Ändern …** wählst du selbst, deine Wahl bleibt. **Fertig** übernimmt, was angekreuzt ist, auch den unveränderten Vorschlag. Esc schließt nur. Discord erlaubt fünf je Beitrag, „Open“ zählt mit.
5. Hänge an, was hilft: Spielstände, Screenshots, `error.log` und den **game.log-Auszug** (Zeilen mit der Event-ID, automatisch). Bilder aus der Fehlersuche kommen beim Öffnen des Reiters von selbst dazu, auch später angehängte. Änderst du die Liste hier selbst, bleibt sie so, weitere holst du dann mit **Aus Fehlersuche**. ✕ nimmt ein Bild nur aus dem Bericht, in der Fehlersuche bleibt es.
6. Sieh auf die Ampel rechts über dem Beitrag. Sie sperrt nichts.
   - Rot: Es fehlt etwas Nötiges (Titel, Problem, Mod-Version, bei „Crash“ der Absturzbericht), oder es steht noch deutscher Text da.
   - Gelb: Spielstand, Screenshot, Schritte zum Nachstellen oder Kurzfassung fehlen, oder es gibt schon einen Fall dazu.
   - Grün: fertig.

### Absturz

**💥 Stellaris-Absturz anhängen …** erscheint bei Abstürzen und Grafikfehlern. Stellaris legt bei einem Absturz einen Ordner in `crashes` an, neben dem Ordner `logs`. Im Fenster ist der neueste vorgewählt, ältere stehen darunter. Angehängt wird erst nach deinem Klick. Ist der Absturz älter als dein Spielstand oder als ein Tag, steht dort ein Hinweis.

Der Ordner kommt als eine `.zip` in den Bericht, ohne Benutzername, Spielername und Audiogeräte. Dein Original bleibt, wie es ist. `minidump.dmp` fehlt immer: Darin steht der Arbeitsspeicher, auch mit Namen. Ist etwas zu groß für Discord, bleibt es weg, und unten in der Statuszeile steht, was. Beim Tag „Crash“ gehört der Absturzbericht dazu. Hat Stellaris keinen angelegt, den Haken **Es gibt keinen Absturzbericht** setzen.

### Fehler, Vorschlag oder Frage?

Klingt dein Text danach, dass etwas nur nicht eingebaut ist („fehlt noch“, „zu wenig“, „not implemented“), erscheint über dem Beitrag ein Hinweis mit drei Knöpfen: **Fehler, so melden**, **💡 Als Vorschlag** (öffnet die Vorschau für einen Vorschlag) und **Als Frage** (setzt „Question: “ vor den englischen Titel). Er sperrt nichts, und nach deiner Wahl kommt er in diesem Fall nicht wieder. In der Vorschau fürs Berichte-Repo steht er auch.

### Privates

- Steht in Texten, Logs oder CSV-Dateien ein Pfad wie `C:\Users\Name\…`, kommt er als `C:\Users\<user>\…` ins Paket. Das gilt auch für `/home/Name/…` unter Linux und für Ordner mit deinem Benutzernamen an anderer Stelle, z. B. `D:\Eigene\Name\…`. Der Rechnername wird zu `<pc>`. Die Originale bleiben, wie sie sind.
- Zum Schluss sieht das Werkzeug nach, ob dein Benutzername noch irgendwo im Paket steht, auch in `.zip` und Spielständen, und nennt dir die Datei. Ändern musst du sie selbst.
- Bilder heißen im Paket, an Nachmeldungen und im Berichte-Repo `picture_1.png`, `picture_2.png` und so weiter. Nennst du eines im Bericht beim Namen, steht dort der neue. Deine Originale behalten ihren Namen. Was auf Screenshots zu sehen ist, prüft das Werkzeug nicht.
- Spielstände sind im Paket Kopien ohne Spielernamen, dein Original bleibt, wie es ist. Ist ein Spielstand ungewöhnlich aufgebaut, kommt er nicht ins Paket. Das Werkzeug sagt es und bietet die Seite an, die es im Browser versucht. In einem Spielstand, den du nur verlinkst, stehen die Namen noch.
- Hängt der Spielstand schon an einem gemeldeten Fall mit Link, erscheint unter den Spielständen „Nicht hochladen, nur verlinken“. Angehakt steht im Beitrag der Link, und die Datei kommt nicht ins Paket. Verglichen wird der Inhalt, nicht der Name.

## 4. Discord

1. Drücke den Knopf **▶ Schritt** der Reihe nach und füge jeweils in Discord ein (Strg + V): Suchwörter (Duplikate prüfen) → Titel → Nachricht 1 → Anhänge → weitere Nachrichten als Antwort. Auch die Anhänge kommen mit Strg + V hinein, alle auf einmal (Discord nimmt 10 Dateien je Nachricht). Den Paket-Ordner legt der Schritt selbst an. Der Knopf wartet die Sperre des Forums von 5 Sekunden ab.
2. Klicke die Tags an, die der letzte Schritt nennt, zum Beispiel „Open“, „Bug“, „Event“.
3. Trage den **Link zum Beitrag:** ein (in Discord: Rechtsklick auf den Beitrag → Link kopieren). Der Fall steht damit auf „gemeldet“. Später stellst du ihn auf bestätigt, behoben oder abgelehnt. **↗** öffnet den Beitrag in der Discord-App, ohne App im Browser. Mit Enter im Feld öffnet sich gleich die Vorschau fürs [Berichte-Repo](#10-berichte-repo), wenn **Auch ins Berichte-Repo** angehakt ist.
4. Verwandte Fälle mit derselben Ursache (z. B. gleiches Muster in anderen Events) als Antwort im bestehenden Beitrag melden, nicht als neuen Bericht.

**⌨ Mit Taste F8**: Haken setzen, dann in Discord bleiben: F8 → Strg + V → F8 → Strg + V … Ein kleines Fenster oben rechts zeigt, was gerade kopiert ist, und auch Hinweise, z. B. bei mehr als 10 Dateien. Nach dem letzten Schritt gibt F8 die Taste wieder frei. Solange der Haken gesetzt ist, reagiert F8 in keinem anderen Programm, auch nicht in Stellaris. Andere Taste: in der Datei `einstellungen.json` bei `discord_hotkey`, z. B. `Strg+Alt+N`.

**Langer Bericht: kurzer Beitrag, Rest als Datei**: Passt der Bericht nicht in eine Nachricht, kommt eine gekürzte Fassung in den Beitrag und der volle Text als `report_details.md` in den Anhang. Die Kurzfassung bleibt immer ganz, gekürzt werden nur Problem und Ursache. Eine lange Lösung steht im Anhang, der Beitrag verweist darauf. Ohne Haken wird in mehrere Nachrichten geteilt.

## 5. Log-Fehler

Reiter **📄 Log-Fehler**. **▶ Auswerten** liest die Fehler, die Stellaris selbst ins `error.log` schreibt. In der Liste stehen auch die Sicherungen aus `logs\backup`.

- Gleichartige Meldungen stehen in einer Zeile mit Anzahl, Datei und Zeile. Aufklappen zeigt die einzelnen.
- **Nur neue** (rot): gab es mit der vorigen Mod-Version noch nicht. Der Vergleich geht erst, wenn das Werkzeug Logs aus zwei Mod-Versionen kennt. Zeilennummern, Zahlen und Namen von Reichen und Flotten zählen dabei nicht. Ist die Liste nur wegen dieses Hakens leer, steht das dort, mit dem Knopf **Alle zeigen**.
- **Nur mit Skriptstelle** blendet Meldungen ohne Datei aus.
- „Nicht mehr aufgetreten“ heißt nicht sicher behoben: Manche Fehler kommen nur in bestimmten Partien vor.
- **→ Fall anlegen** macht aus der gewählten Zeile einen Fall mit Meldung, Codestelle und Log im Anhang. Von selbst legt das Werkzeug keine Fälle an. Gibt es schon einen, steht sein Status in der Spalte **Fall**.
- Mit einer Testmod im Playset (der Liste der Mods im Launcher) stehen auch deren Fehler im Log.

## 6. Meldungen verwalten

Gespeichert wird automatisch: kurz nach dem Tippen, nach der Suche, beim Paket, beim Laden eines anderen Falls und beim Schließen. Die Liste in der Fehlersuche zeigt „zuletzt“ und „angelegt“, der geladene Fall ist mit „◀ aktuell“ markiert. Du kannst den Fall wechseln, während die Suche läuft: Das Ergebnis kommt in den Fall, für den sie gestartet wurde.

### Die Übersicht

Reiter **📋 Meldungen** zeigt alle Fälle in einer Tabelle.

- Oben nach Status oder Tag filtern oder suchen, an jeder passenden Überschrift mit **▾** auch nach mehreren Werten zugleich. Die Auswahllisten oben zeigen dasselbe, passt es nicht hinein, steht dort „mehrere“. Offene Rückfragen filterst du auch an „Titel“. Klick auf eine Überschrift sortiert.
- Doppelklick öffnet den Fall. Ein archivierter kommt dabei zurück in die Liste.
- Archivierte sind ausgeblendet. Der Knopf rechts über der Tabelle nennt ihre Zahl und zeigt sie bis zum nächsten Start, auch Treffer der Suche. Unter **⚙ Einstellungen** lassen sie sich mit **immer anzeigen** einblenden.
- Sind Fälle markiert (mehrere mit Strg oder Umschalt + Klick), erscheint darüber eine Leiste mit allem, was für sie geht: **Status setzen:**, **🏷 Tags …** und **⧉ Zusammenlegen …**.

### Status

In Klammern steht der Name im Forum, er erscheint auch beim Draufzeigen:

- Entwurf, bereit, gemeldet (Open), bestätigt, angenommen (To be Fixed)
- in Entwicklung behoben (Fixed in Dev), bitte nachtesten (Pending Beta Testing)
- teilweise behoben (violett, gibt es im Forum nicht), Tester sagt: behoben (hellgrün, im Forum ebenfalls Pending Beta Testing)
- so gewollt (Working as Intended), Bedienfehler (User Error), behoben und abgelehnt (Closed)

„bereit“ heißt: Der Bericht ist fertig und muss nur noch eingefügt werden. Zusammenlegen ändert ihn nicht, mit dem Link wird er „gemeldet“. „behoben“ ist für den Abschluss durch das Team und lässt sich weiter von Hand wählen. Ältere Fälle haben keinen Status, bis du im Reiter Bugreport einen wählst.

### Tags für viele Fälle

**🏷 Tags …** ändert alle markierten Fälle auf einmal. **Vorschlag nehmen** gibt jedem Fall ohne Tags seinen eigenen Vorschlag, vorhandene Tags bleiben. In der Tabelle gibt es dazu eine Spalte und einen Filter. Die Liste der Tags steht unter **⚙ Einstellungen**.

### Zusammenlegen

Haben mehrere Entwürfe dieselbe Ursache, markieren und **⧉ Zusammenlegen …** klicken (auch mit Rechtsklick). Die Vorschau zeigt, was herauskommt, ein + steht vor neuen Anhängen. Oben wählst du den **Hauptfall**, er behält Titel und Bericht. Beschreibungen, Aufträge, Bilder, Spielstände und Dateien der anderen kommen dazu, Gleiches nur einmal. Die anderen liegen danach unverändert im Archiv, unter „Ablage“ steht, worin sie aufgegangen sind. Ein Klick auf „Fall öffnen“ holt sie zurück. Punkte im Testplan zeigen danach auf den Hauptfall. Eine alte Analyse bleibt lesbar.

### Archiv und Löschen

- Rechtsklick in „Meldungen“: Fälle ins Archiv verschieben oder löschen, auch mehrere auf einmal. Gelöschte Fälle liegen samt Fallordner im Windows-Papierkorb. Vorher kommt eine Rückfrage mit allen Titeln, bei gemeldeten Fällen mit Warnung. Debug-Protokoll und Bugreport-Ordner bleiben.
- **🗄** in der Fehlersuche verschiebt Fälle ins Archiv (`faelle\_archiv`): Ja = gewählter Fall, Nein = alle außer dem aktuellen.
- **🗑** in der Fehlersuche verwirft den offenen Fall: nach einer Rückfrage in den Papierkorb, bei gemeldeten Fällen mit Warnung. War er noch nie gespeichert, werden nur die Felder geleert.

### Wo die Fälle liegen

Je Fall gibt es eine Datei `faelle\<Anlagezeit>.json` und einen Ordner `fallordner\<Fall-ID>`. Bilder und Spielstände werden dorthin kopiert, sobald du sie anhängst. So bleibt der Stand erhalten, auch wenn das Spiel einen Autosave überschreibt. Nimmst du einen Anhang heraus, verschwindet auch die Kopie. Derselbe Spielstand in vielen Fällen belegt den Platz nur einmal, die Fallordner teilen sich die Datei. Sie verschwindet erst mit dem letzten Fall, der sie braucht. Kopien aus älteren Versionen legt **💾 Gleiche Spielstände zusammenlegen** (unter **⚙ Einstellungen**) nach einer Rückfrage zusammen.

## 7. Nachtest und Nachmeldung

### Was sollte ich nachtesten?

**🔁 Bitte nachtesten?** (Reiter Meldungen, nur Beta, nach jeder neuen Version) zeigt gemeldete und bestätigte Fälle, deren Dateien sich seit der Meldung geändert haben. „selbst geändert“ heißt: genau dieses Event, Objekt oder dieser Text. „nur die Datei geändert“ heißt: etwas anderes in derselben Datei. Fälle mit dem Status „bitte nachtesten“ stehen von selbst darunter: Ist der Fehler weg, macht „Nachgetestet“ daraus „Tester sagt: behoben“, sonst wieder „bestätigt“. Ein Fall erscheint erst wieder, wenn sich nach dem Nachtest noch einmal etwas ändert.

### Ergebnis festhalten

**🔁 Nachgetestet …** gibt es bei gemeldeten Fällen im Bugreport und in „Meldungen“, dort auch im Rechtsklick.

- Mod-Version prüfen, Karte wählen (leer, wenn sie egal ist), bei Bedarf **in einem neuen Spiel** anhaken und **✓ Ist behoben** oder **✗ Problem ist weiterhin vorhanden** wählen. **＋ Noch eine Karte** gibt eine zweite Zeile mit eigenem Ergebnis.
- Darunter, was neu oder anders ist, auf Wunsch mit Bild oder Spielstand. Der englische Nachtrag setzt sich von selbst zusammen.
- **✓ Eintragen**, **📋 Kopieren** und **🌐 Ins Berichte-Repo** halten das Ergebnis am Fall fest. Neben „✓ Eintragen“ steht vorher, welcher Status daraus wird: Ist alles behoben, „Tester sagt: behoben“. Geht es auf einer Karte und auf einer anderen nicht, „teilweise behoben“, dahinter steht „2 von 3 behoben“. War der Fall schon weiter und das Problem ist überall noch da, wieder „bestätigt“.
- Gezählt wird je Karte der letzte Nachtest mit derselben Mod-Version, auch über mehrere Tage. Kommt die letzte fehlende Karte dazu, wird der Fall hellgrün. In „Meldungen“ siehst du die Karten, wenn du mit der Maus auf den Status zeigst.
- Oben stehen alle Nachtests und welche Karte mit dieser Beta noch fehlt.

### Nachmeldung

**➕ Nachmeldung …** (an denselben Stellen, nur bei gemeldeten Fällen): Dir ist später noch etwas aufgefallen? Schreib es unter **Was ist neu?**, auf Wunsch mit Stelle, Bild oder Spielstand. Der Bericht und der Status bleiben, wie sie sind.

- Darunter steht der englische Text, du kannst ihn ändern. In dieser Stufe steht dein Text unübersetzt da.
- **📋 Kopieren** ist für das Forum. Kopiert heißt noch nicht gesendet: Hake danach **steht im Forum** an. **🌐 Ins Berichte-Repo** gibt es, wenn der Fall dort einen Bericht hat. Nach einer Rückfrage steht der Text dort als Kommentar, und das Werkzeug setzt den Haken selbst. Was schon längst im Forum steht, kannst du hier eintragen und gleich anhaken.
- Spielstände gehen dabei nur als Kopie ohne Spielernamen hinaus, egal ob du sie für Discord kopierst oder ins Berichte-Repo gibst. Lassen sich die Namen nicht sicher herausnehmen, geht der Spielstand nicht mit, und das Fenster nennt ihn.
- In „Meldungen“ zeigt die Spalte **Nachträge**, was dazugekommen ist: „➕ 1“ ist eine Nachmeldung, „🔁 1“ ein Nachtest. Was noch nicht weitergegeben ist, steht mit „offen“ da. Danach lässt sich filtern, auch oben unter „Status“. Im Fenster steht dasselbe in der Spalte **Art**.

## 8. Antworten der Entwickler

Schreibt ein Entwickler im Forum unter deinen Beitrag, füge seinen Text unter **💬 Entwickler …** ein. Den Knopf gibt es in der Fehlersuche als letzten Schritt, sobald der Fall gemeldet ist, im Bugreport neben „Status des Falls“ und in „Meldungen“ für den markierten Fall, dort auch im Rechtsklick. In Klammern steht die Zahl der Nachrichten. Der Fall bekommt so einen Verlauf: links alle Nachrichten, rechts die gewählte.

- **Das ist:** Wähle, was für eine Nachricht es ist: Frage, Fehler bestätigt, Lösung bestätigt, Ist eingebaut, Entfernt, Bitte testen, So gewollt, Kein Fehler, ein Vorschlag oder Nur zur Kenntnis. Darunter steht, wie es weitergeht. Nennt die Nachricht nur einen Teil der Schlüssel aus dem Fall, steht auch das da, bevor du den Status wechselst.
- Passt dazu ein anderer Status, steht er darunter, mit **Status übernehmen** stellst du ihn um. Von selbst ändert er sich nie. Oben im Fenster siehst und änderst du ihn auch, es ist derselbe wie im Bugreport. Dahinter steht, wie er im Forum heißt, zum Beispiel „bitte nachtesten · Pending Beta Testing“.
- Schreib deine Antwort selbst. **📋 Antwort kopieren** legt sie in die Zwischenablage, danach gilt die Nachricht als beantwortet. Von selbst wird nichts verschickt.
- „Kein Fehler, ein Vorschlag“: Dann erscheinen zwei Knöpfe. **💡 Als Vorschlag weiterführen** setzt den Fall auf „so gewollt“ und öffnet die Vorschau für den Vorschlag, oder den Vorschlag, den es schon gibt. **Nur Vorschlag anlegen** lässt den Status, wenn nur ein Teil gemeint ist. Der Fall bleibt mit Link und Verlauf erhalten. In „Meldungen“ steht am Status „→ Vorschlag“, im Vorschlag führt **↗ Fall dazu** zurück. Verschickt wird nichts. Steht der Fall im Berichte-Repo und hast du dort Rechte, erscheint außerdem **🌐 Auch im Berichte-Repo als Vorschlag kennzeichnen …**: Nach einer Vorschau kommt dort der Kommentar „Kind: Suggestion“ an, und aus dem Bericht wird ein Vorschlag.
- **🗑 Löschen** über der Nachricht (oder Entf auf ihrer Karte) entfernt genau diese eine, nach einer Rückfrage. **↶ Rückgängig** holt sie zurück, solange das Fenster offen ist.
- In „Meldungen“ steht 💬 vor jedem Fall mit Nachrichten, ein Klick darauf öffnet den Verlauf. 💬❓ heißt: Eine Frage wartet auf Antwort. Der Filter **offene Rückfrage** zeigt nur diese. Andere Nachrichten warten auf keine Antwort.
- Der Name des Entwicklers bleibt auf deinem PC, er kommt in kein Paket und in keine Anfrage.

## 9. Vorschläge

**💡 Neuer Vorschlag** (in „Meldungen“, im Anfänger-Modus und in der Fehlersuche als **💡 Kein Fehler? Neuer Vorschlag**) ist da, wenn etwas kein Fehler ist, z. B. zu hoher Unterhalt.

- Drei Felder je Punkt: Wie ist es jetzt? Was schlage ich vor? Warum? Bitte auf Englisch. **＋ Punkt** sammelt weitere, auch über Tage. Gespeichert wird von selbst, ein Doppelklick in „Meldungen“ öffnet den Vorschlag wieder.
- Erledigt? Haken bei **im Beitrag** wegnehmen oder den Punkt mit ✕ löschen.
- **📊 Einnahmen aus Spielstand …** fügt je Rohstoff eine Zeile ein, auch mehrere auf einmal. Die Namen sind die deines Reichs, z. B. heißt `sr_crew` bei den Undine „Bio-Forms“.
- Der Knopf **▶ Schritt** kopiert erst den Titel, dann den Beitrag. Mit dem Haken **⌨ Mit Taste F8** geht das, ohne Discord zu verlassen. **Texte als Kasten** lässt sich abschalten. Nach dem Kopieren steht da, wie es weitergeht: senden, wenn du magst einen Thread anlegen, Link eintragen.
- Oben steht, in welchen Kanal er gehört: Beta nach `stnh_beta_suggestions`, öffentliche Fassung nach `stnh_suggestions`. Das bleibt so, auch wenn du danach umschaltest.

**💡 Aus diesem Fall …** (Fehlersuche) macht aus dem offenen Fall einen Vorschlag. **Texte aus dem Fall übernehmen** kopiert Beschreibung und Bericht in die drei Felder. Erst die Vorschau lesen und ändern, dann übernehmen. Der Fall bleibt erhalten, danach öffnet derselbe Knopf den Vorschlag dazu. Dasselbe geht in „Meldungen“ mit Rechtsklick auf einen Fall: **💡 Vorschlag daraus machen …**. Ist der Fall noch ein Entwurf, fragt das Werkzeug danach einmal, ob er ins Archiv soll.

## 10. Berichte-Repo

Das [Berichte-Repo](https://spock55000.github.io/stnh-reports/) ist die öffentliche Sammlung der Berichte auf GitHub. Der Weg nach Discord bleibt daneben.

### Einen Fall melden

Der Haken **Auch ins Berichte-Repo** steht neben „Braucht ein neues Spiel“. Mit ihm öffnet sich die Vorschau, sobald du den Link zum Beitrag eingetragen und Enter gedrückt hast. Sonst steht unter dem Link „Steht im Forum. Auch ins Berichte-Repo?“ mit **🌐 Vorschau und melden …**. Dasselbe Fenster öffnet **🌐 Ins Berichte-Repo melden …** unter dem Paket-Ordner. Anmeldung und Absenden gehen wie in der [Anleitung für Anfänger](anfaenger.md#zum-schluss-das-berichte-repo). Dazu gilt:

- Gib nie einen Code ein, den dir jemand anderes geschickt hat. Der Zugang liegt im Anmeldespeicher von Windows, **Abmelden** löscht ihn.
- Vor dem Anlegen sieht das Werkzeug bei GitHub nach, ob zu diesem Beitrag schon ein Bericht gehört. Dann legt es keinen zweiten an und merkt sich nur den Link. Klappt das Nachsehen nicht, wird nicht gemeldet. Danach steht am Fall „✓ Im Forum und im Repo“ mit beiden Links.
- Ist der Fall schon weiter als „gemeldet“ und hast du im Repo Rechte, geht der Status auf Wunsch gleich als Kommentar mit. Grafikkarte und Arbeitsspeicher gehen mit, wenn sie im Bugreport stehen.
- Nach dem Melden steht im Fenster, welche Dateien du noch anhängen musst, mit Knöpfen für Ordner und Bericht. Zieh sie im Browser in einen Kommentar und hake **angehängt** an.
- Spielstände liegen im Ordner schon als Kopie ohne Spielernamen, gepackt als .zip, denn .sav nimmt GitHub nicht an. Ist ein Spielstand ungewöhnlich aufgebaut, macht das Werkzeug keine bereinigte Kopie und verweist auf die Seite [files.html](https://spock55000.github.io/stnh-reports/files.html). Logs gehen immer über diese Seite. Ein Abbild des Arbeitsspeichers (`minidump.dmp`) geht nie mit.
- Bilder hängt das Werkzeug selbst an, wenn das Programm GitHub CLI (`gh`) in einer neuen Fassung da ist und du im Repo schreiben darfst. Jedes Bild lässt sich vorher ansehen und abwählen. Sonst stehen sie mit in der Liste.
- **📎 Dateien nachreichen …** (in „🔄 Abgleichen“ unter „Nur bei dir“) zeigt alle Berichte, bei denen noch Dateien fehlen.

### Abgleichen

**🔄 Abgleichen** (oben in „Meldungen“) vergleicht deine Fälle mit dem Berichte-Repo, nur lesend. Zugeordnet wird über den Link zum Beitrag.

- **Neu im Repo**: Markierte holen, auch mehrere auf einmal. Steht dahinter „Vielleicht dasselbe wie“, geht es um dasselbe Event oder denselben Schlüssel.
- **Anderer Status**: Beide Stände stehen nebeneinander, das Werkzeug schlägt den weiteren vor. „beide geändert“ heißt, dass sich seit dem letzten Abgleich beide Seiten geändert haben, dann schlägt es nichts vor.
  - **Der vom Repo** übernimmt den Status von dort. **Nur hier behalten** ändert im Repo nichts, das Werkzeug fragt danach erst wieder, wenn sich eine Seite ändert. **Später** verschiebt es auf den nächsten Abgleich. Mit dem Haken **Schon entschiedene zeigen** kommt eine Zeile zurück.
  - **🌐 Meinen ins Repo geben …** geht auch für mehrere markierte: Ein Fenster zeigt alle Zeilen mit altem und neuem Status. Erst der Klick dort schreibt die Kommentare, einen nach dem anderen mit kurzer Pause. **Anhalten** geht jederzeit. Kommt ein Fehler, hält es selbst an und sagt, was schon draußen ist. Dafür musst du bei GitHub angemeldet sein und im Berichte-Repo Rechte haben, sonst steht der Grund da.
  - Dasselbe gibt es am Fall: Steht im Repo ein anderer Status, erscheint im Bugreport **🌐 Status auch ins Repo geben …**.
- **Antworten**: Kommentare, die das Team im Berichte-Repo unter deine Fälle geschrieben hat. **💬 In den Verlauf legen** trägt die markierten in den Verlauf mit dem Entwickler ein, mit Name, Datum und einer Vorbelegung für „Das ist:“. **Nicht nötig** blendet sie aus. Jeder Kommentar kommt nur einmal. Eigene, die vom Bot und reine Zeilen wie „Status: Fixed“ stehen hier nicht, und am Status ändert sich nichts von selbst.
- **Nur bei dir**: gemeldete Fälle, die dort fehlen. **🌐 Melden …** öffnet den Fall mit der Vorschau. **🌐 Alle fehlenden melden …** zeigt eine Liste aller Fälle mit einem Beitrag in Discord, oder nur die markierten, wenn du mehrere markiert hast und „Melden …“ klickst. Ein Klick auf eine Zeile zeigt genau den Text, der öffentlich wird. Wo etwas auffällt (deutsche Reste, dein Benutzername, vielleicht schon vorhanden), ist der Haken nicht gesetzt. Erst **🌐 12 öffentlich melden** (die Zahl ist die der angehakten) schickt sie ab, einen nach dem anderen mit kurzer Pause. **Anhalten** geht jederzeit, der nächste Lauf macht beim Rest weiter. Auch hier sieht das Werkzeug vor jedem Bericht nach, ob es ihn schon gibt.
- Danach zeigen in „Meldungen“ die Spalten **Repo-Nr.** und **Von**, was dort steht. Der Name bleibt in dieser Liste, er kommt in keinen Fall, kein Paket und keine Anfrage an eine KI. Kennt das Repo ein Event schon, steht das im Bugreport unter der Ampel.
- Unter **⚙ Einstellungen** → **Meldungen** lässt sich **Beim Start nach neuen Meldungen sehen** einschalten. Dann steht am Knopf eine Zahl. Ohne Internet passiert nichts.

### Einen Fall holen

**🌐 Fall holen …** (oben in „Meldungen“) öffnet einen Bericht aus dem Berichte-Repo als eigenen Fall: Nummer oder Link eintragen, ansehen, **Fall anlegen**. Titel, Texte, Tags, Version, Karte, Reich, Status und Link kommen mit.

- Anhänge und Bilder lädt das Werkzeug erst, wenn du zustimmst. Vorher stehen Name und Größe da. Geladen wird nur von GitHub und nur, was als Bild, Text, Archiv oder Spielstand bekannt ist.
- Gibt es zu diesem Bericht schon einen Fall, wird er auf Wunsch ergänzt: Er bekommt nur, was ihm fehlt, deine Texte bleiben.
- Der Text stammt von anderen, das steht auch im Fall dabei. Gelesen wird nur, geschickt wird nichts.

## 11. Mod-Versionen

Reiter **🔄 Mod-Versionen**, nur Beta. **▶ Was ist neu?** vergleicht zwei Beta-Versionen aus dem Git-Verlauf (nur lesen, Fork muss nicht offen sein). Voreingestellt ist deine zuletzt installierte Version gegen die aktuelle.

- Verglichen wird nach Events, Skriptobjekten und Textschlüsseln, nicht nach Zeilen. Klick zeigt alt und neu.
- **Betrifft** zeigt oben, was zu deinen Fällen gehört (auch archivierten): vielleicht ist ein Fehler behoben.
- Neues Spiel? Manche Änderung wirkt nicht in einem laufenden Spielstand. Bei Karten steht „Neues Spiel nötig“, bei vorgegebenen Reichen, Startsystemen, Ursprüngen und Events, die nur beim Spielstart laufen, „Wahrscheinlich neues Spiel nötig“. Das zweite ist eine Vermutung. Steht nichts da, weiß das Werkzeug es nicht. Am Fall gibt es dafür den Haken **Braucht ein neues Spiel** (Bugreport und „💬 Entwickler …“). In „Meldungen“ steht dann 🆕 vor dem Status.
- Holt Fork eine neue Beta, meldet das Werkzeug das im Protokoll und liest die Mod-Dateien neu ein.

## 12. Testplan

**✅ Testplan** oben rechts öffnet ein eigenes Fenster mit den Punkten, die du in diesem Durchgang prüfen willst. Es kann auf einem anderen Monitor liegen, auch wenn das Werkzeug verkleinert ist.

### Punkte holen

- **🌐 Pläne der Entwickler …** holt offene Testpläne von der Seite des Berichte-Repos: auswählen, ansehen, einlesen. Stand und Notizen bleiben, wenn du einen Plan später noch einmal holst. Deine eigenen Punkte ändert ein Plan nie, auch wenn sie genauso heißen. Am Punkt steht, aus welchem Plan er stammt. Ergebnisse schickt das Werkzeug nicht zurück. Es geht dabei nur nach deinem Klick ins Internet, nur lesend und nur zu dieser einen Seite, ohne Anmeldung und ohne Angaben über dich oder deinen PC.
- **Aus Datei …** liest eine Textliste: je Punkt eine Zeile `[ ] 1.2 Handel` (`[x]` = schon in Ordnung), darunter eingerückt die Beschreibung. Zeilen mit `Richtig: …`, `Fehler: …`, `Reich: …` und `Notiz: …` (auf Englisch `Expected: …`, `Wrong: …`, `Empire: …`) kommen an ihren Platz. Nicht eingerückte Zeilen davor sind die Überschrift. Was sich nicht zuordnen lässt, zeigt ein Klick auf die Überschrift.
- **Letzte Datei neu einlesen** oder dieselbe Datei noch einmal wählen: Geänderte Texte kommen herein, Stand und Notizen bleiben, gelöscht wird nichts.
- **＋ Punkt** und **✎ Ändern** zum Eintippen. Sortiert wird nach Reich, darin nach Überschrift.
- **Reich …** trägt das Reich für alle Punkte ohne eigenes ein, auch für eine schon eingelesene Liste. Beim Einlesen kommt die Frage von selbst, mit einem Vorschlag aus dem Text.

### Abhaken

- **✓ Ja, passt**, **– Nicht prüfbar** und **⏳ Später** springen zum nächsten offenen Punkt. Bei **✗ Nein, Fehler** bleibt der Punkt stehen, damit du eine Notiz schreiben kannst.
- **✗ Nein, Fehler** legt außerdem einen Entwurf an, mit Uhrzeit, Bild und neuestem Spielstand. Also: im Spiel Win + Shift + S, Bereich wählen, dann auf „Nein, Fehler“ tippen. Der offene Fall bleibt, wie er ist, analysiert wird nichts. **↗ Entwurf öffnen** führt hin. Ein Bild wird nur einmal benutzt. Liegt noch ein altes in der Zwischenablage, bitte im Entwurf mit ✕ entfernen.
- Mit dem Finger: Wischen rollt Liste, Text und Notiz, Tippen wählt einen Punkt aus. Die Bildlaufleisten sind dafür breiter.
- Über dem Spiel ist das Fenster nur im Fenstermodus oder randlos zu sehen, nicht im echten Vollbild.
- **Alles wieder offen** beginnt einen neuen Durchgang: Stand und Notizen werden geleert. Vorher wird alles in `testplan_<Datum>_<Uhrzeit>.json` gesichert. Entwürfe bleiben, wie sie sind.
- Gespeichert wird nach jeder Änderung von selbst in `testplan.json` neben dem Werkzeug. Rechts über der Notiz steht, wann zuletzt.

### Punkte zu gemeldeten Fällen

**🔗 Fall verknüpfen …** ist für Punkte, die einen schon gemeldeten Fall nachprüfen. In einer Textliste geht es auch mit der Zeile `Fall: 2026-12-25_232901` (die Kennung ist der Dateiname des Falls).

- **✓ Ja, passt** trägt dort einen Nachtest ein, der Fall wird „Tester sagt: behoben“. Gehören mehrere Punkte zum selben Fall, erst wenn alle passen. Der Nachtrag liegt danach bereit (**➕ Nachtrag …**), gesendet wird er nur von dir.
- **✗ Nein, Fehler** öffnet „Nachgetestet“ mit „weiterhin vorhanden“ und deiner Notiz, statt einen zweiten Fall anzulegen. **Das ist ein anderer Fehler** legt doch einen Entwurf an.
- Änderst du die Antwort, bekommt der Fall seinen vorigen Status zurück, wenn ihn seitdem niemand geändert hat.
- Ist nichts verknüpft, der Punkt klingt aber nach einem gemeldeten Fall, fragt das Werkzeug vor dem neuen Entwurf. Von selbst verknüpft es nie.

## 13. Nach dem Spielen

Läuft das Werkzeug beim Spielen nebenher, zeigt es nach dem Beenden von Stellaris eine kurze Übersicht:

- Neue Meldungen im `error.log`: solche, die in keinem früheren Log standen. Markierte kommen in den Entwurf, die ersten fünf sind schon markiert. Beim allerersten Mal gibt es noch keinen Vergleich.
- Letzter Spielstand und neue Screenshots seit dem Start, aus dem Spiel (F11) und von Windows. Was nicht dazugehört, bitte abwählen.
- Ist Stellaris abgestürzt, steht das oben, mit Datum und Uhrzeit. Mit dem Haken kommt der Absturzbericht in den Entwurf.
- Lohnt sich ein Entwurf? Bekannte Meldungen erklärt das Werkzeug in einfachen Worten, wenn du die Zeile anklickst. Es sagt nur, was die Meldung selbst sagt. Unbekannte bleiben ohne Erklärung.
- **→ Entwurf anlegen** macht daraus einen Fall in „Meldungen“. Der offene Fall bleibt, wie er ist.

Abschalten: Haken **Nach dem Spielen zeigen** im Fenster oder **Übersicht nach dem Spielen** unter **⚙ Einstellungen**. Im Anfänger-Modus erscheint sie nicht. Am Spiel ändert das Werkzeug nichts, es sieht nur nach, ob es läuft.

## 14. Einstellungen

**⚙ Einstellungen** oben rechts gibt es in jeder Stufe. Links wählst du den Bereich, alles wirkt sofort.

- **Allgemein**: Fassung der Mod, Rechtschreibung (**Unbekannte Wörter unterstreichen**), Übersicht nach dem Spielen und **Sprache**. Die Auswahl mit Flagge (Deutsch, Englisch, Finnisch) schaltet die ganze Oberfläche sofort um (Englisch = britisch), der Forumsbeitrag bleibt Englisch. Debug-Protokoll, Spielstand-Auswertung und CSV bleiben deutsch. Übersetzungen verbessern: `sprachen.json` (deutscher Text → `en`, `fi`), danach das Werkzeug neu starten.
- **Aussehen**:
  - **Farbe** (Hell, Hellgrau, Grau, Schwarz, Dunkelblau, Sternentag, Sternennacht, Hoher Kontrast) und **Form** lassen sich frei kombinieren. **Klassisch** ist wie früher, **Eckig** und **Rund** haben eine Kopfzeile, einen orangen Knopf für das Wichtigste und den Status in „Meldungen“ als farbiges Schild.
  - **Bei Farbschwäche: Blau und Orange statt Grün und Rot** gilt in jedem Design. Ein Zeichen oder Wort steht immer dabei. **Hoher Kontrast** ist etwas anderes: Weiß auf Schwarz, für schwache Augen oder grelles Licht.
  - **Größe** geht von 80 bis 150 %. **Auf Standard zurücksetzen** stellt das ganze Aussehen zurück.
  - **Icon**: **Fadenkreuz** oder **Ring**. **🔗 Verknüpfung anlegen** legt eine auf dem Desktop mit diesem Icon an, sie startet dasselbe wie `Starten.bat`. Wechselst du später das Icon, bekommt die Verknüpfung es mit.
  - **📌 Zum Anheften vorbereiten …** legt dieselbe Verknüpfung ins Startmenü und zeigt ein Fenster mit vier Schritten: altes Zeichen lösen, **📂 Ordner zeigen**, Rechtsklick auf „ARGUS (STNH)“ und „An Taskleiste anheften“, danach neu starten. Das Fenster bleibt über dem Explorer stehen. Den Klick zum Anheften musst du selbst machen, Windows erlaubt ihn keinem Programm.
- **Ordner**: Mod, Stellaris, Logs, Spielstände und gesicherte Stellaris-Stände. ✓ heißt gefunden. Steht ⚠ hinter „Ordner“, wurde einer nicht gefunden. Ein Klick auf den Mod-Ordner oben links im Hauptfenster öffnet gleich diesen Bereich.
- **Meldungen**: Archiv, Tags und das Nachsehen beim Start.
- **Wartung**: **🔎 Einrichtung prüfen** zeigt mit ✓ und ✗, ob alles läuft, und sagt, was fehlt. **🧹 Debug-Ordner aufräumen** listet alle Ordner mit Titel, Datum und Größe. „⚠ kein Fall mehr“ heißt, dass es den Fall dazu nicht mehr gibt. Ausgewählte kommen nach einer Rückfrage in den Papierkorb. Der offene Fall und `fehler.log` bleiben immer.
  **⬆ Nach neuer Version sehen …** gibt es nur im Paket ohne Python-Installation, sonst holt Fork die neue Version. Vor dem Einspielen sichert das Werkzeug den alten Stand samt Fällen, Vorschlägen, Testplan und Einstellungen in einen Ordner `_sicherung_…`. Bilder und Spielstände fasst es nicht an.
- **Über A.R.G.U.S.**: Version und Problem melden.

### Sprache

**Sprache** steht unter ⚙ Einstellungen, Bereich Allgemein. Deutsch, Englisch und Finnisch sind vollständig. Fehlt in einer anderen Sprache ein Text, steht er auf Englisch da. Was eine KI übersetzt hat, ist dort so gekennzeichnet. **✏ Falschen Text melden …** daneben hilft, es zu verbessern: Text suchen, richtigen Text eintippen, kopieren und selbst auf GitHub abschicken.

## 15. Tabellen und Fenster

- Sortieren: Ein Klick auf eine Überschrift sortiert aufsteigend (▲), der zweite absteigend (▼), der dritte stellt die alte Ordnung wieder her. Umschalt + Klick nimmt eine weitere Spalte dazu, z. B. erst nach „Analyse“ (▲1) und darin nach „Status“ (▲2), höchstens drei. Buchstaben tippen springt zum ersten passenden Eintrag, zuerst in der sortierten Spalte. Bei den Abhängigkeiten bleibt die Reihenfolge, sie zeigt die Verschachtelung.
- Filtern: Klick auf das kleine **▾** an einer Überschrift (oder Rechtsklick darauf → **▾ Filtern …**) zeigt alle Werte der Spalte mit Haken und Anzahl. Mehrere Haken heißt „eins davon“, Filter in mehreren Spalten gelten alle zugleich. Über der Liste steht, was gefiltert ist, ein Klick darauf nimmt es weg, **Alle Filter löschen** alles. Strg + Umschalt + L öffnet das ohne Maus.
- Filter merken: **💾 Merken …** speichert sie unter einem Namen, zum Beispiel „Offene Undine-Fälle“. Du findest sie im Rechtsklick auf eine Überschrift unter **Gemerkte Filter**, dort lassen sie sich auch umbenennen und löschen. Beim nächsten Start ist nichts gefiltert. Filter gibt es in Meldungen, Mod-Versionen, den Treffern der Fehlersuche und „Ähnliche Fehler“, für Experten auch in MIDAS, Lokalisierung, Texte und den Benchmarks.
- Breite: Passt etwas nicht hinein, erscheint unten ein Rollbalken (oder das Mausrad zur Seite kippen, oder Umschalt + Mausrad). Zwischen den Überschriften stehen dünne Linien: Ziehen ändert die Breite, Doppelklick passt sie dem Inhalt an, wie in Excel. Rechtsklick auf eine Überschrift passt eine oder alle Breiten an oder setzt sie zurück.
- Spalten: Unter Rechtsklick auf eine Überschrift → **Spalten** blendest du sie ein und aus. Die Überschrift mit der Maus ziehen verschiebt eine Spalte, ohne Maus geht es mit **Nach links** und **Nach rechts**. **Standard wiederherstellen** setzt beides zurück. Breiten, Auswahl und Reihenfolge merkt sich das Werkzeug je Tabelle.
- Kopieren: Strg + A markiert alle sichtbaren Zeilen, wo man mehrere markieren kann. Strg + C kopiert die markierten mit Überschriften, in Excel landet jede Angabe in ihrer Spalte, nie als Formel. Rechtsklick auf eine Zeile hat auch **Nur diese Zelle kopieren**. **Als CSV speichern …** schreibt, was gerade zu sehen ist, für Excel.
- Suche in Texten: Strg + F in jedem Textfeld, z. B. in den Fundstellen. Eingabe springt weiter, Umschalt + Eingabe zurück, Esc schließt. Ein markiertes Wort wird gleich übernommen.
- Zweiter Monitor: Alle Fenster öffnen sich dort wieder, wo du sie zuletzt hattest. **⧉** (rechts neben den Reitern „Fundstellen“ … und über der Vorschau des Bugreports) zeigt den Text im eigenen Fenster. Er läuft dort mit, und das Fenster bleibt stehen, wenn das Werkzeug verkleinert ist. Ändern lässt er sich dort nicht.

## 16. Protokoll und Probleme mit dem Werkzeug

Drei kleine Knöpfe stehen unten rechts:

- **Protokoll**: alle Statusmeldungen seit dem Start.
- **Debug-Verlauf**: was du im Werkzeug bedient hast und was im Hintergrund läuft, live und nur zum Lesen. „Zeigen“ wählt eine Art, z. B. Fall, Fehler stehen immer dabei. Strg + F sucht, **📂 Ordner öffnen** führt zu den Dateien. Wer hochrollt, liest in Ruhe weiter. Beide Fenster merken sich ihren Platz und gehen beim nächsten Start wieder auf, wenn sie beim Beenden offen waren.
- **🛠 Problem melden** ist für Fehler im Werkzeug selbst, nicht in der Mod. Der frühere Absturzbericht steckt darin. Der Knopf steht auch in **⚙ Einstellungen** und im Debug-Verlauf. Nach einem Fehler im Werkzeug steht „⚠“ am Knopf.
  - Ein Titel und drei kurze Felder genügen. Dazu stellt das Werkzeug selbst zusammen: Version, Abstürze und Programmfehler, das Ergebnis von „Einrichtung prüfen“, einige Einstellungen und die letzten Knöpfe. Der offene Fall und ein Bild kommen nur mit, wenn du es willst.
  - Schlüssel, Anmeldungen, dein Name, der Name deines Rechners, volle Pfade und Adressen aus deinem Netz nimmt das Werkzeug heraus. Unten steht alles, was hinausgeht, du kannst es ändern.
  - **📋 Kopieren** und **💾 Speichern …** sind zum Weitergeben, **🌐 Auf GitHub melden …** legt den Bericht öffentlich im Repo des Werkzeugs an. Mit einer Anmeldung bei GitHub geht das direkt, vorher siehst du Titel und Text. Ohne Anmeldung öffnet sich der Browser: Der Titel steht dort schon, den Bericht fügst du mit Strg + A und Strg + V ein. Von selbst wird nichts verschickt.
  - Nach einem Absturz fragt das Werkzeug beim nächsten Start danach. Das passiert auch, wenn Windows es beim Herunterfahren beendet. Startet es gar nicht, liegt der Bericht als `debug/startfehler.md` da.

**📂 Debug** in der Fehlersuche öffnet den Ordner mit allen Schritten des aktuellen Falls. Was in diesem Ordner steht und was das Werkzeug bei Hängern und Abstürzen festhält, steht im [Nachschlageteil für Experten](experte.md#der-debug-ordner).

## 17. Bekannte Grenzen

Die Spielstand-Auswertung betrachtet nur dein eigenes Reich und Planeten, deren ID du angibst, nicht Flotten oder KI-Reiche im Einzelnen. Bedingungen mit eigenen Triggern (Abfragen) der Mod, z. B. `has_ancrel`, kann sie nicht prüfen und sagt das.
