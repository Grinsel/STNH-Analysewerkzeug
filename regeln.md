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
- Lokalisierungsdateien: UTF-8 mit BOM, erste Zeile l_german: bzw. l_english:, Einträge mit einem Leerzeichen
  eingerückt:  SCHLÜSSEL:0 "Text"
- Vorschläge mit Effekten, Triggern oder Befehlen, die in den Belegen oder in Vanilla nicht vorkommen,
  als „ungeprüft“ kennzeichnen.

## Nur bei Textfehlern: immer mitprüfen, auch ohne Auftrag
- Mischt der Text Sprachen, z. B. Deutsch und Englisch? Die betroffenen Wörter nennen.
- Fehlt der Text nur auf Deutsch oder auch in anderen Sprachen? Nur Sprachen nennen, deren Datei nachgesehen wurde.
  Ist der Eintrag dort wortgleich mit dem englischen, gilt er als nicht übersetzt.
- Steht im Spiel ein roher Schlüssel oder ein automatisch gebildeter Name statt eines echten Textes?
- Passt der deutsche Text inhaltlich zum englischen, und ist er gutes Deutsch? Fehlt der englische Text, das zuerst melden.
- Fehlende oder falsche Texte mit Schlüssel und Datei nennen und eine Übersetzung vorschlagen. Befehle wie [..], $..$, £..£ und
  §-Farben bleiben dabei unverändert.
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
