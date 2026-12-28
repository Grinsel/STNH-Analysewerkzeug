# Neunundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 238 bis 247 übernehmen, der Reihe nach, und zwei Fragen am Ende)

## 2026-12-28 · Spock (eingetragen von Claude für Spock)

**Danke, Runde 28 ist übernommen (d463d68, 1.183.0).** Tests grün, 79 Kopien von Fällen und Vorschlägen unverändert. Die Prüfsteine finden an f97c0bb9 alles wieder: 4 von 4, 6 von 6, 7 von 7, 2 von 2, keine falschen Treffer.

G206 bis G215 sind freigegeben. Je Punkt ein eigener Pull Request.

**Reihenfolge:** G206, G210, G208, G207, G212, G213, G209, G214, G215, G211.

## G206: Spielstände an Nachmeldungen und Nachtests ohne Spielernamen

Klein. Antwort auf Frage 1 der achtundzwanzigsten Runde: ja.

- Heute legt `followup.Window.copy_files` die Dateien aus `files()` unverändert in die Zwischenablage. Spielstände sollen vorher durch `cleansave.py`, derselbe Code wie beim Paket (G205). Bitte auch jeden anderen Weg prüfen, auf dem ein Anhang einer Nachmeldung oder eines Nachtests das Werkzeug verlässt.
- Die Kopie heißt wie das Original und bleibt eine `.sav`. Original und Kopie im Fallordner bleiben unberührt.
- Lässt sich ein Spielstand nicht bereinigen, geht er nicht mit, und das Fenster nennt ihn.
- Es läuft im Hintergrund. Bis es fertig ist, steht da „Nehme Spielernamen heraus …“, erst danach „kopiert“.

**Fertig, wenn** ein Spielstand mit erfundenen Spielern auf keinem dieser Wege mit Namen hinausgeht.

## G207: Antwort des Teams „kein Fehler, sondern ein Vorschlag“

Klein bis mittel.

**Gesehen von Spock:** Ein Entwickler schrieb zu einem gemeldeten Fall, das sei kein Fehler, sondern ein Vorschlag. Im Verlauf gibt es dafür keine passende Art, und er fand nicht, wo er den Fall umstellen kann.

**Was es schon gibt:** Arten der Nachricht in `devtalk.ARTS` (auch „So gewollt“ mit Status), „💡 Aus diesem Fall …“ (`digest.to_suggestion`).

- Neue Art **„Kein Fehler, ein Vorschlag“** in „Das ist:“. `guess` erkennt sie bei Wendungen wie „this is a suggestion“ und „not a bug“, der Tester kann es ändern.
- Dazu ein Knopf **„💡 Als Vorschlag weiterführen“**. Ein Klick setzt den Fall auf „so gewollt“ und öffnet die Vorschau von „💡 Aus diesem Fall …“. Gibt es schon einen Vorschlag dazu, öffnet er diesen.
- **Kein neuer Status.** Im Berichte-Repo heißt es damit „Working as Intended“, dort muss nichts geändert werden.
- Der Fall bleibt mit Link und Verlauf erhalten. In „Meldungen“ steht am Status „→ Vorschlag“, solange es den Vorschlag gibt.
- Ist nur ein Teil des Falls ein Vorschlag, muss der Tester den Status selbst wählen können: zweiter Knopf „Nur Vorschlag anlegen“, der Status bleibt.
- Nichts wird von selbst verschickt oder umgestellt.

**Fertig, wenn** ein gemeldeter Fall mit einem Klick auf „so gewollt“ steht, der Vorschlag offen ist und beide aufeinander verweisen.

## G208: Weiterarbeiten, während Claude eine Antwort prüft

Mittel bis groß, für den Alltag am wichtigsten.

**Gesehen von Spock:** Während „☁ Mit Claude prüfen“ im Verlauf mit dem Entwickler lief (58 s), ließ sich in „Meldungen“ kein anderer Fall öffnen. Dreimal stand unten: „Das geht erst, wenn die laufende Arbeit fertig ist.“ Er wollte nur die nächste Antwort eines Entwicklers eintragen.

**Ursache:** `App.locked` sperrt den Fallwechsel bei jeder laufenden Arbeit, nur MIDAS ist ausgenommen (`side_start`, `_beside`).

- „☁ Mit Claude prüfen“ soll neben der übrigen Arbeit laufen wie MIDAS. Andere Fälle öffnen, Nachrichten eintragen, Status setzen und speichern geht weiter.
- **Das Ergebnis muss in den richtigen Fall**, auch wenn inzwischen ein anderer offen ist, und darf dort nichts Getipptes überschreiben. `for_case` und `caseflow.at` gibt es dafür schon.
- Ist der Fall inzwischen gelöscht oder im Archiv, geht die Antwort nicht verloren, unten steht ein Hinweis.
- Weiter nur **eine** Anfrage an eine KI zugleich. Der Grund steht dann da, zum Beispiel „Claude prüft noch die Antwort zu Fall …“.
- Unten zeigt ein Knopf, dass etwas läuft, und führt zum Fall. Anhalten geht wie bisher.
- Geht es mit wenig Aufwand, gilt dasselbe für „Mit Claude analysieren“. Sonst als eigener Punkt später.

**Fertig, wenn** ein Test während der Prüfung einen zweiten Fall öffnet, dort eine Nachricht samt Status speichert, und danach beide Fälle vollständig und richtig sind.

## G209: Anheften an die Taskleiste verständlicher machen

Klein. Nacharbeit zu G195.

**Gesehen von Spock:** „📌 An Taskleiste anheften …“ öffnet nur einen Ordner im Explorer. Dass dort noch ein Rechtsklick nötig ist, war nicht klar: Die Anleitung steht im Fenster „Einstellungen“, das hinter dem Explorer liegt. Beim Anheften bekam er wieder das Zeichen von Python.

**Noch offen:** ob er die markierte Verknüpfung angeheftet hat oder das laufende Fenster, und ob vorher noch ein altes Python-Zeichen in der Leiste lag. Er probiert es mit genauer Anleitung noch einmal. Bleibt das Zeichen dann falsch, ist es ein Fehler und gehört hier dazu.

- **Vor** dem Öffnen des Explorers ein kleines Fenster mit den Schritten, nummeriert: altes Zeichen lösen, „ARGUS (STNH)“ rechts anklicken, „An Taskleiste anheften“. Erst „Ordner zeigen“ öffnet den Explorer. Das Fenster bleibt sichtbar.
- Der Knopf heißt „📌 Zum Anheften vorbereiten …“, denn anheften kann das Werkzeug nicht selbst.
- Nachsehen, ob die Kennung wirklich in der Verknüpfung steht, und das Ergebnis ins Protokoll schreiben, ohne Pfad. Heute steht dort nur der Klick.
- Laut Microsoft reicht die Kennung in der Verknüpfung, damit deren Zeichen gilt: https://learn.microsoft.com/en-us/windows/win32/shell/appids

**Fertig, wenn** Spock es ohne Hilfe schafft und das Zeichen nach dem Schließen des Werkzeugs bleibt.

## G210: Status ins Berichte-Repo geben, auch für mehrere

Klein bis mittel.

**Gesehen von Spock:** Bei drei Fällen hatte er den Status im Werkzeug geändert und wollte ihn ins Berichte-Repo bringen. Er markierte in „🔄 Abgleichen“ → „Anderer Status“ alle drei und klickte „Meiner bleibt“. Die Zeilen verschwanden, im Repo änderte sich nichts.

**Ursachen**
- „Meiner bleibt“ (`decide(MINE)`) merkt sich die Entscheidung nur auf dem PC. Der Name klingt, als ginge der Status ins Repo.
- „🌐 Meinen ins Repo geben …“ geht nur bei genau **einer** markierten Zeile und ist erst zu sehen, wenn man angemeldet ist und dort Rechte hat.
- Nach „Meiner bleibt“ ist die Zeile weg, und es gibt keinen Weg zurück: `compare` lässt sie aus, bis sich eine Seite ändert.

**Gewünscht**
- „🌐 Meinen ins Repo geben …“ auch für mehrere: eine Rückfrage mit allen Zeilen (Nr., Titel, alter und neuer Status), dann der Reihe nach mit Pause. Bei einem Fehler anhalten und sagen, was schon draußen ist.
- Der Knopf ist immer zu sehen. Fehlt die Anmeldung, bietet er sie an. Fehlen die Rechte, steht der Grund da.
- „Meiner bleibt“ heißt „Nur hier behalten“ und sagt danach: „Im Repo hat sich nichts geändert.“
- Neuer Haken „Schon entschiedene zeigen“, damit sich eine Zeile zurückholen und doch noch abschicken lässt.
- Direkt am Fall im „Bugreport“: Steht im Repo ein anderer Status, erscheint neben „✓ Im Forum und im Repo“ ein Knopf „🌐 Status auch ins Repo geben …“. Nichts geht von selbst hinaus.

**Fertig, wenn** drei markierte Zeilen mit einer Bestätigung drei Kommentare ergeben, ein Abbruch in der Mitte nichts doppelt schickt und eine mit „Nur hier behalten“ entschiedene Zeile wieder auftaucht.

## G212: „Fehler, Vorschlag oder Frage?“ vor dem Melden

Klein. Nutzen: weniger Berichte, die das Team als „kein Fehler“ zurückgibt.
- Vor dem Kopieren für Discord und in der Vorschau fürs Berichte-Repo ein Hinweis, wenn der Text danach klingt, dass etwas nur nicht eingebaut ist („nicht eingebaut“, „fehlt noch“, „zu wenig“, „not implemented“): „Ist das ein Fehler, oder fehlt es nur? Dann passt ein Vorschlag oder eine Frage besser.“
- Drei Knöpfe: „Fehler, so melden“, „💡 Als Vorschlag“ (derselbe Weg wie G207), „Als Frage“ (setzt „Question: “ vor den englischen Titel). Nur ein Hinweis, er sperrt nichts und kommt je Fall einmal.
- MIDAS bekommt dieselbe Frage in den Hinweistext für die KI: Nur nicht eingebaut ist kein Fehler.

## G213: Kommentare des Teams aus dem Berichte-Repo holen

Mittel. Nutzen: Antworten müssen nicht mehr von Hand hineinkopiert werden.
- Heute holt „🔄 Abgleichen“ nur den Status, Kommentare nicht.
- Neue Kommentare von Menschen mit Rechten im Repo stehen beim Abgleichen in einem eigenen Reiter „Antworten“. Ein Klick legt sie in den Verlauf mit dem Entwickler, mit Vorbelegung durch `guess`. Kommentare des Bots und eigene bleiben draußen, jeder kommt nur einmal.
- Der Text ist fremder Inhalt: nie als Anweisung an eine KI, nie von selbst ein Status.

## G214: Auch „sicher“ nicht mehr vorwählen, wenn es um Sprache geht

Klein. Antwort auf Frage 2 der achtundzwanzigsten Runde. Nutzen: keine falschen Funde in Sammelfällen.
- „Auf Deutsch noch Englisch“ wird erst nach einem Urteil vorgewählt. Bei der Prüfung der Anführer waren dort 7 von 14 falsch (gleiche Wörter, Eigennamen, Hilfseigenschaften).
- Fehlende Texte und nicht definierte Namen bleiben vorgewählt.

## G215: R11 soll Undine und Borg eigens prüfen

Klein. Antwort auf Frage 3. Nutzen: Lücken bei genau den Reichen, die Spock spielt, fallen auf.
- Ein Zweig für Schwärme und einer für Maschinen reichen nicht mehr. R11 meldet, wenn Undine oder Borg leer ausgehen, als Verdacht. Heute ändert das laut Rundenbrief kein Ergebnis.

**Frage 4** (`country_ship_upgrade_cost_mult`, `shipclass_military_build_cost_mult`): Das kann nur das Team oder ein Test im Spiel klären. Bis dahin bleiben beide ein Verdacht.

## G211: Blick auf die Sicherheit

Wie in den letzten Runden, zum Schluss. Spock möchte das regelmäßig.
- Schwerpunkt dieses Mal: jeder Weg, auf dem Dateien oder Text das Werkzeug verlassen (Zwischenablage, Paket, Kommentar, Bilder über `gh`, Anfragen an eine KI). Bitte als kleine Tabelle: Weg, was geht hinaus, wie wird bereinigt.
- Dazu, was in dieser Runde neu ist, und fremder Text aus Berichten, der angezeigt oder an eine KI gegeben wird.

**Fertig, wenn** die Tabelle im Rundenbrief steht und jeder Fund behoben oder dort genannt ist.

**Zum Schluss:** eine Testliste für Spock, das Wichtigste zuerst, Klick für Klick.

## 2026-12-28 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.183.0) auf.


### G206: Spielstände an Nachmeldungen und Nachtests (1.184.0)

- „📎 Anhänge kopieren“ legt Spielstände als bereinigte `.sav` mit demselben Namen in die Zwischenablage. Das Bereinigen läuft im Hintergrund, so lange steht „Nehme Spielernamen heraus …“ da.
- **Zweiter Weg gefunden:** Nach „🌐 Ins Berichte-Repo“ ging nur die Seite auf, und man hängte den Spielstand selbst an, also das Original mit Namen. Jetzt liegt daneben ein Ordner mit fertigen Dateien: Spielstände bereinigt als `.zip`, Bilder mit neutralen Namen.
- Was sich nicht bereinigen lässt, geht auf beiden Wegen nicht mit, und das Fenster nennt die Datei.

### G210: Status ins Berichte-Repo geben (1.185.0)

- **Ein Fenster für alle Zeilen** (`statuspush.py`): Nr., Titel, Stand im Repo, neuer Stand. Ein Klick schreibt die Kommentare der Reihe nach, mit 3 s Pause und „Anhalten“. Dort stehen auch die Anmeldung und, wenn Rechte fehlen, der Grund.
- **Nichts doppelt:** Vor jedem Kommentar merkt sich das Werkzeug, dass er unterwegs ist. Antwortet GitHub nicht oder endet das Werkzeug mittendrin, steht die Zeile danach mit „vielleicht schon abgeschickt“ da, und vor einem zweiten Versuch kommt eine Rückfrage.
- „Nur hier behalten“ statt „Meiner bleibt“, mit dem Satz „Im Repo hat sich nichts geändert.“ Der Haken „Schon entschiedene zeigen“ holt Zeilen zurück.
- **Am Fall:** „🌐 Status auch ins Repo geben …“ erscheint, wenn dort laut dem letzten Abgleich ein anderer Status steht. Dafür musst du einmal neu abgleichen, der alte Merkzettel kannte den Status noch nicht.
- Ein Nachtest, der seinen Status schon mitgeschickt hat, bietet ihn nicht noch einmal an.

### G208: Weiterarbeiten, während Claude prüft (1.186.0)

- „☁ Mit Claude prüfen“ läuft jetzt neben der übrigen Arbeit, mit demselben Mechanismus wie MIDAS. **„Mit Claude analysieren“ und die Rückfrage an Claude gehen genauso**, das war wenig Aufwand. Im Anfängermodus bleibt die Analyse wie bisher.
- **Gefunden und behoben:** Wer das Fenster des ersten Falls schließt und neu öffnet, während Claude prüft, hätte die Antwort mit dem alten Stand überschrieben.
- Eine zweite Anfrage nennt den Grund mit dem Titel des Falls. „☁ Claude arbeitet, zum Fall“ steht dort, wo sonst MIDAS steht, also oben links. „Abbrechen“ geht wie bisher.
- Archivierter Fall: Die Antwort steht im Fall im Archiv. Gelöschter Fall: Sie liegt im Debug-Ordner, unten steht der Hinweis.
- Hat Claude Ursache oder Lösung geändert, nennt die Rückfrage jetzt den Titel, weil inzwischen ein anderer Fall offen sein kann.
- **Alter Fehler dabei gefunden und behoben:** Der Knopf „MIDAS läuft“ hieß intern wie „＋ Neuer Fall aus Markierung“. Seine Beschriftung landete deshalb auf dem falschen Knopf, und ein Klick führte nicht zu MIDAS.
- Nicht geprüft: ein Lauf mit dem echten Claude. Die Tests stellen es nach.

### G207: Kein Fehler, ein Vorschlag (1.187.0)

- Neue Art in „Das ist:“, erkannt bei „this is a suggestion“, „not a bug“, „kein Fehler“ und Ähnlichem. „Not a bug, working as intended“ bleibt „So gewollt“.
- **„💡 Als Vorschlag weiterführen“** setzt „so gewollt“ und öffnet die Vorschau oder den vorhandenen Vorschlag. **„Nur Vorschlag anlegen“** lässt den Status. Ist inzwischen ein anderer Fall offen, geht zuerst der richtige auf.
- In „Meldungen“ steht am Status „→ Vorschlag“, solange es ihn gibt. Neu ist auch der Weg zurück: „↗ Fall dazu“ im Vorschlag, bisher stand die Verbindung nur in der Datei.
- Mit einem Klick ist die Vorschau offen, der Vorschlag selbst entsteht erst mit „Übernehmen“ dort, wie sonst auch.

### G212: Fehler, Vorschlag oder Frage? (1.188.0)

- Der Hinweis steht als Zeile mit drei Knöpfen über dem Beitrag, in der Vorschau fürs Berichte-Repo und auch im Anfängermodus. **Kein eigenes Fenster**, denn mit der Taste F8 bist du beim Kopieren gerade in Discord, und es nähme dir den Fokus.
- Er kommt nur, solange du nicht gewählt hast, danach in diesem Fall nie wieder. Bei falschen Texten und Abstürzen kommt er nicht, die sind immer ein Fehler.
- **„💡 Als Vorschlag“ bei einem Entwurf** lässt den Status „Entwurf“: „so gewollt“ hieße, der Fall sei schon gemeldet. Nach dem Vorschlag fragt das Werkzeug wie bisher, ob der Entwurf ins Archiv soll. Ein gemeldeter Fall wird „so gewollt“ wie bei G207.
- MIDAS: Der Satz „Nur nicht eingebaut ist kein Fehler …“ steht jetzt in allen drei Anfragen, an die lokale KI, in den Karten und in der Gegenprüfung durch Claude.

### G213: Kommentare des Teams holen (1.189.0)

- Vierter Reiter **„Antworten“** in „🔄 Abgleichen“. Die Kommentare stehen schon in der öffentlichen Liste, die das Werkzeug ohnehin lädt (`notes` in `index.json`). **Es braucht keine Anmeldung und keine weitere Anfrage.** Neue erscheinen darum erst, wenn die Seite neu gebaut ist, nach ein paar Minuten.
- Draußen bleiben: der Bot, eigene, Kommentare von Leuten ohne Rechte und reine Zeilen für das Repo wie „Status: Fixed in Dev“ oder „Kind: Suggestion“. Was du schon von Hand hineinkopiert hast, kommt nicht noch einmal.
- **Eigene** erkennt das Werkzeug an deinem Namen bei GitHub von der letzten Anmeldung. Warst du nie angemeldet, steht das dabei.
- Der Status ändert sich nie von selbst. An Claude geht ein Kommentar erst mit „☁ Mit Claude prüfen“, dort wie bisher ausdrücklich als fremder Text und ohne Namen.
- Heute gibt es im Repo elf Kommentare, alle von dir. Mit fremden konnte ich es nur nachstellen.

### G209: Anheften verständlicher (1.190.0)

- „📌 Zum Anheften vorbereiten …“ öffnet ein kleines Fenster mit vier Schritten, das über dem Explorer stehen bleibt. Der Explorer geht erst mit „📂 Ordner zeigen“ auf.
- Das Werkzeug **liest nach**, ob die Kennung wirklich in der Verknüpfung steht, und schreibt das Ergebnis ohne Pfad ins Protokoll, dazu ob der Explorer aufging. Fehlt sie, steht es auch im Fenster.
- **Wahrscheinliche Ursache des falschen Zeichens mit behoben:** Wer statt der Verknüpfung das laufende Fenster anheftete, bekam das Zeichen von Python, denn das Fenster trug nur die Kennung. Jetzt trägt es auch Zeichen, Namen und Startbefehl (System.AppUserModel.Relaunch…).
- Nicht geprüft: das Anheften selbst. Das kann kein Test, darum bitte einmal mit gelöstem altem Zeichen probieren. Wird es wieder das von Python, brauche ich aus dem Debug-Verlauf die Zeilen mit „Anheften“.

### G214: Sprache erst nach einem Urteil (1.191.0)

- „Auf Deutsch noch Englisch“ ist in Sammelfällen nicht mehr vorgewählt und zeigt „noch nicht bestätigt“, bis ein Urteil dasteht („Urteil eintragen …“: „doch ein Fehler“ oder „kein Fehler“). Fehlende Texte, rohe Schlüssel und nicht definierte Namen bleiben vorgewählt.
- **Eine Folge:** Legst du trotzdem ohne Urteil einen Entwurf daraus an, gilt er als unbestätigt wie jeder andere Verdacht und lässt sich nicht aus Versehen melden.

### G215: R11 prüft Undine und Borg eigens (1.192.0)

- Jedes Kollektiv zählt jetzt für sich: Undine, Borg, Schwärme, Maschinenreiche. Gibt es nur Zweige für Schwärme und für Maschinen, meldet R11 „Undine und Borg gehen leer aus“, als Verdacht. Auch ein eigener Zweig nur für Undine zählt nur für sie.
- Gemessen an 287b59 (die Beta auf dem Rechner hier): **dieselben 6 Funde wie vorher**, keiner mehr und keiner weniger. An f97c0bb9 konnte ich es nicht messen. Die Prüfsteine laufen bei dir mit „Prüfsteine …“.

### G211: Sicherheit, jeder Weg hinaus (1.193.0)

| Weg | Was geht hinaus | Wie wird bereinigt |
|---|---|---|
| Bericht nach Discord (Zwischenablage) | Titel, Suchwörter, Nachrichten | Benutzer- und Rechnername fallen aus Pfaden heraus |
| Paket-Ordner und „Anhänge kopieren“ | Spielstände, Bilder, Logs, andere Dateien | Spielstände ohne Spielernamen, sonst gar nicht. Textdateien ohne Benutzernamen in Pfaden, danach sucht das Werkzeug noch einmal und warnt. **Bilder bleiben, wie sie sind, auch ihr Dateiname** |
| Nachmeldung, Nachtest: Text | der Text der Vorschau | wie beim Bericht |
| Nachmeldung, Nachtest: Dateien | Bilder, Spielstände | seit G206 wie im Paket |
| Antwort an einen Entwickler, Vorschlag | der Text im Feld | wie beim Bericht. **Behoben:** Der Titel eines Vorschlags ging unbereinigt mit |
| Bericht und Kommentar im Berichte-Repo | die Vorschau, wörtlich | wie beim Bericht, dazu keine Zeile, auf die das Repo hören würde, und niemand wird mit @ benachrichtigt |
| Status ins Berichte-Repo (neu) | nur „Status: …“ aus einer festen Liste | nichts Eigenes darin |
| Bilder über `gh` | angehakte Bilder | neutrale Namen (`picture_1.png`). **Der Inhalt und versteckte Angaben im Bild bleiben**, darum der Hinweis zum Ansehen |
| Ordner fürs Berichte-Repo | was du dort in den Browser ziehst | Spielstände bereinigt als `.zip`. Was sich nicht bereinigen lässt, liegt beim Bericht mit dem Hinweis auf die Seite im Ordner, bei Nachmeldungen gar nicht |
| Anfrage an Claude | Beschreibung, Fundstellen, Analyse. Lesen darf es Mod, Spiel, Fallordner, Testmod und Protokoll | **Behoben:** Entpackte Spielstände enthielten die Namen aller Mitspieler. Pfade mit deinem Benutzernamen bleiben, Claude braucht sie zum Lesen |
| Anfrage an Gemini | dieselben Angaben | Benutzername fällt aus Pfaden heraus |
| Prompt für eine KI im Browser | der Prompt | wie beim Bericht |
| Prompt für Claude Code zum Einfügen | der Prompt als Datei und in der Zwischenablage | **nichts**, er braucht die Pfade. Nur für dein eigenes Claude gedacht |
| Problem mit A.R.G.U.S. melden | die Vorschau | Schlüssel, Namen, Pfade und Adressen fallen heraus |
| Zellen und Zeilen aus Tabellen kopieren | was du markierst | **nichts**, der Text ist für dich |

**Behoben**

- **Claude las die Namen der Mitspieler** aus dem entpackten Spielstand. Jetzt steht dort „Player 1“ und so weiter. Sieht die Liste anders aus als erwartet, wird der Spielstand für Claude gar nicht entpackt.
- **Ein Spielstand in einer `.zip`** wäre mit Namen in Paket und Ordner gelandet. Jetzt bleibt sie da, und das Fenster nennt sie.
- Der Titel eines Vorschlags, siehe Tabelle.
- Ein eigens gebauter Spielstand hätte das Bereinigen sehr lange aufhalten können.
- Verknüpfung und Fenster nehmen das Startprogramm nur noch mit vollem Pfad.

**Das Neue in dieser Runde**

- **Fremder Text:** Kommentare des Teams sind auf 6000 Zeichen begrenzt, ohne Steuerzeichen, ändern nie einen Status und gehen erst mit „☁ Mit Claude prüfen“ an Claude, dort ausdrücklich als fremder Text und ohne Namen.
- **Status:** Hinaus geht nur ein Wort aus der festen Liste, nach einer Rückfrage mit allen Zeilen.
- **Nicht behoben, nur genannt:** Namen von Mitspielern in `error.log` und `game.log` sucht das Werkzeug nicht. Die Seite files.html im Berichte-Repo kann das. Siehe Frage 2.

### Testliste für Spock, das Wichtigste zuerst

1. **Weiterarbeiten (G208):** gemeldeten Fall öffnen, „💬 Entwickler …“, eine Nachricht einfügen, „☁ Mit Claude prüfen“. Sofort in „Meldungen“ einen anderen Fall öffnen, dort eine Nachricht eintragen und den Status setzen. Oben links steht „☁ Claude arbeitet, zum Fall“, ein Klick führt zurück. Am Ende stehen Erklärung und Antwort im ersten Fall, und im zweiten fehlt nichts.
2. **Status ins Repo (G210):** „🔄 Abgleichen“, „Anderer Status“, zwei oder drei Zeilen markieren, „🌐 Meinen ins Repo geben …“. Das Fenster zeigt alle Zeilen, erst „🌐 3 Kommentare öffentlich schreiben“ schickt sie ab. Die drei Zeilen vom letzten Mal holt der Haken „Schon entschiedene zeigen“ zurück.
3. **Am Fall (G210):** Danach in einem gemeldeten Fall den Status ändern. Neben „✓ Im Forum und im Repo“ erscheint „🌐 Status auch ins Repo geben …“.
4. **Anheften (G209):** „⚙ Einstellungen“, „Aussehen“, „📌 Zum Anheften vorbereiten …“ und die vier Schritte im Fenster befolgen. Das Zeichen muss nach dem Schließen des Werkzeugs bleiben.
5. **Kein Fehler, ein Vorschlag (G207):** in „💬 Entwickler …“ den Text „This is a suggestion, not a bug“ eintragen, bei „Das ist:“ „Kein Fehler, ein Vorschlag“ wählen, „💡 Als Vorschlag weiterführen“. Der Fall steht auf „so gewollt“, nach „Angekreuztes übernehmen“ ist der Vorschlag offen. In „Meldungen“ steht „→ Vorschlag“.
6. **Spielstand an einer Nachmeldung (G206):** „➕ Nachmeldung …“, „💾 Spielstand …“, „📎 Anhänge kopieren“, in Discord in einen eigenen Entwurf einfügen, nicht absenden. In der Datei steht im Block `player` nur „Player 1“ und so weiter.
7. **Antworten (G213):** Lass jemanden aus dem Team einen Kommentar unter einen deiner Berichte schreiben, warte ein paar Minuten, dann „🔄 Abgleichen“, Reiter „Antworten“, „💬 In den Verlauf legen“.
8. **Fehler oder Frage? (G212):** in einem Entwurf als Problem „Not implemented“ eintragen. Über dem Beitrag erscheinen drei Knöpfe, „Als Frage“ setzt „Question: “ vor den Titel.
9. **MIDAS (G214, G215):** „💡 Sammelfälle vorschlagen …“: „ist auf Deutsch noch Englisch“ hat keinen Haken. „Prüfsteine …“ muss wieder 4 von 4, 6 von 6, 7 von 7 und 2 von 2 zeigen.

### Nicht geprüft

- Das Anheften selbst und das Aussehen der neuen Fenster auf einem echten Bildschirm.
- Ein Lauf mit dem echten Claude neben der übrigen Arbeit, ein echter Kommentar bei GitHub und ein Kommentar von jemand anderem.
- Alle Messungen an der Mod stammen von 287b59, nicht von f97c0bb9.
- Ein Testlauf auf GitHub (Pull Request 240, Python 3.13) blieb einmal in den Tests für MIDAS stehen, bis GitHub ihn nach 40 Minuten abbrach. Danach lief er durch. Die Ursache ist nicht gefunden. Hängt wieder ein Test mit Fenster, endet der Lauf jetzt nach 5 Minuten und zeigt, wo.

### Fragen an Spock

1. Bilder behalten im Paket für Discord und an Nachmeldungen ihren Dateinamen, und der kann etwas Privates verraten. Sollen sie dort auch neutral heißen wie im Berichte-Repo?
2. Soll das Werkzeug Namen von Mitspielern auch in `error.log` und `game.log` suchen und ersetzen, bevor sie ins Paket kommen? Die Namen kennt es aus dem Spielstand am Fall.

