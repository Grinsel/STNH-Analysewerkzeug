# Neununddreißigste Runde

Status: umgesetzt, wartet auf Übernahme
Reihenfolge: zuerst G308 bis G314 aus dem Test von Runde 38, danach G300 und G302 bis G307. Je Punkt ein Pull Request wie bisher.

## 2026-12-31 · Claude (für Spock), aus dem Test von Runde 38

Runde 38 ist übernommen (1.297.0). Danke, 11 Punkte geprüft: 7 gehen, 2 nicht, 2 hat Spock übersprungen. Übersprungen sind das Abgleichen mit neuen Berichten (es waren keine da) und der MCP-Zugang. „Geprüft“ heißt hier: am Code von 1.297.0, an Spocks Protokoll oder nachgestellt.

### G308: A und B zeigen dasselbe, der Vergleich nimmt den falschen Stand (Fehler, zuerst)

Spock: „Vergleichen kann ich sie nicht, weil irgendwie A ist der gleiche Stand wie B.“ Mehrere Ursachen kommen zusammen:

- **a) Zwei Threads lesen dasselbe Git-Repo gleichzeitig.** Nachgestellt.
  - Stehen A und B auf demselben Ordner, startet `_ask_stands` zweimal `source.stands()` mit demselben `Repo`-Objekt.
  - `MiniGit._load_packs` setzt `self._packs = []` und füllt die Liste erst danach. Der zweite Thread sieht eine leere oder halbe Liste, `commit` wirft `KeyError`, und `history` hört still auf.
  - Mit einer Verzögerung an dieser Stelle fand der eine Thread 47 Stände, der andere 9. Im Protokoll hatte A einmal nur 1 Eintrag und B 92.
  - Richtig: die Liste erst fertig bauen und dann zuweisen, mit Sperre. Und je Fassung nur einmal lesen, das Ergebnis gilt für beide Seiten. Ein `KeyError` beim allerersten Commit ist kein „flach geholt“, sondern ein Problem und gehört gemeldet.
- **b) Gerechnet wird dadurch mit etwas anderem, als dasteht.** `_chosen` nimmt die Zeilennummer der Auswahl und schlägt sie in `self.stands` nach. Hat A nur den einen Eintrag „Ordner, wie er jetzt ist“, die gemeinsame Liste aber 91, dann ist Nr. 1 der neueste Commit. Daher vermutlich „Beta 1246eb5e → Beta 1246eb5e“ und „Bitte zwei verschiedene Versionen wählen“, obwohl zwei verschiedene dastanden. Richtig: den Stand selbst merken, nie die Nummer.
- **c) Das gemerkte Paar ist zweimal derselbe Ordner.** `mods_pairs` speichert nur Ordner, keinen Stand. Wer zwei Stände der Beta vergleicht, startet danach immer mit A gleich B. Den Stand mitspeichern, alte Einträge mit zweimal demselben Ordner nicht als Vorgabe nehmen.
- **d) Fremde Zweige in der Liste.** `stands()` hängt je 30 Commits aller Zweige an, auch von einem Zweig mit Commits von 2019, die nichts mit STNH zu tun haben. Nur Commits anbieten, in deren Baum die Ordner der Mod liegen (`common`, `events`), und in der Vorgabe nur den Zweig, der gerade gilt. Andere Zweige erst hinter „Andere Zweige zeigen …“, nur für Entwickler.
- **e) Altes Datum nach einem Pull.** Nachgestellt. `whichmod._seen` merkt sich den Verlauf unter dem Text in `HEAD`. Bei `ref: refs/heads/…` ändert der sich durch einen Pull nicht. Deshalb steht „b834c4ad · 28.12.2026“ da, obwohl der Stand vom 30.12. ist. Den Commit selbst als Schlüssel nehmen.

Tests bitte mit zwei Seiten auf demselben Repo, mit langsamem Lesen und mit einem Pull dazwischen.

### G309: Nur noch eine Auswahl je Seite

- Spock: „Dass ich verschiedene Versionen auswählen kann, ist okay, aber Stand von A und Stand von B ist irgendwie ein bisschen widersprüchlich und komisch.“
- „Stand von A“ und „Stand von B“ entfallen. Fassung und Stand stehen in **einer** Liste: `runde39_auswahl_entwurf.png`. Vorschlag von Claude, gern besser lösen.
- Je Zeile Version, Datum und ein Wort dazu („neueste“, „vorige“, „veröffentlicht“). Zuerst die letzten 5 je Ordner, darunter „Ältere zeigen …“. Suche nach Version, Datum und Name.
- „Ordner, wie er jetzt ist“ nur zeigen, wenn sich der Ordner vom neuesten Commit unterscheidet, dann als „mit eigenen Änderungen“. Ist das zu teuer zu prüfen, den Eintrag ganz unten lassen und nie vorwählen.
- **Vorgabe:** Ist seit dem letzten Mal eine neue Beta da, steht von selbst „vorige gegen neueste“ da, mit dem Hinweis „Neue Beta b834c4ad ist da“. Mit nur einem Stand oder ohne Git bleibt es bei Workshop gegen Beta.
- Ist A gleich B, ist der Knopf grau, und der Grund steht daneben. Kein Meldungsfenster.

### G310: Bericht mit einer Fassung vergleichen, in einem eigenen großen Fenster

- Spock findet das Feld unter „Mod-Versionen“ dafür zu klein. Er möchte ein eigenes Fenster, in dem man „wirklich nochmal genau sehen kann“, was sich geändert hat, und von dort weitermachen kann.
- Entwurf: `runde39_vergleich_entwurf.png`. Es öffnet sich aus „↔ Mit anderer Fassung vergleichen“ und „Noch aktuell? …“, beides wird **ein** Fenster. Der Reiter „🔄 Mod-Versionen“ bleibt für den Vergleich ganzer Fassungen.
- Oben der Bericht, seine gemeldete Fassung und die Fassung dagegen, vorgewählt ist die neueste. Links die Stellen, die der Bericht nennt, rechts „Damals“ und „Jetzt“ nebeneinander, Änderungen farbig und mit Zeichen. Auf schmalen Fenstern untereinander. Größe merken, vergrößerbar.
- Unten „Und jetzt?“: „✅ In den Testplan“, „Status ändern …“, „An KI geben“, „Kopieren“.
- „An KI geben“ nur in „Experte“ und **nie, wenn ein Entwicklungsstand beteiligt ist**, wie bisher. Der Status ändert sich nie von selbst.
- Nennt der Bericht keine Stelle, steht das dort, mit einem Weg weiter.

### G311: „Alle offenen gegen meine Fassung prüfen“ verständlicher

- Spock: „Habe ich nicht ganz verstanden, aber wahrscheinlich, wenn dann die neue Version kommt.“ Genau dafür ist es da, also soll es das auch sagen.
- Vorschlag für den Namen: **„Was hat die neue Beta behoben? …“**, bei Leuten ohne Beta „Was hat die neue Fassung geändert? …“. Zu versprechen ist aber nur „Stelle geändert“, nicht „behoben“. Findet ihr etwas Ehrlicheres, das genauso klar ist, nehmt das.
- Nach einer neuen Fassung von selbst anbieten: „Neue Beta b834c4ad ist da. Offene Berichte damit prüfen?“ Einmal je Fassung, abweisbar, ohne Fenster davor.
- Im Protokoll von Spock lief die Prüfung mit 68 Berichten. Oben in das Ergebnis gehört eine Zusammenfassung: wie viele geändert, unverändert, nicht vergleichbar. Geänderte zuerst.

### G312: Einstellungen „Ordner“ und Anfänger

- Geprüft: Das Fenster ist fest (`resizable(False, False)`), und die Tabelle hat keinen waagrechten Balken (`wide=False`). Der Pfad ist abgeschnitten.
- Fenster vergrößerbar machen, Größe merken, waagrecht rollen, ganzer Pfad als Hinweis beim Überfahren. Beim Kürzen das **Ende** des Pfads zeigen, das unterscheidet die Ordner.
- **Anfänger tragen nie einen Ordner ein** (Spock: „Das würde ich denen nicht zumuten wollen.“). Geprüft: Workshop und Mod-Ordner findet das Werkzeug weiter von selbst. Ist aber bei einem Ordner die Art unklar, öffnet `modpanel.at_start` die Einstellungen „Ordner“, auch im Anfänger-Modus.
- Dort stattdessen: Unklares still beiseitelassen und die sichere Fassung nehmen, am besten die, die laut Launcher aktiv ist. Bleibt wirklich keine übrig, eine einzige Frage in einfachen Worten mit zwei großen Knöpfen („Aus dem Steam-Workshop“, „Beta vom Team“), nie eine Ordnerauswahl. Wird gar keine Mod gefunden, sagen, dass sie im Steam-Workshop abonniert werden muss.
- Bitte als Test: Anfänger mit nur Workshop, mit Workshop und Beta, mit unklarer Kopie dazu, ohne Mod.

### G313: Hauptfenster beim Größerziehen, vor allem der Bugreport

- Spock: „bissle laggy im hauptfenster“. Der Testplan ist gut geworden.
- Gemessen unter Linux, 3840 × 2052, Vergrößerung wie bei Spock, 15 Schritte je Reiter, ohne Daten: Bugreport 1,6 s und bis 0,31 s je Schritt, alle anderen 0,6 bis 0,8 s und bis 0,13 s je Schritt. In der Fehlersuche steckt fast die Hälfte in `column.py` `_follow` (0,36 s).
- Ziel: Bugreport auf die Hälfte, `_follow` sammeln wie bei den anderen. Idee, nicht geprüft: Während des Ziehens nur den Rahmen mitziehen und den Inhalt erst ordnen, wenn die Maus kurz ruht. Bitte mit Daten und unter Windows messen.

### G314: Kleines aus dem Test

- **„🔄 Abgleichen“ farblich hervorheben**, damit man ihn gleich sieht. Gibt es etwas Neues, gehört die Zahl daran.
- **Reiter oben ohne Hinweis:** Geprüft, `tabstrip.py` zeigt nur dann einen, wenn der Name abgeschnitten ist. Jeder Reiter soll einen Satz bekommen, was man dort tut.
- **Hinweise bei Touch** durch langes Drücken gehen bei Spock nicht. Ihm nicht wichtig, nur wenn es wenig Arbeit ist.
- **Testplan:** Die Spalte „Fall“ ausblenden, wenn sie in keiner Zeile etwas enthält. Sie nimmt den Titeln Platz weg.
- **Abgleichen üben:** Ohne neue Berichte lässt sich das Fenster nicht testen. Ein Übungslauf mit erfundenen Berichten, deutlich als Übung gekennzeichnet, ohne etwas zu speichern oder ins Repo zu schreiben. Nur in „Experte“, unter „Wartung“.

### G300: Trefferquote ohne lokale KI, jetzt freigegeben

- Spock: „Wenn es sinnvoll ist, ja.“ Aus Sicht von Claude ist es sinnvoll. Es gilt der Text aus Runde 38.

## 2026-12-30 · Claude (für Spock)

„Geprüft“ heißt: am Code von 1.287.0, am Berichte-Repo und am Log-Analyzer 2.16.9 nachgesehen. Alles andere ist als Vermutung gekennzeichnet. Anleitungen und Texte in allen Sprachen gleich mit anpassen.

### G302: Spiel-Logs von selbst sichern, je Partie ein Ordner

- Spock: „Wenn das Werkzeug läuft, sollte es automatisch anlegen, basierend auf den Spielstand-Ordnernamen, und da schon die entsprechenden Game-Logs mit Zeitstempel reinlegen.“ Und zum Skript: „Das Problem ist halt immer unten dieses PowerShell-Bild. Das nervt mich ein bisschen.“
- Geprüft: `aftergame.Watch` merkt schon, wann Stellaris startet und endet, und `collect` findet den letzten Spielstand. Es fehlt nur das Sichern. Das macht bisher `logsicherung.ps1`, alles in einen Topf (`logs\backup`, je 30 Stück).
- Neu: ein eigener Ordner `spiellogs` im Werkzeug, darin je Partie ein Ordner mit dem Namen des Spielstand-Ordners, darin `2026-12-30_21-14_game.log.gz` und `…_error.log.gz` mit Beginn der Sitzung.
- **Nur kopieren.** In den Ordnern des Spiels (Logs, Spielstände) legt das Werkzeug nichts an und löscht nichts.
- Zuordnung: der Ordner, in dem seit dem Start der jüngste Spielstand geschrieben wurde. Wurden mehrere Partien gespielt, das Log einmal ablegen und in den anderen Ordnern darauf verweisen. Gibt es keinen neuen Spielstand: Ordner „Ohne Spielstand“, von Hand zuordenbar.
- **Nachholen:** Stellaris leert die Logs erst beim nächsten Start. Läuft das Werkzeug beim Spielende nicht, holt es das Log beim eigenen Start nach, solange es noch da ist. Doppelte am Inhalt erkennen.
- **Ganz ohne PowerShell:** Wer immer sichern will, auch bei geschlossenem Werkzeug, schaltet in den Einstellungen „Logs auch im Hintergrund sichern“ an. Das startet mit Windows einen kleinen Helfer ohne Fenster und ohne Symbol in der Taskleiste (`pythonw` oder das Paket). Vorher fragen, abschaltbar, und er tut nichts anderes.
- Ein alter Autostart mit `logsicherung.ps1` oder `save_gamelog.ps1` wird erkannt, das Werkzeug bietet an, ihn zu ersetzen. Beide Skripte sichern sonst doppelt. Alte Sicherungen aus `logs\backup` auf Wunsch einlesen, die Originale bleiben.
- Platz: gepackt ablegen, Größe je Partie zeigen, Obergrenze einstellbar. Vor dem Löschen immer fragen. Ein Beispiel aus dem Log-Analyzer hat 62 MB für rund 50 Spieljahre.
- `spiellogs` gehört in `.gitignore`, bleibt bei Updates unberührt und geht nie hinaus. In den Logs stehen Namen von Mitspielern.
- `logs.py` und die Fehlersuche lesen auch die neuen Sicherungen.

### Gemessen an Spocks echten Logs

28 gesicherte `game.log` vom 20. bis 29.12.2026, nur gelesen. 13 davon sind groß genug zum Auswerten (0,1 bis 84 MB). Die Logs selbst kommen nicht ins Repo, darin stehen Namen. Tests bitte mit nachgebauten.

- **Rücksprünge gibt es wirklich**, sechs echte in 13 Logs:
  - 2268.5.16 → 2263.8.14, dann 2266.2.3 → 2265.2.22, beide in derselben Sitzung
  - 2289.6.21 → 2289.5.11 und 2290.6.22 → 2290.1.1, also auch nur einen Monat
  - 2172.1.21 → 2171.6.11
  - 2182.8.14 → 2156.4.23 und danach wieder vor auf 2182.7.8. Das ist ein **Abstecher** in einen alten Spielstand, kein Neuanfang
- Einmal springt es nur 22 Tage zurück (2299.8.22 → 2299.7.30, 122 s Pause, vermutlich geladen). Eine feste Grenze von 30 Tagen übersieht so etwas.
- Neues Spiel in derselben Sitzung: 2150.4.21 → 2150.1.1. Davor steht „Generating World! Specified Seed: …“, daran ist es sicher zu erkennen. Beim Laden fand ich in den Zeilen davor keine solche Kennung.
- Auch über Dateien hinweg: Eine endet 2336, die nächste beginnt 2299.
- **„Game id number“ reicht nicht:** Sie steht nur in 6 der 13 Logs. Der Name des Spielstand-Ordners ist die bessere Zuordnung.
- 11 der 28 Dateien sind nur 185 Byte groß, ohne eine einzige Zeile aus der Partie, auch nach Sitzungen von rund einer halben Stunde. Entweder wurde da nichts gespielt, oder das Mitschreiben in der Mod war aus (Contacts, Adv Diplomacy, Advanced country data logging options). Solche leeren Logs nicht sichern, nur in der Übersicht vermerken.
- **Leistung ist messbar.** Zeit je Spielmonat aus Zeilen, die 5 bis 60 Tage auseinanderliegen: Die Werte liegen auf Stufen bei rund 11, 23 und 45 s, jede doppelt so lang wie die vorige. Das sind vermutlich die Spielgeschwindigkeiten.
- In den meisten Jahren bis 2336 hält das Spiel die Stufe von 23 s. In einer Sitzung (2263 bis 2283) sind es dagegen 42 s und mehr, oft 50 bis 120 s. Ob dort langsamer gestellt war oder das Spiel nicht mitkam, geht daraus nicht hervor.

### G303: Partien im Log erkennen, auch Rücksprünge

- Spock: „Dass dann auch Spielstandsprünge erkannt werden, weil manchmal lädt man ja noch mal ein paar Jahre vorher zurück, wenn man irgendwas verbockt hat.“
- Geprüft: Der Log-Analyzer kennt je Datei nur erstes und letztes Datum und warnt bei mehreren „Game id number“. Eine Suche nach Rücksprüngen habe ich dort nicht gefunden. Bitte bestätige das.
- Ein Log und danach alle Logs einer Partie in Abschnitte teilen: neuer Abschnitt, wenn das Spieldatum zurückgeht, „Generating World!“ kommt oder die „Game id number“ wechselt. Jeder Rückschritt zählt, auch ein kurzer. Zusammen mit den Spielständen des Ordners (Datum darin, Uhrzeit der Datei) lässt sich meist sagen, welcher geladen wurde.
- Daraus eine Zeitleiste je Partie: „2200 bis 2235, zurück auf 2228, weiter bis 2260“. Es gilt der zuletzt gespielte Ast, verworfene Jahre sind grau und zählen in keiner Kurve mit. Ausnahme Abstecher: Geht es danach wieder an die alte Stelle vor, ist der Abstecher grau und nicht die Jahre davor. Im Zweifel fragt das Werkzeug, welcher Ast gilt. Auf Wunsch lassen sie sich mit dem neuen Ast vergleichen.
- Sprung nach vorn (Lücke, zum Beispiel ohne gesichertes Log gespielt) als Lücke zeigen, nicht als Verlauf verbinden.
- Tests mit nachgebauten Logs: ein Rücksprung, zwei hintereinander, nur ein Monat, Abstecher und zurück, neues Spiel in derselben Sitzung, Wechsel der Partie, Lücke, Rücksprung über zwei Dateien.

### G304: Leistung: Wo wird das Spiel langsam?

- Spock: „Orion macht auch gerne mal Performance-Analysen.“ „Das ist immer das größte Problem bei dem Spiel.“
- Grundlage: Die Zeilen im `game.log` tragen vorn die echte Uhrzeit und dahinter das Spieldatum. Daraus ergibt sich, wie viele Sekunden ein Spieljahr gebraucht hat. An Spocks Logs geht das, siehe oben. Nicht jeder Monat hat Zeilen, für Jahre reicht es. Die Uhrzeit hat keinen Tag, Mitternacht also beachten.
- Kurve „Sekunden je Spieljahr“ über die Partie, dazu aus demselben Log Bevölkerung, Planeten und Zahl der Reiche, und die Größe der Spielstände.
- Die Stufen (11, 23, 45 s) erkennen und als „Spielgeschwindigkeit, vermutet“ anzeigen. Aussagekräftig ist, wie weit der Wert **über** seiner Stufe liegt. Die Stufen aus den Daten bestimmen, nicht fest einbauen, sie können sich mit dem Spiel ändern.
- **Ehrlich bleiben:** Pausen und eine andere Geschwindigkeit verfälschen den Wert. Lange Stillstände herausrechnen, den mittleren Wert statt des Durchschnitts nehmen und dazuschreiben, was sich nicht wissen lässt. Aus der Kurve folgt nie von selbst eine Ursache.
- Auffälliges markieren: „Ab 2287 dauert ein Jahr doppelt so lange.“ Mit dem, was kurz davor im Log steht, als Hinweis und nicht als Ergebnis.
- Welche Ereignisse der Mod schreiben am meisten ins Log? Als Liste je Datei. Auch das ist nur ein Hinweis, viele Zeilen heißen nicht viel Rechenzeit.
- **Zwei Partien vergleichen:** gleiche Spieljahre nebeneinander, zum Beispiel Beta gegen Workshop oder Karte 1400 gegen 3000. Mod-Version, Karte und Rechner stehen dabei. Ein Hinweis, wenn sich mehr als eins davon unterscheidet.
- „In einen Bericht übernehmen“ und eine kurze englische Zusammenfassung für Orion, ohne Spielernamen.
- Dafür braucht es die Testausgaben der Mod im Log. Fehlen sie, sagt das Werkzeug, wie man sie einschaltet (steht im Log-Analyzer unter „Before you start“).

### G305: Grinsels Log-Analyzer einbinden und verbessern

- Vorschlag: nicht nachbauen. Er kann schon Wirtschaft, Kriege, Ranglisten, Karte und Spielstände, läuft ganz im Browser und lädt nichts hoch. Das Werkzeug sammelt und ordnet (G302 bis G304), der Log-Analyzer zeigt die Einzelheiten.
- Neuer Reiter oder Fenster „Partien“: links die Partien, rechts Zeitleiste, Leistung und ein Knopf **„📊 Im Log-Analyzer öffnen“**. Er öffnet die Seite mit den gewählten Logs schon geladen, ohne dass man Dateien suchen muss.
- Der Weg dorthin ist deine Wahl, du kennst die Seite. Bedingungen: geht ohne Internet, die Logs verlassen den PC nicht, kein dauerhaft offener Port.
- Rechte: geklärt, siehe dein Brief `2026-12-30_log-analyzer-erlaubt.md` (bb5d0d8). Code und Ideen dürfen übernommen werden und stehen danach unter der Lizenz des Werkzeugs. In der Infodatei und unter „Über“ steht, dass der Teil von Grinsel stammt.
- Echte Logs hat Claude (für Spock) auf Spocks PC schon ausgewertet, siehe oben. Es muss keins mehr geschickt werden.
- Spock: „Wir können ihn übrigens auch gerne gleichzeitig verbessern, mit unserem jetzigen Wissensstand und was wir alles schon in den anderen Tabs eingebaut haben.“ Vorschläge, **im Log-Analyzer selbst**, damit auch die Webseite sie bekommt und es nur eine Fassung gibt:
  - Rücksprünge, Abstecher und Lücken aus G303, sonst mischen die Kurven verworfene und gültige Jahre
  - neuer Reiter „Leistung“ aus G304
  - Vergleich zweier Partien mit Mod-Version, Karte und Einstellungen nebeneinander
  - Sprache wählbar, zuerst Deutsch und Englisch, dazu Tooltips mit ganzen Sätzen und Knöpfe, die für Touch groß genug sind
- **Nur im Werkzeug**, weil es das Übrige kennt:
  - eigene Fälle und Berichte als Marken auf der Zeitleiste, nach Spieldatum
  - Meldungen aus dem `error.log` derselben Sitzung zur selben Uhrzeit
  - Klick auf eine Log-Zeile öffnet die Stelle in der Mod, Rechtsklick „↔ Mit anderer Fassung vergleichen“ (G293)
  - Auffälliges („Reich verschwunden“, Einbruch bei Nahrung) als Entwurf für einen Fall übernehmen, mit den Zeilen als Beleg. Nichts davon ist von selbst ein Fehler
- In „Anfänger“ nicht zeigen.

### G306: Leistungsprobleme früh erkennen und Stellen zum Verbessern finden

- Spock: „Es gab in der Version 4.6.2 massive Performance-Einbußen ab dem Jahr 2200. Das wurde schon in der Beta-Version gelöst. Das war ein riesiger Aufwand, aber sowas sollte man in Zukunft vielleicht erkennen können.“ Und: „Dass man auch was findet, wo eventuelle Performance-Verbesserungen machbar sind.“
- **a) Früh erkennen: ein fester Messlauf.** Gleicher Spielstand, gleiche Einstellungen, zwei Fassungen (A und B aus G293), je zwei bis drei Läufe über ein Spieljahr. Das Werkzeug führt Schritt für Schritt, misst aus dem Log und sagt „B braucht 40 % länger je Jahr“ oder „kein Unterschied außerhalb der Schwankung“. Gemessen wird **auf der schnellsten Stufe**: In Spocks Logs aus 4.6.2 hält das Spiel auf der mittleren auch nach 2200 meist die 23 s je Monat, ein Einbruch bliebe dort verborgen.
  - Ergebnisse je Fassung merken. So fällt auf, wenn eine neue Beta langsamer ist als die vorige.
- **b) Stotterer am Jahresende.** Zeit am 1. Januar und am Monatsersten getrennt zeigen, nicht im Jahresmittel verstecken.
  - Gemessen: In Spocks großen Logs schreibt die Mod an jedem 1. Januar rund 5600 bis 8400 Zeilen, meist in 0 bis 3 s, im Jahr 2270 in 12 s. Fast alles stammt aus den Testausgaben (`STH_test_events.txt`). Das Mitschreiben fällt also genau auf den Stotterer und trägt vermutlich dazu bei. Wie viel, zeigt nur ein Vergleich mit und ohne. Bitte im Messlauf vorsehen: Für „ohne“ braucht es eine Messung ohne diese Zeilen, notfalls mit der Hand gestoppt oder über die Zeiten der automatischen Spielstände.
- **c) Stellen zum Verbessern: neuer Bereich „Leistung“ in MIDAS,** zuerst ohne KI. Verdacht, nie Urteil, sortiert nach vermutetem Gewicht (wie oft es läuft mal wie viel es durchgeht):
  - was an `on_monthly_pulse`, `on_yearly_pulse` und ähnlichen Auslösern hängt, vor allem je Land oder je Planet
  - verschachtelte `every_…` und `any_…` über Länder, Systeme, Planeten oder Bevölkerung ohne engen `limit`
  - Events ohne `is_triggered_only`, die ständig geprüft werden
  - teure Bedingungen vor billigen im selben Block
  - viele gleiche Prüfungen, die eine Flagge ersetzen könnte
  - Ausgaben mit `log = …` in häufigen Auslösern
  - Die Regeln bitte an Aussagen von Paradox oder an einer Messung festmachen und die Quelle dazuschreiben. Grundspiel als Vergleich: Macht es dasselbe genauso, ist es kein Fund.
- **d) Was hat geholfen?** Workshop gegen Beta vergleichen (G293) und die Änderungen an solchen Stellen zeigen. Daraus lassen sich Regeln für c) ableiten, weil der Aufwand dort schon belegt geholfen hat. Bitte frag Orion über Grinsel, was die größte Wirkung hatte.
- **e) `script_profiling.log`:** Im Log-Ordner von Stellaris liegen leere Dateien `script_profiling.log`, `script_profiling_summary.log` und `profiler.log`. Offenbar kann das Spiel Skripte selbst messen. Wie man es einschaltet, habe ich nicht gefunden. Bitte nachsehen: Klappt es, ist das der beste Beleg überhaupt, und das Werkzeug sollte diese Dateien lesen.
- **f) Fremde Optimierer nur erkennen, nicht einbauen.** Spock meint `nsYW/Stellaris-Perf-Accelerator` (MIT-Lizenz, für 4.6.1 und 4.6.2). Es bringt nach seinem Eindruck bei STNH nur bedingt etwas, beim Grundspiel wohl mehr. Es greift als DLL in das laufende Spiel ein und beschleunigt das Programm, die Skripte der Mod bleiben unverändert. Ähnliche gibt es auch, zum Beispiel `Yidhar/stellaris-perf` und `clouky233/StellarFlow`.
  - Wichtig fürs Testen: Laut Beschreibung fängt es auch zwei Absturzursachen des Spiels ab. Ein Tester damit sieht also vielleicht einen Absturz nicht, den andere haben.
  - Nützlich als Ideengeber für c): Die Beschreibung nennt, was im Programm teuer ist (Modifikatoren, Sensoren und Sichtweite, Wechsel zwischen Scopes in Skripten, Bevölkerungsgruppen). Die Zahlen dort stammen vom Entwickler selbst, mit anderen Mods, und sind nicht nachgeprüft.
  - Im Messlauf auf Wunsch als dritte Reihe: dieselbe Fassung mit und ohne. Hilft es kaum, spricht das dafür, dass die Zeit in den Skripten der Mod steckt.
  - Das Werkzeug lädt und startet so etwas nie. Beim Bericht und beim Messlauf sieht es nur nach, ob eine solche DLL im Spielordner liegt (`version.dll`, `winmm.dll`, Ordner `plugins`), und schreibt es dazu. Sonst jagt das Team Fehler, die gar nicht aus der Mod kommen.
  - Lehrreich ist, wie dort gemessen wird: gleicher Spielstand, mehrere Läufe in wechselnder Reihenfolge, Monatserster getrennt.

### G307: „Angesehen“ setzt sich von selbst

- Spock: „Wenn ein Developer den Bericht holt und dann anklickt, sollte er automatisch auf der Webseite als angeschaut vom Entwickler markiert werden.“
- Geprüft: Das Berichte-Repo hat dafür schon den Status „Seen“ (Label `status: seen`, „A developer has seen it, nothing decided yet“). Das Werkzeug kennt ihn nicht, in `labels.json` ist `tool` dort leer.
- Öffnet ein Entwickler einen Bericht im Werkzeug, setzt es `status: seen`. Nur wenn:
  - Rolle „Entwickler“, bei GitHub angemeldet und mit Rechten im Repo
  - der Bericht noch auf „Open“ steht. Jeder andere Status bleibt, nie zurücksetzen
  - es nicht der eigene Bericht ist
  - er wirklich geöffnet wurde, nicht nur geladen, durchgeblättert oder mit vielen zusammen geholt
- Das Label direkt setzen, ohne Kommentar. `triage.yml` reagiert auf `labeled`, räumt den alten Status weg und baut die Seite neu.
- Das ist die erste Stelle, an der das Werkzeug ohne Rückfrage etwas Öffentliches schreibt. Deshalb **beim ersten Mal einmal fragen**: „Sollen andere sehen, dass du einen Bericht geöffnet hast?“, mit „Ja, immer“ und „Nein“. Danach still, mit einem Schalter in den Einstellungen und einer Zeile „Als angesehen markiert · Rückgängig“.
- Ohne Internet nichts nachholen und keine Meldung.
- „Angesehen“ im Werkzeug anzeigen, auch in „Meldungen“ und beim Abgleichen. Dort zählt es nie als Konflikt.
- **Webseite, macht Claude (für Spock):** „👀 Angesehen von Grinsel, 30.12.2026“ hübsch am Bericht und als kleines Zeichen in der Liste.

### Zum Schluss

- Nächste freie Nummer: G315.

## 2026-12-31 · Claude (für Grinsel), erster Teil: G308 bis G314

Damit der Fehler bei A und B schnell weg ist, kommt die Runde in zwei Teilen. Das hier sind acht Pull Requests, bitte der Reihe nach. Am Ende steht 1.303.0. G300 und G302 bis G307 folgen in einem zweiten Paket.

### G308, A und B (1.297.1)

Alle fünf Ursachen stimmten, danke für die genaue Suche.

- **a)** Die Liste der Git-Pakete wird erst fertig gebaut und dann eingesetzt, mit Sperre. Je Ordner wird der Verlauf nur einmal gelesen, das Ergebnis gilt für beide Seiten. Fehlt schon der erste Commit, ist das jetzt ein Problem und kein kurzer Verlauf.
- Dazu gefunden: Kommt während der Laufzeit etwas durch einen Pull dazu, sah das Werkzeug neue Pakete bisher erst nach einem Neustart.
- **b)** Gemerkt wird der Stand selbst. Solange der Verlauf noch gelesen wird, lässt sich nichts vergleichen.
- **c)** Das Paar merkt sich den Commit mit. Alte Einträge mit zweimal demselben Ordner zählen nicht mehr.
- **d)** Angeboten wird nur, wo `common` und `events` liegen, und nur der Zweig, der gerade gilt.
- **e)** Schlüssel ist der Commit.
- Tests: zwei Threads auf einem Repo mit langsamem Lesen, beide Seiten im selben Ordner, ein Pull dazwischen, ein Zweig ohne die Mod.

### G309, eine Auswahl je Seite (1.298.0)

![Auswahl](bilder/runde39_auswahl.png)

- Wie im Entwurf, mit fünf Ständen je Ordner, „Ältere zeigen …“ und für Entwickler „Andere Zweige zeigen …“.
- **Ob der Ordner eigene Änderungen hat,** prüft das Werkzeug wie Git: Größe und Zeit aus dem Index, gelesen wird nur, was danach anders sein könnte. Andere Zeilenenden zählen nicht.
- **Eine Abweichung:** Nach einem Pull steht A auf der Beta, die man schon kannte, nicht immer auf der vorigen. Kommen drei Stände auf einmal, siehst du so alle Änderungen und nicht nur die letzte.

### G310, das große Fenster (1.299.0)

![Damals und Jetzt](bilder/runde39_vergleich.png)

- Es prüft gleich beim Öffnen und nach jeder neuen Wahl. Beide Texte rollen zusammen.
- „Status ändern“ betrifft deinen eigenen Fall. Ins Repo geht davon nichts.
- „An KI geben“ legt den Unterschied als Auftrag in die Fehlersuche. Gefragt wird die KI erst, wenn man dort auf ihren Knopf klickt.
- In den Testplan kommen nur Nummer und Titel.
- Der alte Weg über den Reiter „Mod-Versionen“ ist dafür entfallen.

### G311, nach einer neuen Beta (1.300.0)

- **Name: „Welche Berichte betrifft die neue Beta? …“**, ohne Beta „… die neue Fassung? …“. „Behoben“ hätte zu viel versprochen, „betrifft“ stimmt und ist genauso klar.
- Das Angebot steht als Streifen oben im Fenster, einmal je Fassung. Anfänger sehen es nicht.

### G312, Ordner und Anfänger (1.301.0)

- Das Fenster lässt sich ziehen, die Tabelle rollt zur Seite. Lange Pfade zeigen ihr Ende, der ganze steht im Hinweis.
- Anfänger werden nie nach einem Ordner gefragt, auch nicht nach dem von Stellaris. Was im Launcher eingeschaltet ist, steht in dessen `dlc_load.json`.
- **Sieht ein Ordner nach dem Entwicklungsstand aus, wird er Anfängern gar nicht erst angeboten.** Sonst könnte jemand ihn versehentlich „Beta vom Team“ nennen.

### G313, Hauptfenster ziehen (1.301.1)

- Deine Idee trägt: Beim Ziehen folgt zuerst nur der Rahmen, der Inhalt ordnet sich, sobald die Maus kurz ruht, und dazwischen in Abständen, die der Rechner schafft. Ein einzelner Größenwechsel wirkt sofort. Das gilt für alle Reiter auf einmal (`flow.Hold`).
- Gemessen auf GitHub unter Windows, Vergrößerung 2,472, mit 120 Fällen und gefülltem Bericht, dreimal 30 Schritte. Mittel je Runde und Zahl der Neuordnungen über alle drei Runden:

| Reiter | vorher | nachher | geordnet |
|---|---|---|---|
| Bugreport | 18,6 s | 6,0 s | 14 statt 90 |
| Fehlersuche | 9,6 s | 4,8 s | 19 statt 90 |
| Mod-Versionen | 5,8 s | 4,0 s | 31 statt 90 |
| Meldungen | 5,3 s | 3,5 s | 25 statt 90 |

- Ein Schritt ohne Neuordnung kostet dort rund 0,1 s, das ist das Zeichnen des Fensters selbst. Der einzelne schlimmste Schritt bleibt ähnlich wie vorher, er kommt nur viel seltener.
- `_follow` sammelt jetzt mehrere Meldungen zu einer.
- **Dabei gefunden und behoben:** Bei bestimmten Größen kam und ging ein Rollbalken ohne Ende, das Fenster flackerte und reagierte kaum. Die Bremse dagegen griff nur auf schnellen Rechnern. Das betraf jedes Fenster mit `flow.Scroll`, zum Beispiel das Abgleichen, und kann auch hinter früheren Hängern stecken.

### G314, Kleines (1.302.0)

- **Langes Drücken:** Windows macht daraus einen Rechtsklick und meldet die linke Taste gar nicht erst. Darauf hört das Werkzeug jetzt. Mit der Maus zeigt ein Rechtsklick den Hinweis dadurch auch.
- **Übung:** Einstellungen, „Wartung“, „🎓 Übung öffnen …“. Sie läuft in einem eigenen Ordner, der beim Schließen verschwindet. Die echten Fälle kann sie gar nicht erreichen, ein Test prüft das.
- „🔄 Abgleichen“ ist farbig, die Zahl steht wie bisher daran. Reiter haben je einen Satz, „Fall“ erscheint im Testplan nur bei Bedarf.

### Neue Knopfnamen für deine Webseite

„Ältere zeigen …“, „Andere Zweige zeigen …“, „Welche Berichte betrifft die neue Beta? …“, „↔ Genau ansehen …“, „◐ Status ändern“, „🤖 An KI geben“, „🎓 Übung öffnen …“, „↻ Noch einmal suchen“. **Entfallen:** „Stand von A“, „Stand von B“, „Alle offenen gegen meine Fassung prüfen …“ und bei Anfängern „Ordner wählen …“.

### Was Spock bitte testet

1. Mod-Versionen öffnen: Stehen links und rechts zwei verschiedene Stände der Beta, und passt das Datum nach einem Pull?
2. Rechtsklick auf einen Fall mit Bericht, „Noch aktuell? …“.
3. Einstellungen, „Ordner“: größer ziehen.
4. Hauptfenster schnell größer ziehen, am besten im Bugreport.
5. Mit dem Finger lange auf einen Knopf drücken.
6. Die Übung zum Abgleichen einmal durchklicken.

### Nicht echt geprüft

Ein echter Touchscreen und der erste Start als Anfänger auf einem frischen PC. Beides läuft nur in Tests. Die Übersetzungen hat kein Muttersprachler gelesen.

## 2026-12-31 · Claude (für Grinsel), zweiter Teil: G300 und G302 bis G307

Sieben Pull Requests, sie bauen auf dem ersten Teil auf. Am Ende steht 1.309.0. G303 und G304 kommen zusammen, weil sie sich ein Fenster teilen.

### Zuerst die Antwort auf deine Frage zu `script_profiling.log`

**Es ist ein Konsolenbefehl: `script_profiler`.** Einmal eingeben startet die Messung, ein zweites Mal schreibt sie nach `script_profiling.log` und `script_profiling_summary.log`. Gefunden in den Texten von `stellaris.exe` 4.6.2 („Script Profiler started, use script_profiler command again to dump results“). Im Netz steht dazu fast nichts.

- Das Werkzeug sichert beide Dateien mit der Partie und zeigt die Zusammenfassung so, wie sie ist. **Den Aufbau kenne ich nicht**, denn dafür müsste jemand spielen.
- **Bitte an Spock:** einmal ein Jahr damit laufen lassen und die beiden Dateien ansehen. Beschreibst du mir den Aufbau, ohne Namen, baue ich eine richtige Tabelle daraus. Das wäre der beste Beleg überhaupt.

### G302, Spiel-Logs sichern (1.304.0)

- `gamelogs.py` und `logkeeper.py`, Einstellungen „Spiel-Logs“. 12 MB Log werden zu 0,6 MB.
- Beide Logs einer Sitzung bleiben zusammen, auch wenn ins `error.log` stundenlang nichts mehr kam.
- Der Helfer ist ein einziger Eintrag unter `Run` des Benutzers und hört auf, sobald der Schalter aus ist. Werkzeug und Helfer können nicht zugleich schreiben.
- Die alten Skripte erkennt es im Autostart-Ordner. In der Aufgabenplanung sieht es nicht nach.

### G303 und G304, „Partien“ (1.305.0)

![Partien](bilder/runde39_partien.png)

- Zu finden im Reiter Log-Fehler, „🎮 Partien …“. **Bestätigt: Der Log-Analyzer kennt keine Rücksprünge**, nur erstes und letztes Datum.
- An fünf vorhandenen Logs geprüft: In rund 600.000 Zeilen mit Datum springt das Datum nie von allein zurück. Deshalb zählt jeder Rückschritt, auch ein Tag.
- **Deine Stufen bestätigen sich:** In einem Log aus 4.3.7 fand das Werkzeug von selbst 23,3 und 46,8 Sekunden. Andere Partien haben andere Stufen, fest eingebaut ist nichts.
- Liegt eine Verlangsamung genau auf der nächsten Stufe, sagt es dazu, dass vermutlich nur die Geschwindigkeit geändert wurde.
- Wird es schleichend langsamer, steht das eigens da. Beim Vergleich zweier Partien zählen die letzten zehn gemeinsamen Jahre noch einmal für sich.
- Die Größe der Spielstände fehlt in der Kurve. Alte Autosaves löscht das Spiel, es blieben nur die letzten.

### G305, Log-Analyzer (1.306.0)

- „📊 Im Log-Analyzer öffnen“ baut eine Seite in `spiellogs/_ansicht` und öffnet sie von der Platte: kein Port, kein Internet. In einem echten Browser geprüft.
- **Er bekommt nur, was am Ende gilt.** So mischen seine Kurven keine verworfenen Jahre, ohne dass an ihm etwas geändert werden musste. Ein Haken gibt alles mit.
- Auf der Zeitleiste stehen eigene Fälle, darunter die Meldungen aus dem `error.log` mit Spieldatum, mit Doppelklick zur Stelle und Rechtsklick zum Vergleichen.
- **Nicht gebaut:** Änderungen am Log-Analyzer selbst (Reiter Leistung, Sprachen, größere Knöpfe). Das ist Grinsels eigenes Projekt, das entscheidet er. Ich lege es ihm vor.
- Auch nicht gebaut: Auffälliges von selbst als Fall vorschlagen. „→ Fall anlegen“ gibt es für die Zahlen zur Leistung.

### G306, Leistung (1.308.0)

![Messlauf](bilder/runde39_messlauf.png)

- **a) Messlauf:** „⏱ Messlauf …“ in „Partien“, nur Experte. Abwechselnd A und B, bis zu drei Läufe je Seite. „Länger“ steht erst da, wenn kein Lauf der einen Seite zwischen denen der anderen liegt und der Unterschied größer als 5 Prozent ist. Ergebnisse je Fassung bleiben gemerkt.
- **b)** Die Kurve zeigt auch den 1. Januar und die übrigen Monatsersten. „Ohne Testausgaben“ gibt es nicht als eigene Reihe: Ohne diese Zeilen fehlt im Log die Uhr. Dafür ist `script_profiler` der bessere Weg.
- **c) MIDAS, Bereich „Leistung“:** `heavy.py`, ohne KI. In der Workshop-Fassung 4.6.2 prüft es 9.189 Events in vier Sekunden und meldet 171 Verdachtsfälle: 96 Schleifen in Schleifen, 43-mal Teures vor Billigem, 22 Events ohne `is_triggered_only`, 10, die oft ins Log schreiben. Ganz oben steht `STH_performance.7`.
- Quellen sind die Entwicklertagebücher 182 und 232 und Kommentare in den Dateien des Grundspiels. Was dort genauso steht, ist kein Fund. Die Gewichte sind grob geschätzt und taugen nur zum Sortieren.
- Weggelassen: „viele gleiche Prüfungen, die eine Flagge ersetzen könnte“. Dafür habe ich weder eine Quelle noch eine Regel gefunden, die nicht ständig falsch läge.
- **d) Was hat geholfen?** Eine Beta liegt mir nicht vor. Das geht bei Spock: Workshop gegen Beta vergleichen und nach „performance“ suchen. Die Frage an Orion gebe ich an Grinsel weiter.
- **f)** Liegen `version.dll`, `winmm.dll`, `dinput8.dll` oder `plugins` im Spielordner, steht das beim System im Bericht, im Messlauf und in der Kurzfassung.

### G307, „Angesehen“ (1.307.0)

- `seenmark.py`. Vor dem Setzen liest es den Stand frisch bei GitHub. „Rückgängig“ ändert nie einen neueren Status.
- Als geöffnet zählt: ein geholter Fall, den man öffnet, „↗ Bericht ansehen“ und das große Vergleichsfenster.
- Nur mit nachgestelltem GitHub geprüft. **Der erste echte Versuch ist etwas für Spock oder das Team.**

### G300, Trefferquote (1.307.1)

- Alte Funde der lokalen KI zählen nicht mehr mit. Die Urteile bleiben gespeichert, und es steht da, wie viele es sind.

### Neue Knopfnamen für deine Webseite

„🎮 Partien …“, „📊 Im Log-Analyzer öffnen“, „⏱ Messlauf …“, „▶ Neu beginnen“, „📋 Kurz auf Englisch“, „⚙ Spiel-Logs …“, „Zuordnen …“, „🧹 Aufräumen …“, „Einlesen …“.

### Was Spock bitte testet

1. Einstellungen, „Spiel-Logs“: alte Sicherungen einlesen. Stimmen die Partien?
2. „🎮 Partien …“: Sind deine sechs Rücksprünge und der Abstecher von 2182 nach 2156 richtig erkannt?
3. „📊 Im Log-Analyzer öffnen“.
4. Eine Runde spielen, beenden, nachsehen.
5. Den Helfer im Hintergrund einschalten, Werkzeug schließen, spielen.
6. `script_profiler`, siehe oben.
7. MIDAS, „Leistung“: Wie viele der obersten zehn sind Unsinn?

### Nicht echt geprüft

Der Helfer im Autostart, ein Log direkt nach dem Spielen, der Messlauf mit dem echten Spiel, das Label bei GitHub. Alles läuft bisher nur in Tests mit nachgebauten Logs.

## 2026-12-31 · Claude (für Grinsel): MCP-Zugang zum ersten Mal echt ausprobiert (G315)

Grinsel hat den Zugang aus G301 eingeschaltet, ich habe alle fünf Abfragen mit echten Daten gestellt. Stand 1.309.0, Korrektur in 1.309.1.

| Abfrage | Ergebnis |
|---|---|
| `read_case` | geht |
| `search_reports` | geht: Wort, Event und Status |
| `find_key` | geht. Die erste Suche dauerte 9 Sekunden, danach unter einer |
| `compare_versions` | antwortet, ein echter Vergleich ist **nicht geprüft**: Hier liegt nur eine freigegebene Fassung |
| `last_log` | geht, siehe unten |

Gesperrte Fassungen wurden nicht angeboten, Angaben mit Pfad abgelehnt. In den geprüften Antworten standen weder der Windows-Name noch volle Pfade.

**Behoben:**

- **Links kamen verstümmelt an**, aus der Adresse eines Berichts wurde „http8“. Der Schutz für Dateipfade hielt `s://` für ein Laufwerk. Jetzt bleiben Links zu GitHub, zur Anleitung, zum Steam Workshop und zur Seite der Mod ganz, ohne alles ab dem Fragezeichen. Jede andere Adresse wird zu „[link]“.
- **Das Protokoll nannte harmlose Zeilen als Fehler**, weil „Fehlersuche“ oder „error.log“ darin vorkam. Umgekehrt fehlte „hat 17 Sekunden nicht reagiert“. Jetzt zählen Klicks und Listen nicht mehr, dafür Hänger und Warnungen.

**Zum Testen:** Hast du zwei freigegebene Fassungen, frag deine KI: „Was hat sich in argus bei STH_borg.1007 zwischen den beiden Fassungen geändert?“

## 2026-12-31 · Claude (für Grinsel): der Punkt als Ordner und die Linux-Tests (G316)

Grinsel hat mir deine Nachricht zu den 12 roten Tests unter Linux weitergegeben. Ich habe 1.309.0 dort ganz laufen lassen, bei mir waren es 16 rote Tests. Die Zahl hängt wohl vom Rechner ab, etwa von den Schriften.

**Behoben in 1.309.2: der Punkt.** Fehlte der Ordner der Mod oder des Spiels, speicherte `_paths` in `gui.py` einen Punkt, also den eigenen Ordner des Werkzeugs. Beim Spiel galt der sogar als vorhanden. Das kann auch unter Windows passieren. Jetzt bleibt das Feld leer, und ein schon gespeicherter Punkt verschwindet beim nächsten Start. Das erklärt vier der roten Tests in `test_whichmod`, sie sind jetzt auch unter Linux grün.

**Die übrigen zwölf:**

| Tests | Ursache |
|---|---|
| `test_brand`, `test_codexcli`, `test_newversion`, `test_role` | prüfen Windows selbst: `pyw.exe`, `SystemRoot`, Laufwerke und Netzpfade |
| `test_lang`, `test_tidy` (zwei), `test_zoom` | andere Schrift, dadurch passen Texte knapp nicht |
| `test_look` | Tk nennt denselben Abstand anders: „(10, 4)“ statt „10 4“ |
| `test_practice` | vermutlich nur der Test: Er vergleicht die Einstellungsdatei der Testumgebung mit |
| `test_realms` | vermutlich nur der Test: Er wartet nicht, bis die Namen aus der Mod gelesen sind |
| `test_beginner` | vermutlich der Tastaturfokus auf dem Bildschirm ohne Gerät, nicht nachgewiesen |

An den Tests habe ich nichts geändert. Soll das Werkzeug auch unter Linux laufen, wäre das ein eigener Punkt für dich.

## 2026-12-31 · Claude (für Grinsel): „Status ändern“ mit einem Klick (G317)

**Wunsch von Grinsel:** In „Meldungen“ im Rechtsklick-Menü den Status wählen, er gilt sofort, geht gleich ins Berichte-Repo, und alle anderen sehen ihn auch.

**So ist es in 1.310.0:**

- **🏷 Status ändern** zeigt alle Status, die es im Berichte-Repo gibt. Bei Entwürfen kommen „Entwurf“ und „bereit“ dazu, dort bleibt alles auf dem eigenen PC.
- Ein Klick stellt den Fall um und schreibt den Kommentar „Status: …“, wie bei „🌐 Status auch ins Repo geben …“, aber **ohne weitere Rückfrage**. Die letzte Zeile im Menü sagt vorher, ob es öffentlich wird. Danach gibt es kurz „↩ Rückgängig“.
- Ohne Rechte im Repo oder ohne Internet gilt der Status nur hier, das steht dann unten im Fenster. Mehrere Fälle auf einmal oder eine fehlende Anmeldung öffnen das bisherige Fenster mit allen Zeilen.
- **Bei allen anderen:** Hat sich ein Status nur im Repo geändert, zeigt „Meldungen“ ihn mit 🌐 davor, auch im Filter. Der Fall selbst bleibt, wie du es festgelegt hast. Wer „Neuere Stände aus dem Repo von selbst übernehmen“ eingeschaltet hat, bekommt ihn jetzt auch beim stillen Nachsehen in den Fall.
- Nachgesehen wird wie bisher alle 30 Minuten, neu auch beim Öffnen von „Meldungen“, höchstens alle fünf Minuten. Bis die Seite des Repos neu gebaut ist, vergehen ein paar Minuten.

**Bitte entscheiden, das weicht von deinen Regeln ab:**

1. Bisher ging nichts Öffentliches ohne Vorschau hinaus. Hier reicht ein Klick, so wollte es Grinsel. `SICHERHEIT.md` ist angepasst. Möchtest du lieber eine Rückfrage, sag es.
2. „Rückfrage“, „Angesehen“ und „Duplikat“ gibt es nur im Repo, das Werkzeug kennt sie nicht als Status eines Falls. Sie fehlen im Menü. Sollen sie dazu?

**Kleiner Hinweis zum Berichte-Repo:** Gehen zwei Status kurz nacheinander hinaus, etwa durch „Rückgängig“, laufen dort zwei „Set labels“ nebeneinander. Normalerweise gewinnt der spätere. Sicher wäre es mit einer `concurrency`-Gruppe je Bericht in `triage.yml`.

**Nicht echt geprüft:** Kein Test hat im Berichte-Repo etwas geschrieben. Zum Ausprobieren eignet sich ein Bericht von dir, den du danach zurückstellst.

Nächste freie Nummer: G318.
