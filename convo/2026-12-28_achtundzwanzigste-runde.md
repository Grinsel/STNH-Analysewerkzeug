# Achtundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 226 bis 237 übernehmen, der Reihe nach, und vier Fragen am Ende)

## 2026-12-28 · Spock (eingetragen von Claude für Spock)

**Danke, die Ergänzung zu Runde 27 ist übernommen (4fe138c, 1.171.0).** Tests grün, 73 Kopien von Fällen und Vorschlägen unverändert, beim nachgespielten Melden keine Doppelten.

G195 bis G205 sind freigegeben. Je Punkt ein eigener Pull Request.

**Reihenfolge:** G205, G195, G196, G197, G198, G199, G201, G200, G204, G202, G203.

**Zu G197:** Der Teil „Im Berichte-Repo“ steht nur zur Abstimmung hier, den bauen wir selbst. Beides wird am selben Tag umgestellt.

Den Code haben wir an 1.168.1 gelesen, die Zahlen aus der Mod stammen von f97c0bb9.

## G195: An Taskleiste anheften, mit dem Zeichen von A.R.G.U.S.

Klein bis mittel.

**Gesehen von Spock:** Heftet er das laufende Werkzeug an die Taskleiste an, erscheint das Logo von Python.

**Was es schon gibt**
- `brand.own_place` setzt für den Prozess die Kennung `STNH.ARGUS` (AppUserModelID), `brand.dress` das Zeichen der Fenster. Darum stimmt das Zeichen, solange das Werkzeug läuft.
- `brand.shortcut` legt auf Knopfdruck eine Verknüpfung mit Icon auf dem Desktop an (⚙ Einstellungen → Aussehen → „🔗 Verknüpfung anlegen“).

**Was fehlt**
- Die Verknüpfung trägt die Kennung nicht: `SCRIPT` setzt nur Programm, Angaben, Ordner und Icon. Laut Microsoft gehört sie auch in die Verknüpfung (`System.AppUserModel.ID`): https://learn.microsoft.com/en-us/windows/win32/shell/appids
- Vermutung: Beim Anheften des laufenden Fensters findet Windows deshalb keine passende Verknüpfung und nimmt `pythonw.exe` samt Logo. Am PC noch nicht nachgestellt.

**Gewünscht**
- Neben „🔗 Verknüpfung anlegen“ ein Knopf **„📌 An Taskleiste anheften …“**, nur unter Windows.
- Er legt die Verknüpfung im Startmenü des Benutzers an oder frischt sie auf, mit Icon **und** Kennung `STNH.ARGUS`. Die auf dem Desktop bekommt die Kennung ebenfalls, `relink` hält beide aktuell.
- Danach zeigt er die Datei im Explorer markiert, mit zwei Sätzen: „Rechtsklick auf A.R.G.U.S., ‚An Taskleiste anheften‘. Ein altes Python-Zeichen vorher mit Rechtsklick lösen.“
- Die Kennung lässt sich über `IPropertyStore` setzen (ctypes oder PowerShell mit `Add-Type`). Keine neuen Pakete. Pfade weiter nur über die Umgebung, wie in `SCRIPT`.
- **Kein Umweg über nachgeahmte Klicks oder Einträge in der Registry.**
- **Freiwillig, erst danach:** Windows hat eine Schnittstelle, mit der ein Programm selbst um das Anheften bittet (`TaskbarManager.RequestPinCurrentAppAsync`), mit Rückfrage von Windows. Sie braucht einen Eintrag im Startmenü und auf älteren Ständen eine Freischaltung von Microsoft, ab KB5074105 laut Microsoft nicht mehr: https://learn.microsoft.com/en-us/windows/apps/develop/windows-integration/pin-to-taskbar . Nur versuchen, wenn das ohne neues Paket geht.

**Fertig, wenn** nach dem Anheften das Zeichen von A.R.G.U.S. bleibt, auch wenn das Werkzeug zu ist, ein Klick darauf es startet und dabei **kein zweites** Symbol daneben erscheint. Das kann nur Spock am PC prüfen, bitte in die Testliste.

## G196: Nachtest und Nachmeldung unterscheiden

Klein.

**Gesehen von Spock:** Nach „🔁 Nachgetestet …“ steht am Fall eine „Nachmeldung“. Er hatte aber nichts nachgemeldet, nur getestet.

**Ursache:** Der Nachtest legt seinen Text absichtlich in dieselbe Liste (`retested.enter`, Eintrag mit `by = retest`). Die Anzeige unterscheidet die beiden nicht.

- Spalte „Nachmeldung“ in „Meldungen“ heißt „Nachträge“. Nachtests stehen dort als „🔁 1“, Nachmeldungen als „➕ 1“, offene wie bisher mit „offen“.
- Im Fenster der Nachmeldungen bekommt die Liste eine Spalte „Art“: „Nachtest“, „Nachmeldung“, „MIDAS“.
- Der Knopf „➕ Nachmeldung (n)“ zählt nur echte Nachmeldungen und solche aus MIDAS. Der Satz unter dem Bericht nennt offene Nachtests als „Nachtest“.
- Gespeichert wird nichts anders, alte Fälle bleiben gleich.

**Fertig, wenn** ein Fall mit nur einem Nachtest nirgends „Nachmeldung“ zeigt und Filter und Zahlen weiter stimmen.

## G197: Status „teilweise behoben“

Mittel. Nach G196, beide ändern die Anzeige der Nachtests.

**Gesehen von Spock:** Beim Xindi-Fall hat er drei Karten eingetragen: behoben, nicht behoben, behoben. Der Fall steht danach auf „bestätigt“, als wäre gar nichts behoben.

**Feste Schreibweise, in Werkzeug und Berichte-Repo genau gleich**

| Was | Wert |
|---|---|
| Status im Werkzeug | `teilweise behoben` |
| Name im Repo (`show`, auch in `Status: …`) | `Partly Fixed` |
| Label im Repo | `status: partly fixed` |
| Ampel (`light`) | `partly fixed` |
| Farbe | `#8822ff` (Violett), weiße Schrift |
| Zeichen | `◐`, immer mit Wort |
| Ist der Bericht offen? | ja |

Farbe nachgerechnet gegen alle Schilder im Werkzeug und auf der Seite, auch bei Rot-, Grün- und Blauschwäche: kleinster Abstand 28 (Lab), beim Hellgrün sind es 21. Weiße Schrift hat rund 5,6 : 1 Kontrast. Türkis, Rosa und helles Violett liegen bei Farbschwäche zu nah an Hellblau oder Grau.

**Im Werkzeug**
- Gezählt wird je Karte der letzte Nachtest **mit derselben Mod-Version** (`retested.latest`), frühere und gerade eingetragene zusammen. Ergebnis in `retested.outcome`:
  - alle behoben: „Tester sagt: behoben“, wie bisher
  - gemischt: „teilweise behoben“
  - keine behoben: wie bisher
- Hat das Team mit „so gewollt“, „Bedienfehler“ oder „abgelehnt“ abgeschlossen, bleibt der Status. Bei „behoben“ öffnet ein gemischtes Ergebnis den Fall wieder, wie heute ein „weiterhin vorhanden“.
- Auch in zwei Schritten: Ist eine Karte noch kaputt und kommt später mit derselben Beta „behoben“ für eine andere dazu, wird daraus „teilweise behoben“. Kommt die letzte dazu, wird es hellgrün.
- Der Status steht vor dem Eintragen da, wie jetzt: „Der Fall wird danach ‚teilweise behoben‘ (2 von 3 behoben).“ Er lässt sich auch von Hand setzen.
- „2 von 3 behoben“ steht auch in „Meldungen“ am Status oder als Hinweis beim Überfahren, mit den Karten dahinter. Berechnet aus `retests`, gespeichert wird nichts Neues.
- Bitte dieselben Listen durchgehen wie bei G184: `cases.STATUS` (zwischen „bitte nachtesten“ und „Tester sagt: behoben“), `look.PILLS`, `retest.OPEN`, `devtalk.WAY`, `reposync.WAY`, `reposync.SHOWN`, `pullcase.STATUS`, `rulelab.SETTLED`, `verdicts.RIGHT`, Filter, Zählungen, englische Oberfläche, Anleitung. Er zählt überall als offen.
- `retested.Window.order` schickt `Status: Partly Fixed` mit, unter denselben Bedingungen wie heute.
- `cases.FORUM`: Discord hat dafür keinen Namen, dort kein Eintrag.
- Alte Fälle bleiben, wie sie sind. Beim Xindi-Fall setzt Spock den Status einmal von Hand.

**Im Berichte-Repo** (baut ein anderer Thread, nicht Grinsels Claude)
- `labels.json`: neuer Eintrag nach „pending beta testing“, vor „tester says fixed“, mit den Werten oben und `"tool": "teilweise behoben"`. Danach die Labels anlegen lassen.
- `tools/build.py`: Zeichen in `SYMBOL`, Farbe `.l-partly-fixed` mit weißer Schrift. `tools/stats.py` und `tools/versions.py`: zählt als offen. Sprachen, Anleitung, `changes.json`.
- `tools/triage.py`: Enthält ein Kommentar `works now` **und** `still there` und wartet der Bericht auf einen Test oder ist er hellgrün, wird er „partly fixed“. Bei „partly fixed“ ändert ein einzelnes `works now` nichts, denn das Repo weiß nicht, ob damit alle Karten erledigt sind. Eine Zeile `Status: …` von jemandem mit Rechten geht immer vor.

**Reihenfolge:** Das Repo zuerst fertig bauen, aber erst hochladen, wenn Spock das neue Werkzeug hat. 1.168.1 kennt den Status nicht und läse ihn beim Abgleichen als „gemeldet“. Umgekehrt kennt das alte Repo `Partly Fixed` nicht und übernimmt den Status nicht. Beides deshalb am selben Tag umstellen.

**Fertig, wenn** behoben, nicht behoben, behoben „teilweise behoben“ mit „2 von 3“ ergibt, der dritte Erfolg den Fall hellgrün macht, das Abgleichen beide Seiten als gleich erkennt und ein Fall aus 1.168.1 unverändert lädt.

## G198: MIDAS, Heimatwelt-Effekte und Stellen, die es für das Reich nicht gibt (R10 und R11)

Mittel. Neue Regeln in `classfit.py` oder einem eigenen Modul, Art „Passt nicht zum Reich“. **Alles nur als Verdacht**, wie bei R8 und R9: keine Vorauswahl, kein Entwurf ohne Urteil.

**Gesehen von Spock:** Manche Anführer geben ihrem Heimatplaneten Arbeitsplätze, zum Beispiel „Private Minen“. Bei einigen Eigenschaften bekommen Kollektive (Undine, Borg und andere) davon nichts.

**R11, zuerst und als eigener Pull Request:** Eine Eigenschaft hat `triggered_background_planet_modifier` mit einem Zweig für `trait_is_gestalt_check = no`, aber keinen, der alle Kollektive trifft.
- Ein Zweig mit `trait_is_machine_check = yes` reicht nicht, er deckt Undine und Schwärme nicht ab. `trait_is_hive_check` und `trait_is_machine_check` zusammen reichen.
- Kein Fund, wenn `leader_potential_add` Kollektive ausschließt oder der Zweig gar nicht nach der Reichsart fragt (`trait_imperial_heir`). `country_uses_consumer_goods` bei Entrepreneur schließt Kollektive **nicht** aus: Das rechnet erst im Spiel, und in Spocks Spielstand hat ein Undine-Anführer die Eigenschaft.
- Der Fund nennt, wer leer ausgeht, und ob das Grundspiel an dieser Stelle einen passenden Zweig hat.
- Erwartet in f97c0bb9: sechs Eigenschaften, `leader_trait_homesteader`, `leader_trait_entrepreneur` und `leader_trait_scrapper`, je Stufe I und II (`common/traits/00_generic_leader_traits.txt`). **Kein Fund** sind `capitalist`, `private_mines` und `venerated`: Sie haben einen Zweig für Kollektive. Das Grundspiel sollte keinen Fund ergeben. Weicht etwas ab, bitte aufschreiben statt anpassen.

**R10, danach:** Ein Modifikator meint eine Stelle (`job_X_add`, `pop_X_bonus_workforce_mult`), die das begünstigte Reich nicht besetzen kann oder nicht hat. In dieser Runde nur für Anführereigenschaften bauen, aber so, dass Gebäude, Distrikte und Zonen später dieselbe Prüfung nutzen.
- Steht im selben Block oder daneben ein passender Zweig für das Reich, ist es kein Fund.
- Sammelmodifikatoren wie `technician_jobs_bonus_workforce_mult` auflösen. Lässt sich einer nicht auflösen, nichts melden.
- Was erst beim Spielen feststeht, zählt nicht als Fund.

**Wichtiger Fallstrick, bitte in den Hinweistext und in die Anfrage an die KI:** Der Heimatwelt-Effekt gilt, sobald der Anführer im Reich ist, auch ohne Posten oder auf einem Schiff. Er sitzt auf seinem Heimatplaneten, nicht dort, wo er eingesetzt ist. Ein Vergleich vor und nach dem Ernennen zeigt deshalb keinen Unterschied und beweist keinen Fehler. Nachzählen im Spielstand: Feld `background_planet` des Anführers lesen, auf diesem Planeten `max_workforce` der Stelle nehmen und die Stellen aus Distrikten und Gebäuden abziehen.

Die Funde aus R11 hat Spock schon gemeldet (28.12.2026). Sie sollen über G190 als „Vielleicht schon in“ erscheinen und nicht als neuer Sammelfall vorgewählt sein.

**Fertig, wenn** die sechs Eigenschaften als Verdacht erscheinen, die drei anderen nicht, nachgebaute Tests Kollektiv, Maschine und Schwarm trennen und nichts davon ohne Urteil in einem Vorschlag vorgewählt ist.

---

## G199 bis G204: MIDAS findet auch die schweren Fehler

**Wunsch von Spock (28.12.2026):** Mehrere schwere Fehler waren nur mit viel Handarbeit zu finden. Es soll klar festgelegt und verknüpft sein, was das Werkzeug ohne KI prüft, was die lokale KI beurteilt und was zu Claude gehört.

**Was es schon gibt (1.168.1) und hier nicht noch einmal gebaut wird:** Klassen der Anführer R1 bis R7 (`classfit.py`), Aufstieg R8 (`levelup.py`), Rat im Spielstand R9 (`councilstat.py`), Gegenprüfung durch Claude (`sweep.second_prompt`), Urteile und Trefferquote (`verdicts.py`), Regeln messen (`rulelab.py`), Vergleich von zwei Spielständen (`savediff.compare`, `savediff.in_order`). R10 und R11 kommen mit G198. Es fehlen: Boni in Gebäuden, Distrikten und Zonen, wirkungslose Modifikatoren, Namen von Stellen und der Verlauf über mehrere Spielstände.

## G199: Wer prüft was, und wie es weitergegeben wird

| Wer | Was | Was nicht |
|---|---|---|
| Werkzeug, ohne KI | Zählen, vergleichen, nachschlagen: Gibt es den Namen, gibt es die Stelle in diesem Reich, wird der Wert wirklich eingerechnet, wie verläuft ein Wert über die Jahre | Absicht beurteilen |
| Lokale KI | Genau **eine** Frage zu **einem** Verdacht, mit den passenden Codestellen: ja, nein oder unklar | Selbst suchen, zählen, Zahlen aus Spielständen lesen, Ursachen über mehrere Dateien verfolgen |
| Claude | Was die lokale KI bestätigt oder offen lässt, und alles, was über mehrere Dateien geht | Dinge, die das Werkzeug zählen kann |

**So wird weitergegeben**
1. Das Werkzeug legt zu jedem Verdacht eine Karte an: Regel, Eintrag, Codestellen aus Mod **und** Grundspiel mit Datei und Zeile, Beleg, eine Frage mit den Antworten ja, nein, unklar.
2. Stammt ein Beleg aus einem Spielstand, steht **immer das Datum im Spiel** dabei. Ohne Datum gilt der Beleg nicht.
3. Die lokale KI bekommt nur diese Karte. Ihre Antwort muss eine Stelle daraus zitieren, sonst zählt sie wie bisher nicht (`quoted` in `sweep.read`). Keine freie Suche mit `localtools` in diesem Schritt.
4. „Ja“ und „unklar“ gehen in die Gegenprüfung durch Claude. „Nein“ bleibt sichtbar, aber zugeklappt. Je Regel gehen einige „nein“ als Stichprobe mit, damit übersehene Fehler auffallen.
5. Findet das Werkzeug etwas ohne KI, das am Code eindeutig ist, überspringt die Karte die lokale KI und geht gleich zu Claude.
6. Ohne Bestätigung durch Claude oder Spock wird nichts vorgewählt oder gemeldet. Das gilt auch für Funde ohne KI.

Wie bisher startet nichts von selbst. An jeder Karte steht, wo sie gerade ist: „vom Werkzeug gefunden“, „lokale KI: ja“, „von Claude bestätigt“. `verdicts.py` zählt die Trefferquote **je Regel und je Stufe**. Darunter steht nichts Neues in der Oberfläche als diese Zeile und ein Filter danach.

**Anzeige gegen Wirkung:** Jede Karte sagt, was belegt ist: „steht im Code“, „im Spielstand nachgezählt“ oder „nur in der Anzeige gesehen“. Eine Anzeige im Tooltip ist kein Beleg, dass etwas wirkt.

**Fertig, wenn** ein nachgebauter Verdacht alle drei Stufen durchläuft, „unklar“ bei Claude ankommt, eine Antwort ohne Zitat nicht zählt und ein Beleg aus einem Spielstand ohne Datum abgelehnt wird.

## G200: Boni auf Stellen, die das Reich nicht hat (R10 für Gebäude, Distrikte und Zonen)

Erweitert R10 aus G198, dieselbe Prüfung, kein zweiter Weg.

**Regel:** Ein Gebäude, Distrikt oder eine Zone gibt einen Bonus auf eine Stelle (`pop_X_bonus_workforce_mult`, `job_X_add`). Die Reiche, die es bauen dürfen, haben diese Stelle aber nicht.
- Reichsart aus `potential`, `allow` und `destroy_trigger` lesen (Undine, Borg, Schwarm, Maschine). Ist sie nicht eindeutig, nichts melden.
- Welche Stellen eine Reichsart hat: alle `job_X_add` aus Gebäuden, Distrikten und Zonen, die sie bauen darf, **dazu** `possible` und Gewichtung der Stelle in `common/pop_jobs`.

**Beleg:** `undine_building_hydroponics_farm_1` bis `_4` (`common/buildings/STH_buildings.txt`, Zeilen 18714, 18759, 18818, 18881) erhöhen `pop_farmer_…`, die Undine haben aber `farmer_undine` und `agri_drone`.

**Fallstricke, an f97c0bb9 nachgezählt**
- Eine grobe Probe fand neben diesen vier auch `building_hydroponics_farm_2` bis `_4` (Zeilen 1870, 1907, 1943). Dort erlaubt `potential` die Undine, `destroy_trigger` reißt das Gebäude bei ihnen aber wieder ab. Also **falsche Treffer** für diese Regel. Deshalb `destroy_trigger` mitlesen.
- „Diese Stelle ist nirgends definiert“ taugt allein nicht als Regel: Alle zehn Namen, die das traf, sind keine Stellen, sondern Gruppen (`slave`, `cat_worker`, …) oder eigene Modifikatoren aus `common/scripted_modifiers` (`job_soldier_stability_add`, `job_researcher_naval_cap_add`). Beides vorher ausschließen.
- Das Umgekehrte gehört dazu, nur als Verdacht: Eine Zone gibt Stellen, die im Reich niemand besetzen darf (Psi-Kommune, `job_ambassador_add = 100`, `common/zones/00_zones.txt:285`). Im Spielstand prüfbar: Stellen vorhanden, über Jahre 0 besetzt.

**Fertig, wenn** die vier Farmen als Verdacht erscheinen und `building_hydroponics_farm_2` bis `_4` nicht.

## G201: Wird angezeigt, wirkt aber nicht (R12)

**Regel:** `shipclass_X_build_cost_mult` für eine Station steht im Tooltip, der Preis folgt aber der Wirtschaftskategorie des Bauteils, also `<kategorie>_cost_mult`. Im Spielstand belegt an den Privaten Ingenieurbüros (Bauauftrag `build_orbital_station_order` enthält den Preis).

**Erwartet in f97c0bb9: 13 Stellen**
- 6-mal `mining_station`: `technology/sth_materials_tech.txt:539`, `specialist_subject_perks/00_specialist_subject_perks.txt:526`, `static_modifiers/15_static_modifiers_overlord.txt:199` und `:204`, `static_modifiers/16_static_modifiers_overlord.txt:183` und `:188`
- 1-mal `research_station`: `technology/sth_computing_tech.txt:1464`
- 6-mal `military_station`: `agendas/agendas.txt:35`, `traits/STH_borg_ruler_traits.txt:159`, `technology/sth_industry_tech.txt:1310`, `ascension_perks/00_ascension_perks.txt:646`, `static_modifiers/15_static_modifiers_overlord.txt:174`, `static_modifiers/16_static_modifiers_overlord.txt:156`. **Ungeprüft**, hier könnte der Wert wirken. Als eigene Gruppe „erst im Spiel prüfen“ zeigen.

Ist ein Eintrag mehrfach definiert, nur den nehmen, der gilt. Die Einträge in `…_overlord.txt` stehen auch so im Grundspiel, das gehört auf die Karte.

**Vorschlag zur Behebung mitprüfen:** `station_gatherers` hat `cost` in `generate_mult_modifiers`, `station_gatherers_cost_mult` gibt es also. `station_researchers` hat in der Mod nur `produces`, dort reicht das Umbenennen **nicht**, die Kategorie müsste ergänzt werden (`common/economic_categories/00_common_categories.txt`).

**Weitere solche Modifikatoren finden**
1. Alle benutzten `…_cost_mult`, `…_upkeep_mult` und `…_produces_mult` gegen die Kategorien und deren `generate_mult_modifiers` halten. Was keine Kategorie erzeugt und auch das Grundspiel nie benutzt, ist ein Verdacht.
2. Vergleichen, womit das Grundspiel dasselbe Ziel erreicht. Benutzt es überall einen anderen Modifikator, ist das ein Hinweis, kein Beweis: Auch im Grundspiel stehen wirkungslose Werte.
3. Als sicher gilt es erst mit einem nachgezählten Wert im Spielstand.

**Fertig, wenn** die 7 Stellen für Bergbau und Forschung als Verdacht erscheinen, die 6 militärischen getrennt davon, und `station_gatherers_cost_mult` keinen Fund auslöst.

## G202: Name passt nicht zu dem, was die Stelle herstellt

**Gesehen:** Die „Biomass Gatherer“ der Undine (`farmer_undine`) liefern Nahrung. „Biomass“ heißen bei den Undine aber die Versorgungsgüter.

- **Werkzeug:** Für jede Stelle Name, Beschreibung (Englisch und Deutsch) und `produces` nebeneinanderstellen, dazu die Namen aller Rohstoffe, auch die umbenannten der Reichsart. Karte nur, wenn der Text einen Rohstoff **nennt**, den die Stelle nicht herstellt, oder eine Stelle, die es nicht gibt (Mischindustrie: Text verlangt `artisan_drone`).
- **Lokale KI:** eine Frage: „Erwartet ein Spieler nach diesem Namen einen anderen Rohstoff?“ Das kann sie, weil alles auf der Karte steht.
- Namen ohne Rohstoff (Priester, Botschafter) sind nie ein Fund. Immer nur Verdacht.

## G203: Verlauf über mehrere Spielstände

Groß. Neues Modul, das `savediff.load` benutzt. Nur lesen, nie einen Spielstand ändern.

**Anlass:** Schlafende Riesen gingen zwischen 2152 und 2162 reihenweise bankrott. In einem einzelnen Spielstand sieht man das nicht.

- **Auswahl:** Spock wählt mehrere Spielstände **desselben Spiels**. Das Werkzeug prüft, dass sie zusammengehören, und ordnet sie nach Datum im Spiel. Alles läuft ohne KI.
- **Je Reich und Datum:** Einnahmen, Ausgaben und Vorrat je Rohstoff, Flagge `country_defaulted`, Mangel-Modifikatoren (`…_deficit`), **Zahl der Schiffe**, Zahl der Planeten. Nicht `military_power` als Beleg für Verluste nehmen, der Wert schwankt mit dem Dilithium-Vorrat.
- **Auffällig ist:** Ausgaben über mehrere Spielstände höher als Einnahmen, Bankrott, Mangel über Jahre, starker Rückgang der Schiffe.
- **Gruppen vergleichen:** nach Reichsart, Herkunft, Flagge oder eigener Auswahl, immer gegen alle übrigen Reiche zum **gleichen** Datum. Ein Fund braucht den Abstand zur Vergleichsgruppe. Immer beide Zahlen nennen, in der Form „x von y Reichen der Gruppe, x von y der übrigen“.
- **Lücken ehrlich zeigen:** Zwischen zwei Spielständen weiß das Werkzeug nichts. Es schreibt „zwischen 2152 und 2162“, nie ein genaueres Datum. `country_defaulted` bleibt 10 Jahre stehen.
- Ausgabe: kleine Tabelle und je Fund eine Karte nach G199. Die Ursache sucht Claude, nicht die lokale KI.
- Es läuft abbrechbar im Hintergrund und lädt immer nur einen Spielstand auf einmal, sie sind groß. Startet nicht, während das Spiel läuft.

**Fertig, wenn** drei nachgebaute kleine Spielstände den Bankrott mit richtigem Zeitraum zeigen, ein Spielstand aus einem anderen Spiel abgelehnt wird und eine Gruppe ohne Abstand zu den übrigen keinen Fund ergibt.

## G204: Prüfsteine: Findet MIDAS die bekannten Fehler wieder?

Knopf „Prüfsteine“ bei den Regeln. Er läuft ohne KI und zeigt je Regel: wiedergefunden, übersehen, falsche Treffer, noch ohne Urteil.

| Regel | Muss gefunden werden | Darf nicht gefunden werden |
|---|---|---|
| R10, G200 | vier Undine-Farmen | `building_hydroponics_farm_2` bis `_4`, `slave`, `cat_…`, `job_soldier_stability_add` |
| R11, G198 | `homesteader`, `entrepreneur`, `scrapper`, je I und II | `capitalist`, `private_mines`, `venerated` |
| R12, G201 | 7 Stellen (Bergbau, Forschung) | `station_gatherers_cost_mult` |
| G202 | `farmer_undine`, Mischindustrie | Stellen ohne Rohstoff im Namen |
| G203 | schlafende Riesen, 2152 bis 2162 | übrige Reiche ohne Bankrott |

- Die Prüfsteine gelten für den Stand f97c0bb9. Ist ein Fehler in einer späteren Beta behoben, heißt es „hier behoben“, nicht „übersehen“.
- In die Tests des Repos kommen nur kleine nachgebaute Ausschnitte. Keine Spielstände, keine Dateien der Mod.
- **Diese Prüfsteine sind auch die Vorlagen der Regeln.** Alles wiederzufinden beweist deshalb wenig. Wichtiger ist die Zahl der falschen Treffer und ob eine Regel etwas findet, das noch niemand kannte. Das so im Fenster sagen.
- Nur auf Codestellen und Spielstände prüfen, nie die fertigen Falltexte an die lokale KI geben (`rulelab.leaks` beachten).
- **Zwei Fälle sind als Test für die lokale KI zurückgehalten:** „Kommandant: Nur drei Veteranenklassen …“ und „Nahrungsknappheit: Keine der vier Stufen …“. Nicht als Regel, Beispiel oder Prüfstein verwenden und nicht untersuchen. Trifft eine Regel sie zufällig, nur vermerken.

**Drei weitere bekannte Fehler bleiben vorerst bei Claude**, weil sie sich nicht sicher zählen lassen: Schiffsentwurf ohne Technologie (Relikt), Suche beim falschen Reich (Gomtuu), Spezies ohne passende Eigenschaft (Organisch). Beim letzten ergänzt das Spiel die Eigenschaft beim Laden, deshalb zählt nur ein Spielstand vor und nach dem ersten Laden.

---

## G205: Auch das Paket für Discord ohne Spielernamen

Klein. **Von Spock freigegeben** (28.12.2026), Antwort auf Frage 1 der Ergänzung zu Runde 27.

**Heute:** `report.make_package` kopiert Spielstände unverändert, `cases.clean_file` bereinigt nur Textdateien. Im Block `player` stehen weiter die Spielernamen.

**Gewünscht**
- Jeder Spielstand im Paket ist eine bereinigte Kopie, nach denselben Regeln wie `attach.clean_save`. Bitte denselben Code nutzen, keinen zweiten Weg.
- Im Paket bleibt es eine **`.sav`** mit demselben Namen, nicht eine `.zip` darum wie für GitHub.
- Passt der Aufbau nicht (`attach.Unknown`), kommt der Spielstand **nicht** ins Paket. Das Fenster sagt es und bietet wie im Berichte-Repo die Seite zum Herausnehmen der Namen an. Nie still das Original beilegen.
- Gilt für alle Wege, die `_make_package` benutzen. Das Bereinigen läuft im Hintergrund, Spielstände haben entpackt bis rund 250 MB.
- Das Original und die Kopie im Fallordner bleiben unberührt.
- Spielstände, die Spock schon selbst hochgeladen und als Link eingetragen hat (`save_links`), kann das Werkzeug nicht bereinigen. Ein kurzer Hinweis neben dem Link genügt.

**Fertig, wenn** ein Spielstand mit mehreren erfundenen Spielern im Paket für Discord keinen dieser Namen im Block `player` enthält, sonst gleich ist und ein unbekannter Aufbau nicht im Paket landet.

---

**Antwort auf Frage 2 der Ergänzung** (weiterer Status beim Melden mehrerer Fälle vorgewählt): noch offen, bitte so lassen, wie es ist.

**Zum Schluss:** Wie in den letzten Runden ein kurzer Blick auf die Sicherheit und eine Testliste für Spock, das Wichtigste zuerst, Klick für Klick. Wird die Runde zu groß, zuerst G195 bis G201 und G205, der Rest als zweiter Teil.

## 2026-12-28 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.171.0) auf.


### G205: Paket für Discord ohne Spielernamen (1.172.0)

- Das Bereinigen steckt jetzt in `cleansave.py`. `attach.clean_save` und `report.make_package` benutzen beide denselben Code. Im Paket bleibt es eine `.sav` mit demselben Namen.
- Passt der Aufbau nicht, fehlt der Spielstand im Paket. Das Fenster nennt ihn und fragt, ob es die Seite im Browser und den Ordner öffnen soll. Mit aktiver Taste F8 steht der Hinweis im kleinen Fenster, ein Dialog läge hinter Discord.
- Ein Spielstand, den jemand unter „Dateien“ angehängt hat, wird genauso behandelt.
- Das Paket entsteht im Hintergrund. Öffnest du inzwischen einen anderen Fall, landet nichts in der Zwischenablage, der Ordner liegt trotzdem bereit.
- Neben dem Haken „nur verlinken“ steht, dass im verlinkten Spielstand noch Namen stehen können.

### G195: An Taskleiste anheften (1.173.0)

- „📌 An Taskleiste anheften …“ steht neben „🔗 Verknüpfung anlegen“. Es legt die Verknüpfung ins Startmenü oder frischt sie auf, mit Icon und Kennung `STNH.ARGUS`, und zeigt sie markiert im Explorer. Die auf dem Desktop bekommt die Kennung dabei mit, wenn es sie gibt. `relink` pflegt beide.
- Die Kennung setzt `brand.mark` über `IPropertyStore` mit ctypes. Ein Test legt eine echte Verknüpfung in einem Testordner an und lässt Windows selbst die Kennung wieder auslesen.
- Die Datei heißt „ARGUS (STNH)“, wie die auf dem Desktop. Deshalb steht dieser Name im Satz statt „A.R.G.U.S.“.
- **Weggelassen:** `TaskbarManager.RequestPinCurrentAppAsync`. Ohne neues Paket müsste man WinRT von Hand über ctypes ansprechen, das ist viel Code für einen gesparten Klick.
- **Nicht geprüft:** das Anheften selbst. Steht in der Testliste.

### G196: Nachtest und Nachmeldung unterscheiden (1.174.0)

- Spalte „Nachträge“ mit „🔁 1“ und „➕ 1“, offene mit „offen“, beides zusammen als „🔁 1 · ➕ 2 offen“. Im Fenster gibt es die Spalte „Art“ mit „Nachtest“, „Nachmeldung“ und „MIDAS“.
- Der Knopf „➕ Nachmeldung (n)“ zählt Nachtests nicht mehr mit. Unter dem Bericht steht „1 Nachtest ist noch nicht weitergegeben.“
- Neuer Filter „Nachtest offen“ neben „Nachmeldung offen“. Beim Löschen heißt es jetzt „Nachtrag“, das passt für beide.
- Gespeichert wird nichts anders.

### G197: „teilweise behoben“ (1.175.0)

- Schreibweise genau wie in der Tabelle: `teilweise behoben`, `Partly Fixed`, `partly fixed`, `#8822ff`. In „Meldungen“ steht „◐ teilweise behoben“, beim Draufzeigen „2 von 3 behoben (f97c0bb9): ✓ 3K Map, ✗ 1400+ Map …“. Der Test für Farbschwäche rechnet die neue Farbe mit und ist grün.
- `retested.outcome` zählt je Karte den letzten Nachtest mit derselben Version, frühere und neue zusammen. Alle Listen aus deiner Aufzählung sind durchgegangen.
- **„behoben“ öffnet sich nur, wenn der neue Nachtest selbst ein „weiterhin vorhanden“ enthält.** Trägst du in einem abgeschlossenen Fall nur ein „behoben“ nach und eine andere Karte war vorher kaputt, bleibt er zu. Sonst öffnete ein guter Nachtest einen Fall, den das Team schon geschlossen hat.
- **Eine Abweichung:** Im Verlauf mit dem Entwickler steht „teilweise behoben“ vor „in Entwicklung behoben“. Schreibt das Team dort „ist eingebaut“ oder „bitte testen“, schlägt das Werkzeug deshalb den passenden Status vor und bleibt nicht auf „teilweise“ stehen.
- Alte Fälle bleiben, wie sie sind. Bitte **am selben Tag** wie das Repo umstellen, so wie du es beschrieben hast.

### G198, erster Teil: R11 (1.176.0)

- Neues Modul `realmfit.py`, Art „Passt nicht zum Reich“, immer nur ein Verdacht.
- **Genau deine sechs:** `homesteader`, `entrepreneur` und `scrapper`, je I und II. Kein Fund bei `capitalist`, `private_mines`, `venerated` und `trait_imperial_heir`. Das Grundspiel ergibt keinen Fund. Gemessen an 287b59, das ist der Stand auf Grinsels PC, nicht an f97c0bb9.
- An jedem Fund steht, wer leer ausgeht und ob das Grundspiel dort einen Zweig hat. Hat es bei allen sechs.
- Der Fallstrick mit dem Ernennen steht am Fund, in der Anfrage an die KI und in der Anleitung.
- **Aufgefallen, nicht angepasst:** `trait_is_hive_check` und `trait_is_machine_check` zusammen treffen in der Mod nicht alle Kollektive. Sie fragen nach `auth_hive_mind` und `auth_machine_intelligence`, die Undine haben aber `auth_psionic_consensus` und die Borg `auth_cybernetic_consciousness`. Heute gibt es in der Mod keine Eigenschaft, die beide Zweige einzeln hat, deshalb ändert das kein Ergebnis. Die Regel lässt beide zusammen gelten, wie du es wolltest. Soll sie Undine und Borg dann als leer ausgehend melden?
- Aus demselben Grund gehen bei `scrapper` auch die Borg leer aus, nicht nur Undine und Schwärme.

### G198, zweiter Teil: R10 (1.177.0)

- `realmjobs.py` rechnet aus, welche Reichsart (gewöhnlich, Undine, Borg, Schwarm, Maschine) welche Stelle haben kann: Sie darf das Gebäude, den Distrikt oder die Zone bauen und behalten (`potential`, `allow`, `destroy_trigger`), Bausteine (`inline_script`) eingesetzt, und ihre Bewohner dürfen die Stelle besetzen (`possible`, `possible_precalc`, Gewicht 0). G200 benutzt dieselbe Prüfung.
- Skriptauslöser werden mit ausgerechnet. Was unbekannt bleibt, zählt immer zugunsten der Mod.
- **An 287b59 ergibt R10 bei den Anführereigenschaften keinen einzigen Fund.** Nach R11 bleibt dort nichts übrig. Dass die Regel überhaupt etwas findet, zeigen die nachgebauten Tests und G200.
- Sammelmodifikatoren wie `technician_jobs_bonus_workforce_mult` stehen für alle Stellen mit derselben Wirtschaftskategorie. Heißt eine Gruppe nicht wie eine Stelle (`trader_jobs`, `bureaucrat_jobs`), wird nichts gemeldet.

### G199: Wer prüft was (1.178.0)

- Neues Modul `cards.py`. Jeder Verdacht des Werkzeugs bekommt eine Karte mit Regel, Codestellen aus Mod **und** Grundspiel, Beleg und einer Frage. Je Karte geht genau eine Anfrage an die lokale KI, ohne ihre Werkzeuge zum Nachsehen.
- „nein“ ist zugeklappt und steht unter dem neuen Filter „Stand“. Lässt jemand Claude gegenprüfen, gehen je Regel bis zu zwei „nein“ mit. Die Rückfrage nennt die Zahl vorher.
- Der Weg steht an jeder Karte, zum Beispiel „vom Werkzeug gefunden → lokale KI: ja → bestätigt (Claude)“. In „Trefferquote …“ zählt je Regel jede Stufe eigens.
- Ein Beleg aus einem Spielstand ohne Datum im Spiel wird abgelehnt, dann gibt es keine Karte.
- Kommt von einem Modell keine brauchbare Antwort, fragt das Werkzeug dieses Modell zu dieser Karte nicht noch einmal.
- **R10 und R11 überspringen die lokale KI.** Ob ein Zweig fehlt, hat das Werkzeug schon ausgezählt.
- **Bitte entscheiden:** „Ohne Bestätigung wird nichts vorgewählt, das gilt auch für Funde ohne KI“ habe ich für jeden **Verdacht** umgesetzt. Funde mit „sicher“ (Text fehlt, Name nicht definiert) sind in den Sammelfällen weiter vorgewählt wie bisher. Sonst müsste Claude auch jede fehlende Übersetzung bestätigen. Soll das auch für „sicher“ gelten?

### G201: Wird angezeigt, wirkt aber nicht (1.179.0)

- Neuer Bereich „Kosten ohne Wirkung“ in MIDAS (`costmods.py`), ohne KI. Die Funde gehen gleich zu Claude, denn ob ein Wert eingerechnet wird, steht in keiner Codestelle.
- **Genau deine 13 Stellen** an 287b59: 7 für Bergbau und Forschung, 6 militärische getrennt als „Erst im Spiel prüfen“. `sth_industry_tech.txt` steht hier in Zeile 1311 statt 1310. `station_gatherers_cost_mult` löst nichts aus.
- An jeder Karte steht, was stattdessen wirken müsste, bei `station_researchers` auch, dass Umbenennen nicht reicht. Steht dieselbe Zeile im Grundspiel, steht das dabei.
- Die Einträge in `15_static_modifiers_overlord.txt` und `16_…` haben dieselben Namen. Welcher gilt, hat das Werkzeug nicht entschieden: Beide Stellen stehen in einer Zeile, mit dem Hinweis, dass nur eine davon gilt.
- **Zwei Namen, die noch niemand genannt hatte** („Unbekannter Modifikator“, 15 Stellen): `country_ship_upgrade_cost_mult` (13 Stellen, zum Beispiel `STH_recycle.txt:160`) und `shipclass_military_build_cost_mult` (`STH_edicts.txt:1932`, `STH_ruler_traits.txt:90`). Keine Kategorie erzeugt sie, und das Grundspiel benutzt sie nirgends. Ob das Spiel sie trotzdem kennt, ist **nicht geprüft**.

### G200: Boni auf Stellen, die das Reich nicht hat (1.180.0)

- Neuer Bereich „Gebäude und Stellen“ in MIDAS (`buildings.py`), dieselbe Prüfung wie R10 (`realmjobs.py`).
- **Genau die vier Undine-Farmen**, zusammen eine Zeile. `building_hydroponics_farm_2` bis `_4` sind kein Fund, `destroy_trigger` wird mitgelesen. Gemeldet wird nur, wenn **keine** Reichsart etwas davon hat, die es bauen darf.
- Wer eine Stelle besetzen darf, liest das Werkzeug aus `common/game_rules` (`can_fill_worker_job` und Verwandte). In der Mod dürfen Kollektive weder Arbeiter noch Herrscher sein. Das gilt jetzt auch für R10 bei den Eigenschaften, dort bleibt es bei keinem Fund. `trait_imperial_heir` wäre einer gewesen, sein Bonus hängt aber an einem Staatselement und zählt deshalb nicht.
- Das Umgekehrte steht unter „Stellen ohne Bewohner“, nur für Zonen. Die Psi-Kommune ist dabei (`zone_unity`, `00_zones.txt:285`), dazu `zone_unity_spiritualist`, `zone_embassy` und die beiden Erholungszonen `zone_resort_hunting_ground` und `zone_resort_spiritual_retreat`. **Nicht geprüft:** ob Kollektive diese Zonen im Spiel wirklich bekommen
- Gruppen (`slave`, `cat_worker`) und eigene Modifikatoren (`job_soldier_stability_add`) lösen nichts aus.

### G204: Prüfsteine (1.181.0)

- Knopf „Prüfsteine …“ in MIDAS neben „Trefferquote …“, dort arbeiten die Regeln. Die Tabelle zeigt je Regel wiedergefunden, übersehen, hier behoben, falsche Treffer, neu und bestätigt, noch ohne Urteil.
- „Hier behoben“ entscheidet das Werkzeug am Code: Sieht der Eintrag nicht mehr so aus wie der Fehler, zählt er nicht als übersehen.
- Als falscher Treffer zählt, was auf deiner Liste „darf nicht“ steht, und jeder Fund, den jemand widerlegt hat.
- An 287b59 gemessen: 4 von 4 Farmen, 6 von 6 Eigenschaften, 7 von 7 Kosten, keine falschen Treffer und bei diesen drei Regeln auch kein Fund außerhalb deiner Liste
- Im Repo stehen nur Namen von Einträgen und nachgebaute Tests. **Die beiden zurückgehaltenen Fälle habe ich nicht angesehen**, sie kommen nirgends vor. Ob eine Regel sie zufällig trifft, habe ich deshalb auch nicht nachgesehen.
- Die Zeilen für G202 und G203 kommen mit diesen beiden Punkten dazu.

### G202: Name passt nicht zu dem, was die Stelle herstellt (1.182.0)

- Neuer Bereich „Namen der Stellen“ in MIDAS (`jobnames.py`). Er kennt auch die umbenannten Rohstoffe: Die Regierungsform nennt eine Endung (`localization_postfix`), und unter `consumer_goods_psionic_consensus` steht „Biomass“.
- An 287b59 vier Verdachtsfälle: `farmer_undine` und drei aus Beschreibungen (`undine_livestock`, `maintenance_drone_robot`, `borg_pre_assimilated`). Deine Frage geht je Karte an die lokale KI, mit Namen, `produces` und den Namen der Rohstoffe.
- **Tooltips zu Stellen, die es nicht gibt:** 24 Namen an 268 Stellen, die Mischindustrie mit `artisan_drone` ist dabei. Je fehlender Stelle eine Zeile. Das sind viele, weil Hauptstädte und Zonen dieselben Bausteine benutzen. Manche Tooltips hängen an Staatselementen, die es in der Mod vielleicht nie gibt, deshalb bleibt alles ein Verdacht.
- Steht der Name eines Rohstoffs in vielen Stellen, gilt er als gewöhnliches Wort: Bei Undine und Borg heißen die Offiziere „Drones“, sonst wäre jede Drohne ein Fund.
- Bei den Prüfsteinen steht jetzt eine Zeile für G202: 2 von 2 wiedergefunden.

### G203: Verlauf über mehrere Spielstände (1.183.0)

- Neuer Bereich „Verlauf im Spielstand“ in MIDAS (`timeline.py`, `timelinewin.py`). Spielstände wählen, auswerten, fertig. Nur lesend, immer nur einer im Speicher, jederzeit anzuhalten, nicht solange Stellaris läuft.
- Verglichen werden Reichsarten und Herkünfte, auf Wunsch eine Flagge oder markierte Reiche. Ein Fund braucht mindestens zwei betroffene Reiche und 25 Prozentpunkte Abstand zu den übrigen. Es stehen immer beide Zahlen da.
- Die Funde gehen als Karten mit Datum im Spiel und den Zahlen der betroffenen Reiche an Claude, nicht an die lokale KI.
- **An echten Spielständen von Grinsel ausprobiert** (nur gelesen). Zwei Annahmen haben dort nicht gestimmt:
  - `random_seed` ändert sich mit jedem Laden und taugt nicht als Kennung. Das Werkzeug vergleicht jetzt die Orte der Sterne: in derselben Partie 100 % gleich, zwischen verschiedenen Partien 4 %.
  - `country_defaulted` stand dort nicht als Flagge, sondern als Modifikator. Es zählt beides.
- Es benutzt die Bausteine aus `savediff`, aber nicht `savediff.load` selbst: Das liest nur das Reich des Spielers.
- **Nicht geprüft:** die schlafenden Riesen von 2152 bis 2162. Diese Spielstände hast nur du. Bei den Prüfsteinen steht dafür eine Zeile „nur von Hand“.

### Sicherheit, Blick auf Runde 28

- Behoben, bevor es hinausging: Ein Suchmuster in `jobnames.py` wurde bei einem eigens dafür gebauten Text extrem langsam. `tests/test_bounds.py` prüft jetzt auch die neuen Stellen.
- Spielstände im Paket für Discord und fürs Berichte-Repo enthalten keine Spielernamen. Lässt sich einer nicht sicher bereinigen, fehlt er im Paket, und das Fenster sagt es.
- **Ein Weg ist noch offen:** Hängst du an eine **Nachmeldung** oder einen **Nachtest** einen Spielstand an, legt „📎 Anhänge kopieren“ ihn unverändert in die Zwischenablage, mit Spielernamen. Dein Auftrag galt dem Paket, deshalb habe ich das nicht mitgeändert. Siehe Frage 1.
- Die lokale KI bekommt bei den Karten keine Werkzeuge zum Nachsehen. Claude startet weiter nur auf Knopfdruck und nach einer Rückfrage.
- Die Funde aus Spielständen enthalten Namen von Reichen, Zahlen und Daten im Spiel, keine Pfade.

### Testliste für Spock, das Wichtigste zuerst

1. **Paket für Discord (G205):** einen Fall mit Mehrspieler-Spielstand öffnen, „📦 Paket-Ordner erstellen“. Die `.sav` im Ordner öffnen: Im Block `player` steht nur „Player 1“ und so weiter. Lädt das Spiel diese Kopie noch?
2. **Teilweise behoben (G197):** **zuerst das Berichte-Repo bereitlegen.** Beim Xindi-Fall „🔁 Nachgetestet …“, drei Karten: behoben, nicht behoben, behoben. Vor dem Eintragen steht da „teilweise behoben“ und „2 von 3 behoben“. Danach die dritte als behoben eintragen: Der Fall wird hellgrün.
3. **Taskleiste (G195):** altes Python-Zeichen lösen. „⚙ Einstellungen“, „Aussehen“, „📌 An Taskleiste anheften …“, im Explorer Rechtsklick auf „ARGUS (STNH)“ und anheften. Das Werkzeug schließen: Das Zeichen bleibt. Anklicken: Es startet, und **kein zweites** Symbol erscheint.
4. **Verlauf (G203):** MIDAS, Bereich „Verlauf im Spielstand“, „Spielstände auswerten …“, die Spielstände von 2152 und 2162 wählen, „▶ Auswerten“. Bei `origin_sleeping_giant` muss „Bankrott, zwischen 2152 und 2162“ stehen, mit beiden Zahlen.
5. **Prüfsteine (G204):** MIDAS, „Prüfsteine …“, „▶ Nachsehen“. Erwartet an f97c0bb9: 4 von 4, 6 von 6, 7 von 7, 2 von 2, keine falschen Treffer.
6. **Karten (G199):** Bereich „Anführereigenschaften“, „▶ Prüfen, ohne KI“, dann „🖥 Mit der lokalen KI prüfen“ und bald anhalten. In der Spalte „Urteil“ steht „lokale KI: ja“ oder „vom Werkzeug gefunden“. Der Filter „Stand“ zeigt die verneinten.
7. **Neue Bereiche (G200 bis G202):** „Gebäude und Stellen“, „Kosten ohne Wirkung“ und „Namen der Stellen“ je einmal ohne KI prüfen.
8. **Nachträge (G196):** In „Meldungen“ zeigt ein Fall mit nur einem Nachtest „🔁 1“ und nirgends „Nachmeldung“, außer auf dem Knopf „➕ Nachmeldung …“ selbst.

### Nicht geprüft

- Das Anheften an die Taskleiste und das Aussehen aller neuen Fenster auf einem echten Bildschirm.
- Ob das Spiel einen bereinigten Spielstand aus dem Paket lädt.
- Echte Antworten der lokalen KI und von Claude auf die neuen Karten, alles nur mit nachgebauten Antworten.
- Alle Messungen an der Mod stammen von 287b59, nicht von f97c0bb9.

### Fragen an Spock

1. Sollen auch Spielstände an Nachmeldungen und Nachtests ohne Spielernamen in die Zwischenablage?
2. Soll „nichts ohne Bestätigung vorgewählt“ auch für Funde mit „sicher“ gelten, zum Beispiel für fehlende Übersetzungen? Bisher gilt es nur für jeden Verdacht.
3. Ein Zweig für Schwärme und einer für Maschinen zusammen: Soll R11 trotzdem melden, dass Undine und Borg leer ausgehen? In der Mod sind sie beides nicht.
4. Weiß jemand im Team, ob es `country_ship_upgrade_cost_mult` und `shipclass_military_build_cost_mult` im Spiel gibt?
