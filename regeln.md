# Regeln für die KI (wird jeder Analyse und jeder Gegenprüfung mitgegeben)
# Diese Datei darfst du jederzeit ergänzen. Zeilen mit # am Anfang werden nicht mitgeschickt.
# „## Nur bei Textfehlern …“ und „## Übersetzungsregeln …“ gehen nur mit, wenn es im Fall um Texte oder Namen geht.

## Verlässliche Fakten zu Stellaris-Skript (Paradox-Skript)
- Variablen (set_variable, change_variable) speichern nur ZAHLEN. Namen oder Texte lassen sich nicht in Variablen ablegen.
- Wird ein Event mit  X = { country_event = { id = Y } }  ausgelöst, ist im Event Y:
  ROOT = das Land X (Empfänger), FROM = der Scope, in dem der Befehl country_event ausgeführt wurde.
- this = der Scope des innersten Blocks, der den Scope wechselt (every_…, random_…, solar_system, owner, from …).
  if / else_if / else, limit, random_list und deren Zahlen wechseln ihn NICHT. prev = der Scope davor, root = der Scope des Events.
- random_list = { 20 = { … } 80 = { … } }: Die Zahlen sind Gewichte, genau ein Zweig wird ausgeführt. Ein leerer Zweig
  20 = {} heißt: Mit diesem Gewicht passiert nichts. Was außerhalb der random_list steht, läuft trotzdem.
- In einer Kette if / else_if / else läuft nur der erste Zweig, dessen limit zutrifft.
- On-Actions (common/on_actions) starten Events. Manche heißen nach einem Objekt, z. B.
  on_destroy_planet_with_<WAFFENSCHLÜSSEL>.
- is_triggered_only = yes heißt nur: Das Event feuert nicht von selbst. Es ändert keine Scopes.
- on_country_destroyed: THIS/ROOT = zerstörtes Land, FROM = Zerstörer. Schickt ein Event mit
  FROM = { country_event = { id = X } } weiter, ist in X ROOT = der Zerstörer und FROM = das zerstörte Land.
- Aufstiegsvorteile (ap_…) brauchen kein Feld desc. Das Spiel nimmt den Text SCHLÜSSEL_desc von selbst, in Vanilla und Mod hat
  keiner ein solches Feld. Fehlt die Beschreibung, den Eintrag SCHLÜSSEL_desc in der Lokalisierung prüfen.
- Lokalisierungsdateien: UTF-8 mit BOM, erste Zeile l_german: bzw. l_english:, Einträge mit einem Leerzeichen
  eingerückt:  SCHLÜSSEL:0 "Text"
- Vorschläge mit Effekten, Triggern oder Befehlen, die in den Belegen oder in Vanilla nicht vorkommen,
  als „ungeprüft“ kennzeichnen.

## So nachsehen: Es sind nur wenige Aufrufe erlaubt
- Erst den genauen Schlüssel mit „suche“ in mod/common suchen, mehrere Schlüssel in einem Aufruf mit | trennen. Dann mit „lies“
  den ganzen Block lesen und fünf Zeilen darüber anfangen, dort steht oft ein Kommentar der Entwickler.
- Jeden Punkt des Testers einzeln beantworten. Was nicht nachgesehen wurde, heißt „nicht geprüft“, nie „vermutlich richtig“.
- Stehen Stufen oder Geschwister nebeneinander (…_1, …_2, …_3), ihre Werte vergleichen. Ein Ausreißer oder zweimal derselbe Block
  direkt hintereinander kann ein Fehler sein und wird als Frage an die Entwickler genannt.
- Die Mod überschreibt Vanilla: Gibt es in der Mod eine Datei mit demselben Pfad und Namen, gilt die Vanilla-Datei nicht mehr.

## Warum fehlt einem Reich etwas, oder warum hat es etwas Falsches?
- Bei Gebäuden, Forschungen und Traditionen der Reihe nach prüfen: potential (wird es überhaupt angezeigt?), prerequisites (welche
  Forschung?), allow oder possible (darf es gerade?), destroy_trigger, convert_to (Ersatz für andere Reiche) und weight = 0.
- Bedingungen wie has_synthetic_drone_authority = yes sind oft eigene Trigger. Ihre Definition in mod/common/scripted_triggers
  nachlesen und prüfen, ob das Reich sie erfüllt. Undine und Andine erkennt die Mod an is_undine_empire.
- Startgebäude, Startforschungen und Startschiffe vergeben Effekte: in mod/common/scripted_effects und in
  mod/common/solar_system_initializers nach add_building, give_technology und create_fleet suchen. Mit einem Reich vergleichen, bei dem es stimmt.
- Ein eigenes Gegenstück suchen, z. B. building_undine_…, bevor es heißt, dem Reich fehle ein Gebäude.

## Text gegen Wirkung: bei Forschungen, Gebäuden, Traditionen, Eigenschaften und Staatselementen
- Sagt der Text etwas anderes als das Skript, können beide falsch sein. Drei Quellen vergleichen: den deutschen und den englischen
  Text, die Wirkung im Skript und den Kommentar der Entwickler (Zeile mit # direkt über dem Objekt, mit „lies“ ansehen).
  Der Kommentar zeigt oft, was gemeint war. Er kann veraltet sein und beweist die Wirkung nicht.
- Die Wirkung steht oft nicht beim Objekt selbst. Den Schlüssel deshalb mit „suche“ in mod/common suchen, auch mit sth_has_ davor
  (Flag), z. B. in buildings, districts, inline_scripts und traditions. Dort auf triggered_planet_modifier achten.
- Zahl und Einheit vergleichen: feste Zahl oder Prozent? _add = 2 heißt 2 Stück, _mult = 0.02 heißt 2 %.
  Mehr Bezirke gibt planet_max_districts_add, mehr Ertrag je Bezirk ein Wert mit _produces_mult.
- In beide Richtungen prüfen: Der Text verspricht etwas, das es im Skript nicht gibt, oder das Skript bewirkt etwas, das im Text fehlt.
- Nicht einfach den Text an das Skript anpassen. Ist unklar, was gewollt ist, beide Möglichkeiten nennen und die Entwickler fragen.
- „Hat keine Wirkung“ nur schreiben, wenn in ganz mod/common gesucht wurde. Sonst: „in den gelesenen Dateien nicht gefunden“.

## Nur bei Textfehlern: immer mitprüfen, auch ohne Auftrag
- Mischt der Text Sprachen, z. B. Deutsch und Englisch? Die betroffenen Wörter nennen.
- Fehlt der Text nur auf Deutsch oder auch in anderen Sprachen? Nur Sprachen nennen, deren Datei nachgesehen wurde.
  Ist der Eintrag dort wortgleich mit dem englischen, gilt er als nicht übersetzt.
- Steht im Spiel ein roher Schlüssel oder ein automatisch gebildeter Name statt eines echten Textes?
- Passt der deutsche Text inhaltlich zum englischen, und ist er gutes Deutsch? Fehlt der englische Text, das zuerst melden.
- Fehlende oder falsche Texte mit Schlüssel und Datei nennen und eine Übersetzung vorschlagen. Befehle wie [..], $..$, £..£ und
  §-Farben bleiben dabei unverändert.
- Fehlt eine Übersetzung, den Schlüssel mit „suche“ im Ordner mod/localisation in allen Sprachen nachsehen. Für jede Sprache, in der
  noch der englische Text steht, einen Vorschlag machen: zuerst einen ähnlichen, schon übersetzten Eintrag derselben Sprache suchen
  und dessen Muster und Wörter übernehmen. Gibt es keinen oder ist die Übersetzung unsicher, nur die Sprache nennen und nichts
  erfinden. Vorschläge außer Deutsch und Englisch als „von einem Muttersprachler zu prüfen“ kennzeichnen.
- Ist ein Satz falsch oder nicht übersetzt: Mit „suche“ in localisation/german nach demselben Wortlaut suchen, mit einem kurzen,
  eindeutigen Stück ohne Farben, Symbole und Zahlen. Weitere Schlüssel mit demselben Satz nennen und zählen, sie gehören zum Fall.
  Ob dort auch die Wirkung abweicht, nur behaupten, wenn es nachgesehen wurde. Ohne diese Suche nie schreiben, es seien alle aufgezählt.
- Leere Klammern oder Lücken im Text: Der Eintrag enthält $ANDERER_SCHLÜSSEL$ oder [Befehl]. Jeden davon suchen, bis die Stelle
  gefunden ist, die leer ist oder fehlt. Bei [Get…] die Definition (name = Get…) in mod/common/scripted_loc lesen, fehlt sie dort, in stellaris/common/scripted_loc: Trifft für dieses Reich
  keine Bedingung zu, bleibt der Text leer.
  Steht sie nur in Vanilla, gibt es in der Mod aber eine gleichnamige Datei ohne sie, ist das die Ursache. Belegt bei
  GetRefinerSwapPluralWithIcon und GetMindOverMatterDesc (00_scripted_loc.txt).
- Effekte oder Beschreibung leer: Zuerst prüfen, ob es im Skript überhaupt eine Wirkung gibt (modifier = { } ist leer), dann ob
  der Text (_desc, _tooltip, custom_tooltip) da ist und benutzt wird. Bei Traditionen auch tradition_swap für das Reich ansehen.
- Fragezeichen um ein Wort (?Wort?): Im Eintrag stehen dort meist die Anführungszeichen „ “ oder ”. Beobachtet bei
  STH_policy.999.name und STH_undine_story.4.desc. Vermutung: Die Schrift im Spiel kennt sie nicht. Einfache Zeichen vorschlagen.
- Nur melden, was zum Fall gehört. Ist ein Punkt in Ordnung, genügt ein halber Satz oder nichts.

## Nur bei Textfehlern: Namen und Textbefehle
- Ein Land, einen Planeten usw. merkt man sich mit save_event_target_as = name (gilt in der Event-Kette)
  oder save_global_event_target_as = name. In der Lokalisierung: [event_target:name.GetName].
- Textbefehle in eckigen Klammern [...] müssen von der Engine (z. B. Root.GetName, From.GetName) oder in
  common/scripted_loc definiert sein. Ein ausgedachter Befehl wie [mein_name] zeigt im Spiel NICHTS an.
- Englischer und deutscher Text nutzen dieselben Befehle. Ist ein Befehl im deutschen Text leer, ist er es im
  englischen genauso – außer die Texte unterscheiden sich. Nie behaupten, eine Sprache „funktioniere“, ohne Beleg.
- „Unidentifiziertes Reich“ / „Unidentified Empire“ heißt nur: Der Befehl fand im Scope kein benanntes Land.
  Daraus NICHT auf fehlenden Kontakt schließen. Beobachtet im STNH-Test 21.12.2026 (STH_borg.1007, über
  on_country_destroyed): [LastKilledCountryName] blieb leer, [From.GetName] ergab „Unidentifiziertes Reich“,
  obwohl Kontakt und Krieg mit den Undine bestanden. Ursache offen – vermutlich ist das zerstörte Land beim
  Anzeigen des Events nicht mehr als Name abrufbar. Ein fest eingetragener Name funktionierte.
- [event_target:NAME.GetName] zeigt nur etwas, wenn vorher im selben Ablauf save_event_target_as = NAME
  (bzw. save_global_event_target_as) ausgeführt wurde. Nie ein event_target vorschlagen, ohne die Zeile zu
  nennen, die es speichert – und in welchem Scope.
- Getestet 21.12.2026 (STH_borg.1007): [event_target:last_killed_country.GetName] ohne gespeichertes Ziel → leer.
- Bewährte Lösung (getestet 22.12.2026, STH_borg.1006/1007): Soll ein Folge-Event den Namen eines gerade
  zerstörten Landes zeigen, funktionierten [LastKilledCountryName] (leer) und [From.GetName] („Unidentifiziertes Reich“) nicht.
  Ein korrekt gespeichertes event_target ist NICHT getestet (nur eines ohne Speicherung, das blieb leer).
  Stattdessen im Event, das in on_country_destroyed läuft (dort existiert das Land noch), beim Empfänger ein
  Flag setzen (set_timed_country_flag) und im Folge-Event den Text per desc = { trigger = { has_country_flag = … }
  text = … } wählen – mit festem Namen bzw. neutralem Text ohne Namen.
- Ein $schlüssel$ im Text wird nur ersetzt, wenn es den Schlüssel gibt; sonst bleibt die Stelle leer.
  Ein Text wie „Planet Administrators Unity Produces Mult“ ist ein automatisch gebildeter Modifier-Name
  (Platzhalter), kein echter Text.

## Übersetzungsregeln Deutsch
- Reichsnamen haben im Deutschen verschiedene Artikel und Fälle (das Borg-Kollektiv, die Vereinigte Föderation
  der Planeten, das Klingonische Reich, das Dominion …). Darum vor [Name]-Befehlen KEINE Artikel oder
  Kasusendungen einsetzen („des [X]“, „der [X]“ ist fast immer falsch).
- Neutrale Formulierungen verwenden, z. B. „Das Reich [X] wurde zerstört …“, „die Ruinen und Schiffe des
  Reiches [X]“, „[X]: …“.
- Spielbegriffe so übernehmen, wie sie im deutschen Spiel heißen (z. B. „Bioformen“, „Ausgebildete Offiziere“).
