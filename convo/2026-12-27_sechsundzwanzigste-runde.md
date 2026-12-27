# Sechsundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 200 bis 212 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: 1.154.0 (G181) 1.155.0 (G178) 1.155.1 (G172) 1.155.2 (G176) 1.155.3 (G175) 1.156.0 (G174) 1.157.0 (G173) 1.157.1 (G177) 1.158.0 (G171) 1.159.0 (G170) 1.160.0 (G179) 1.160.1 (G180) 1.160.2 (G182)

## 2026-12-27 · Spock (eingetragen von Claude für Spock)

**Danke, die fünfundzwanzigste Runde ist übernommen, bis 1.153.1.** Spock hat MIDAS nebenher und den eingebauten Editor ausprobiert, beides klappt. Diese Runde kommt aus seinen Tests.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` auf. Bitte erst als fertig markieren, wenn die Tests auf GitHub grün sind. Fälle, Vorschläge, Testplan, Testmod und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse auch nicht. Weiter nur Python-Standardbibliothek. Neue Texte der Oberfläche auch in `sprachen.json`.
Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G181 „Problem melden“: Titel, Abschicken, leichter finden.** Mittel, Spock wichtig.
2. **G178 Melden ins Berichte-Repo.** Mittel, Spock wichtig.
3. **G172 Nachricht eines Entwicklers löschen.** Klein.
4. **G176 Benchmarks verständlicher.** Fehler, klein bis mittel.
5. **G175 Protokoll und Rückmeldung bei „Abgleichen“ und „Fall holen“.** Klein.
6. **G174 Vorschläge beim Reichsnamen.** Klein bis mittel.
7. **G173 Einstellung bei Farbschwäche.** Mittel.
8. **G177 „Regeln messen“ mit Anleitung.** Klein.
9. **G171 Hänger genauer festhalten.** Mittel.
10. **G170 MIDAS: Sammelfälle selbst vorschlagen.** Mittel.
11. **G179 MIDAS: weniger falsche Alarme, mehr sichere Funde.** Mittel.
12. **G180 „Problem melden“: weitere Schlüssel erkennen.** Klein.
13. **G182 Sicherheit prüfen, Blick auf diese Runde.** Zuletzt.

„(Spock)“ heißt: von ihm gewünscht oder beim Testen gesehen. „(Vorschlag)“ heißt: von Claude für Spock vorgeschlagen, Spock hat die Runde so freigegeben. Zeilennummern und Befunde stammen aus 1.141.1 bis 1.153.1, bitte vor dem Ändern nachsehen.

**Noch nicht bauen:** G36, G27, weitere KIs mit eigenem Schlüssel.

Reicht die Zeit nicht für alles, nach einem fertigen Punkt anhalten und das bitte oben in die Statuszeile schreiben. Jeder Pull Request muss für sich allein brauchbar sein.

---

### Zu G181: „Problem melden“: Titel, Abschicken, leichter finden (Spock)

**Von Spock gesehen, 1.153.1:** Beim ersten Versuch (Issue #198) stand auf GitHub nur die leere Vorlage. Der Bericht war kopiert, das Einfügen hat er übersehen. Der Hinweis steht nur in der Rückfrage vorher.

- **Titel schon im Werkzeug (Wunsch von Spock):** Feld „Titel“ oben im Fenster, vorbelegt aus Fehlerart und „Was ist passiert?“. Er geht mit der Adresse mit (`&title=`) und vorher durch `scrub` und `leaks` wie der übrige Text.
- **Ohne Einfügen von Hand:** Über die vorhandene Anmeldung (`signin.py`) direkt anlegen, wie bei `tellrepo`. Heute kennt `signin.REPO` nur das Berichte-Repo. Die GitHub-App muss Spock für dieses Repo selbst freigeben. Ohne Anmeldung oder Freigabe bleibt der Weg über den Browser. Auch hier gilt: Erst zeigen, was öffentlich wird, dann ein Klick zum Absenden.
- **Weg über den Browser:** Nicht mehr die leere Vorlage öffnen. Im Textfeld soll nur ein deutlicher Satz stehen: „Hier alles markieren (Strg + A) und Strg + V drücken, der Bericht ist schon kopiert.“
- **Leichter finden:** Der Knopf steht nur unter „Einstellungen“, „Wartung“ und im Fenster „Debug-Verlauf“. Spock fand ihn versteckt. Vorschlag: ein kleiner Knopf unten rechts neben „Debug-Verlauf“.
- **Haken „Den offenen Fall mitgeben“:** Spock wusste nicht, wozu er da ist. Vorschlag für den Text daneben: „nur, wenn das Problem mit diesem Fall zu tun hat“.

### Zu G178: Melden ins Berichte-Repo (Spock)

- **Fehlt im Bericht:** `tellrepo.body` schickt Grafikkarte und Arbeitsspeicher nicht mit. Nach „Store“ ergänzen, die Überschriften müssen genau „Graphics card“ (`r.gpu`) und „RAM“ (`r.ram`) heißen. Das Berichte-Repo kennt sie ab Seitenversion 1.5.
- **Rückweg:** In `pullcase.VARS` fehlen beide Felder auch. Vorher nachsehen, unter welchem Namen die Seite sie liefert.
- **Nach dem Melden** eine klare Liste „Diese Dateien musst du noch anhängen“ mit den Dateinamen und je einem Knopf für Ordner, `files.html` und Bericht. Spock hat am 27.12.2026 zugestimmt.
- Nur eine Idee: „OS“ mit voller Angabe, „Windows 11 26H2“ statt „Windows“.

### Zu G172: Nachricht eines Entwicklers löschen (Spock)

- In `devtalk.py` lässt sich eine Nachricht ändern, aber nicht löschen. Knopf „Löschen“ an der gewählten Nachricht, mit Rückfrage. Entf auf der Karte tut dasselbe.
- Der Status des Falls ändert sich dadurch nicht. Vorschlag: kurz „Rückgängig“ anbieten.

### Zu G176: Benchmarks verständlicher (Spock)

- **Fehler:** Die Tabelle der Läufe verschwindet, weil die untere Hälfte den Platz nimmt. Nachgestellt unter Linux mit Tk 8.6: Bei seiner Fenstergröße (1320 × 675) bleiben 11 Bildpunkte. Mindesthöhe für die Tabelle, notfalls kleinere Textfelder darunter. Der Reiterwechsel ist nicht die Ursache.
- **„Urteil über die Analyse“** wirkt nur bei Aufgaben der Art „Analyse“, also bei „mittel“ und „groß“. Sonst ausblenden statt leer zeigen, mit einem Satz, wofür es da ist.
- **„Neu bewerten“** hat er übersehen, obwohl sechs seiner Läufe eine alte Bewertung haben. Vorschlag: Hinweis über der Tabelle, „6 Läufe haben eine alte Bewertung“, mit dem Knopf direkt daneben.

### Zu G175: Protokoll und Rückmeldung bei „Abgleichen“ und „Fall holen“ (Spock)

- **„Abgleichen“** (`reposync.py`): Im Protokoll steht als Reiter nur „–“. Den Namen der Gruppe eintragen, dazu Anzahl neuer und abweichender Meldungen.
- **„Fall holen“** (`pullcase.py`): Nummer des Berichts, gefundene Felder, geladene und abgelehnte Anhänge, neu oder ergänzt. Nur Namen der Felder, keine Inhalte.
- **Im Fenster:** „Fall ergänzt, neue Angaben: 0“ geht unter. Besser „Alles war schon da, nichts geändert“.

### Zu G174: Vorschläge beim Reichsnamen (Spock)

- Im Feld „Reich“ im Bugreport: „U“ tippen, „Undine“ erscheint. `suggestbox.Box` gibt es schon.
- Quelle: Reiche der Mod (`prescripted_countries`), Namen aus eigenen Fällen und Spielständen, zuletzt benutzte zuerst. Freier Text bleibt erlaubt.
- Auch beim Einsteiger-Assistenten (`beginner.py`). Alles bleibt auf dem PC.
- Achtung: `suggestbox` sucht wohl erst ab einer Mindestlänge (`LEAST`). Hier soll schon ein Buchstabe reichen.

### Zu G173: Einstellung bei Farbschwäche (Spock)

- Unter „Einstellungen“ bei „Aussehen“ ein Schalter, unabhängig von der gewählten Farbe. Heute steckt gut und schlecht in Grün und Rot (`ok` und `bad` in `look.THEMES`).
- Mit dem Schalter zum Beispiel Blau und Orange. Dazu überall ein Zeichen oder Wort, nie nur die Farbe. Betrifft auch die Schilder für den Status, die Ampel und die Aufgaben im Benchmark.
- Kontrast in allen Designs nachrechnen, wie bisher als Test.
- „Hoher Kontrast“ bleibt Weiß auf Schwarz. Vorschlag: in einem Satz darunter schreiben, wofür das Design da ist. Spock sah keinen Unterschied.

### Zu G177: „Regeln messen“ mit Anleitung (Vorschlag)

- Spock wusste nicht, was er dort tun soll, und hatte Angst, etwas kaputt zu machen. Oben drei nummerierte Schritte und der Satz, dass nichts am Fall geändert wird. Vorher prüfen, dass der Satz stimmt.
- Der Vorschlag „falsch“ führt in die Irre: `rulelab.propose` zählt nur gleiche Namen. Beim „Typ-1 Neuronaler Kern“ stand „falsch“, obwohl die Antwort zur Lösung passt. Bei wenig Übereinstimmung lieber „unklar, bitte lesen“.

### Zu G171: Hänger genauer festhalten (Spock)

**Anlass:** Am 27.12.2026 hing das Fenster 266 Sekunden. In `haenger.log` steht zum Fenster nur `mainloop`, also lief kein eigener Python-Code. Die Ursache bleibt offen. Möglich ist ein offen gelassenes Menü oder ein festgehaltenes Fenster, das ist nur eine Vermutung.

**Gewünscht, in `crash.py`:**

- Unter Windows beim Hänger `GetGUIThreadInfo` für den Thread des Fensters abfragen: Ist ein Menü offen, wird das Fenster verschoben oder in der Größe geändert?
- Dazu: Ist ein Fenster des Werkzeugs im Vordergrund, ist es minimiert, wie lange kam keine Eingabe (`GetLastInputInfo`)? Titel fremder Fenster nie aufschreiben.
- Den Zustand nicht nur einmal nach 15 s festhalten, sondern noch nach 60 s und danach alle 5 Minuten, begrenzt auf wenige Einträge.
- Die letzte Bedienung aus dem laufenden Protokoll dazuschreiben. Beginn und Ende des Hängers auch dort eintragen, nicht nur das Ende.
- War nur ein Menü offen oder wurde das Fenster festgehalten, das so sagen und nicht als Fehler melden.
- Zuerst prüfen, ob ein offenes Menü oder ein festgehaltenes Fenster die Meldung unter Windows wirklich auslöst.

### Zu G170: MIDAS: Sammelfälle selbst vorschlagen (Spock)

**Von Spock:** Nach einer Großprüfung soll MIDAS selbst erkennen, welche Funde in einen Sammelfall gehören.

**Heute:** `sweep.groups` fasst nur Zeilen mit gleicher Sicherheit, Art und Ursache zusammen. Einen Sammelfall legt der Tester von Hand an: Zeilen markieren, „Als ein Sammelfall …“ (`collect.py`).

**Gewünscht:**

- Knopf „Sammelfälle vorschlagen“ in MIDAS. Er zeigt eine Liste: Titel, Anzahl der Funde, Zuständigkeit, davon bestätigt.
- Gruppiert wird fest nach Regeln, ohne KI: gleiche Art des Fehlers und gleiche Zuständigkeit. `report.guess_area` rät die Zuständigkeit schon aus dem Pfad.
- Der Tester kann Zeilen herausnehmen, Gruppen zusammenlegen und den Titel ändern. Angelegt wird erst mit seinem Klick.
- Wie in G166: Nur bestätigte und sichere Funde sind vorgewählt. Widerlegtes fehlt ganz.
- Gibt es schon einen passenden Fall, schlägt das Werkzeug „anhängen“ vor statt eines neuen (`collect.append`, `log_ids`).

### Zu G179: MIDAS: weniger falsche Alarme, mehr sichere Funde (Vorschlag)

Aus der Auswertung der Großprüfung Anführereigenschaften, jeder Verdacht am Code von f97c0bb9 geprüft.

- **Abgeschaltete Eigenschaften:** 45 der 96 Funde ohne KI waren keine Fehler. `traits.py:170` erkennt `randomized = no`, wertet es aber nicht, wenn das Grundspiel eine Wirkung hat. Vergibt sie auch kein Skript, gehört sie zu „abgeschaltet“.
- **Zwei neue Regeln ohne KI:** derselbe Wert zweimal im selben Block mit verschiedenem Inhalt, und `replace_traits` auf eine Eigenschaft, die nicht die Vorstufe ist. Das erste Muster traf 8 Eigenschaften, das zweite 1. Beim zweiten gibt es 5 gewollte Ausnahmen, etwa `trait_rear_admiral`, also nur ein Verdacht.
- **Wirkung aus Events mitgeben:** 6 falsche Verdachtsfälle kamen daher, dass die KI Events und `script_values` nicht sah.
- **Zeilennummern:** Bei unveränderten Einträgen bleibt nach einer neuen Beta die alte Zeile stehen (`salvager`: 1121 statt 1124). Neu nachsehen, ohne die KI zu fragen.

### Zu G180: „Problem melden“: weitere Schlüssel erkennen (Vorschlag)

Beim Prüfen von Runde 25 an `trouble.scrub` und `trouble.leaks` ausprobiert. Diese Angaben bleiben stehen und werden auch nicht gemeldet:

- neuere Schlüssel von Gemini, die mit „AQ.“ beginnen, Schlüssel von AWS, „Authorization: Basic …“ und `?key=…` bei googleapis.com, sofern sie nicht im Werkzeug hinterlegt sind
- Adressen von Discord-Webhooks, denn discord.com gilt als öffentlich
- gekürzte IPv6-Adressen (`fe80::…`, `fd00::…`)
- ein fremder Benutzername ganz am Ende eines Pfads (`C:\Users\name` ohne weiteren Teil)

Fertig, wenn jeder Punkt einen Test hat und gewöhnlicher Text (Versionen, Mod-Schlüssel, Dateinamen) unverändert bleibt.

### Zu G182: Sicherheit prüfen, Blick auf diese Runde

- **G181:** Der Zugang gilt weiter nur für die beiden Repos von Spock, und ohne Klick geht nichts hinaus. Titel und Text gehen beide durch `scrub` und `leaks`.
- **G175:** Im Protokoll stehen nur Nummern, Namen von Feldern und Anzahlen, keine Inhalte und keine Namen anderer Leute.
- **G171:** Titel fremder Fenster werden nie aufgeschrieben.
- **G172:** Löschen trifft genau eine Nachricht, der übrige Fall bleibt Zeichen für Zeichen gleich.
- `SICHERHEIT.md` und den Wächter bei Bedarf nachtragen.

---

**Antwort auf deine Fragen aus Runde 25:** „Leader-Perks“ ist weiter offen, das fragt Spock bei Grinsel nach. Der eingebaute Editor bleibt vorerst die Vorgabe, sein erster Test damit hat geklappt.

**Zum Schluss** bitte wie immer: Ergebnis je Punkt, eine kurze Testliste für Spock mit dem Wichtigsten zuerst, Klick für Klick, und ehrlich, was nicht geprüft ist.

## 2026-12-27 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.153.1) auf.


### G181 „Problem melden“ (1.154.0)

- **Titel:** Feld oben im Fenster, vorbelegt aus Art und erstem Satz von „Was ist passiert?“. Selbst geschrieben bleibt er stehen, ein leeres Feld holt den Vorschlag zurück.
- **Ohne Einfügen:** Mit der vorhandenen Anmeldung legt das Werkzeug den Bericht direkt an, nach einer Rückfrage mit dem genauen Titel. **Das musst du freigeben:** auf GitHub in der GitHub-App das Repo `STNH-Analysewerkzeug` dazunehmen (Recht „Issues: Read and write“). Bis dahin sagt das Werkzeug das und nimmt den Browser.
- **Über den Browser:** Der Titel steht schon da, im Textfeld nur der Satz mit Strg + A und Strg + V. Das Label „bug“ setzt sich auf diesem Weg nicht mehr: GitHub zeigt Leuten ohne Rechte sonst eine Fehlerseite.
- **Knopf** unten rechts neben „Verlauf“ und „Debug-Verlauf“.
- **Haken** mit dem Zusatz „nur, wenn das Problem mit diesem Fall zu tun hat“.

### G178 Melden ins Berichte-Repo (1.155.0)

- „Graphics card“ und „RAM“ stehen nach „Store“ im Bericht. Auf dem Rückweg heißen sie auf der Seite `gpu` und `ram`, beide kommen jetzt mit.
- **Nach dem Melden** zeigt dasselbe Fenster „Diese Dateien musst du noch anhängen“ mit den Namen und Knöpfen für Ordner, `files.html` und Bericht. Spielstände und Logs tragen den Hinweis „zuerst über die Seite“. Von selbst öffnet sich nichts mehr, außer der Bericht, wenn es keine Dateien gibt.
- **Dazu gefunden:** Wer das Fenster während des Meldens schloss, verlor die Nummer. Der Fall galt dann nicht als gemeldet und ließ sich zweimal melden. Jetzt bleibt es so lange offen.
- „OS“ mit voller Angabe ist nicht gebaut: Das Formular im Berichte-Repo kennt nur „Windows“, „Linux“ und „macOS“.

### G172 Nachricht eines Entwicklers löschen (1.155.1)

- „🗑 Löschen“ über der gewählten Nachricht, Entf auf ihrer Karte tut dasselbe. Beides fragt vorher und zeigt, welche Nachricht gemeint ist.
- „↶ Rückgängig“ holt sie zurück, solange das Fenster offen ist. Status und übriger Fall bleiben gleich, ein Test vergleicht die ganze Datei.
- Prüft Claude gerade eine Nachricht und du löschst eine davor, findet die Antwort trotzdem die richtige.

### G176 Benchmarks verständlicher (1.155.2)

- **Fehler behoben:** Mindestens drei Läufe sind immer zu sehen. Wird es eng, geben Aufgaben und Textfelder darunter nach. Ein Test prüft 1320 × 675 und die kleinste Größe, jetzt 900 × 660.
- **Urteil von Hand** erscheint nur bei Aufgaben der Art „Analyse“, mit der Frage „Trifft die Analyse die Lösung? Dein Urteil zählt statt dem automatischen“.
- **Neu bewerten** steht mit „6 Läufe haben eine alte Bewertung.“ über der Tabelle und verschwindet, wenn es nichts zu tun gibt. Läufe, bei denen es nicht geht, zählen danach nicht mehr mit, bis du das Fenster neu öffnest.

### G175 Protokoll und Rückmeldung (1.155.3)

- **Abgleichen:** Der Reiter steht mit Namen im Protokoll, dazu eine Zeile mit der Anzahl der Berichte, der neuen, der abweichenden und der nur hier vorhandenen.
- **Fall holen:** Nummer, neu oder ergänzt, Namen der Felder, wie viele Anhänge geladen, nicht geladen und abgelehnt sind. Auch Dateinamen stehen nicht da: Sie stammen von anderen und können Namen enthalten.
- **War schon alles da**, bleibt das Fenster offen und sagt „Alles war schon da, nichts geändert.“

### G174 Vorschläge beim Reichsnamen (1.156.0)

- Ab dem ersten Buchstaben, im Bugreport und beim Einsteiger. Reihenfolge: eigene Fälle, eigene Spielstände (je Kampagne der neueste), dann die Reiche der Mod. Ein Klick ins leere Feld zeigt die zuletzt benutzten.
- **Reiche der Mod** stehen mit englischem Namen vorn, weil der Bericht englisch ist. Der deutsche steht daneben und wird mitgesucht: „Undinen“ findet „Undine“. In der installierten Mod sind es 103 Namen, das Lesen dauert einmal etwa eine halbe Sekunde im Hintergrund.
- Alles bleibt auf dem PC, freier Text bleibt möglich.

### G173 Einstellung bei Farbschwäche (1.157.0)

- **Schalter** unter „Aussehen“, unabhängig vom Design: Blau und Orange statt Grün und Rot, auch bei Ampel, Schildern für den Status, Testplan und Benchmark. „Auf Standard zurücksetzen“ lässt ihn stehen.
- **Nachgerechnet** für Rot- und Grünblinde, in allen acht Designs, als Test: Der Abstand zwischen gut und schlecht liegt überall über 50. Bei „Dunkelblau“ und „Sternennacht“ waren es ohne den Schalter nur 2, also praktisch dieselbe Farbe. Der Kontrast zum Hintergrund bleibt mindestens so gut wie verlangt.
- **Nicht perfekt:** In den hellen Designs liegen „Warnung“ und „schlecht“ für diese Augen nah beieinander. Warnungen tragen dafür immer ein „⚠“ oder einen eigenen Satz.
- **„Hoher Kontrast“** hat jetzt einen Satz daneben, wofür es da ist.

### G177 „Regeln messen“ mit Anleitung (1.157.1)

- Oben stehen drei nummerierte Schritte und der Satz: „Hier kann nichts kaputtgehen: Deine Fälle und regeln.md bleiben, wie sie sind.“ Vorher geprüft, ein Test vergleicht alle Dateien der Fälle vor und nach Urteil und Entwurf.
- **„falsch“** schlägt das Werkzeug nur noch vor, wenn die Antwort gar keine Ursache nennt. Bei wenig gleichen Namen steht „unklar, bitte lesen“.

### G171 Hänger genauer festhalten (1.158.0)

- **Bei jedem Hänger steht jetzt dabei:** Menü offen, Fenster festgehalten, im Vordergrund, minimiert, Sekunden seit der letzten Eingabe am PC, dazu die letzten fünf Bedienungen ohne Titel. Ob ein fremdes Fenster vorn ist, steht nur als „nein“ da, nie welches.
- **Mehrere Blicke:** nach 15 und 60 Sekunden, dann alle 5 Minuten, höchstens sechsmal. Beginn und Ende stehen auch im laufenden Protokoll.
- **Menü offen oder Fenster festgehalten:** steht als „Kein Fehler“ im Protokoll, nicht in `haenger.log`, und es kommt keine Meldung. Löst es sich danach nicht auf, zählt es doch als Hänger.
- **Vorher geprüft, wie gewünscht:** Mit echten Fenstern unter Windows auf GitHub, einmal mit offenem Menü und einmal mit festgehaltenem Fenster, jeweils rund vier Sekunden. Das Werkzeug lief beide Male weiter, die längste Pause war 0,1 Sekunden. **Deine Vermutung ist damit wohl vom Tisch:** Ein offenes Menü war nicht der Grund für die 266 Sekunden. Ganz sicher ist das nicht, dein PC kann sich anders verhalten. Der Test bleibt drin und schreibt die längste Pause in jeden Lauf.
- Zu deinen 266 Sekunden vom 27.12. lässt sich im Nachhinein nichts mehr sagen. Beim nächsten Mal steht es da.

### G170 MIDAS schlägt Sammelfälle vor (1.159.0)

- „💡 Sammelfälle vorschlagen …“ rechts neben der Suche. Regel: gleiche Art des Fehlers und gleiche Zuständigkeit, ohne KI. Ein einzelner Fund wird kein Vorschlag, außer er passt zu einem vorhandenen Sammelfall.
- Je Vorschlag: Titel, Anzahl, davon bestätigt, wie viele dabei sind, Zuständigkeit und wohin. Darunter die Funde, ein Klick nimmt sie heraus oder dazu.
- Vorgewählt sind nur sichere und bestätigte. Wer Unbestätigtes dazunimmt, bekommt einen Fall mit dem Schild „Unbestätigt“, wie in G166. Widerlegtes und Bekanntes fehlt.
- **Vorhandener Fall:** Hat ein offener Sammelfall schon mindestens zwei Funde derselben Art, aus demselben Bereich und mit derselben Zuständigkeit, steht dort „anhängen“. Umstellen auf „neuer Fall“ geht.
- Vorschläge gelten je Bereich. Mehrere Bereiche auf einmal fasst das Werkzeug nicht zusammen.

### G179 MIDAS: weniger falsche Alarme, mehr sichere Funde (1.160.0)

Nachgerechnet an der Mod, die auf Grinsels PC installiert ist. Sie kann etwas älter sein als f97c0bb9.

- **Abgeschaltete Eigenschaften:** 45 fallen weg, genau die Zahl aus eurer Auswertung. Bedingung: „randomized = no“, keine Wirkung, und kein Skript nennt sie, für alle Stufen. „Keine Wirkung“ sinkt von 54 auf 9 Zeilen, „Aufstieg“ von 110 auf 65. Sie gehen auch nicht mehr an die KI, die Anzahl steht oben unter „Abgeschaltet“.
- **Doppelter Wert** (sicher): 9 Funde bei 5 Eigenschaften, zum Beispiel `trait_rear_admiral` mit `planet_army_build_speed_mult` 0.05 und 0.1 im selben Block.
- **Falsche Vorstufe** (Verdacht): 1 Fund, `leader_trait_resource_crew_bias_3`. Stufen ohne Nummer wie `trait_rear_admiral` prüft die Regel nicht, damit fehlen auch die fünf gewollten Ausnahmen.
- **Wirkung aus Events und Skriptwerten:** Bei 214 Eigenschaften liest die KI jetzt bis zu zwei kurze Ausschnitte mit. Urteile und fertige Ergebnisse bleiben gültig. Noch einmal gefragt wird nur, wo ein Verdacht offen ist und es jetzt mehr zu wissen gibt.
- **Zeilennummern** unveränderter Einträge wandern bei „Prüfen, ohne KI“ mit.
- Ob die sechs falschen Verdachtsfälle damit verschwinden, zeigt erst ein echter Lauf mit deiner lokalen KI.

### G180 Weitere Schlüssel erkennen (1.160.1)

- Alle vier Punkte werden herausgenommen und beim letzten Blick gemeldet: Schlüssel mit „AQ.“, von AWS, „Authorization: Basic“ und `?key=…`, Webhooks von Discord, gekürzte IPv6-Adressen, ein Benutzername ganz am Ende eines Pfads. Dazu ähnliche Angaben in Adressen wie `token=` und `secret=`.
- Jeder Punkt hat einen Test. Ein zweiter prüft, dass gewöhnlicher Text stehen bleibt: Versionen, Mod-Schlüssel, Dateinamen, „Basic information“, `a::b`.
- Auch gegen eigens gebaute lange Texte gemessen, nichts davon wird langsam.

### G182 Sicherheit, Blick auf diese Runde (1.160.2)

- **G181:** Der Zugang gilt nur für deine beiden Repos, andere Adressen lehnt das Werkzeug ab. Titel und Text gehen durch `scrub` und `leaks`, und vor dem Absenden steht der genaue Titel in der Rückfrage. Ein Test prüft, dass ohne Ja nichts hinausgeht.
- **G175, gefunden und behoben:** Wer im Fenster „Abgleichen“ eine Zeile markierte, schrieb Titel und Namen des Melders ins Protokoll. Dort steht jetzt nur die Nummer. Auch Dateinamen nicht geladener Anhänge fehlen jetzt. Beides stand nur auf dem eigenen PC und ging in keinen Bericht ein.
- **G171:** `winstate.py` fragt Windows gar nicht erst nach Titel oder Programm eines fremden Fensters, ein Test passt darauf auf.
- **G172:** Ein Test vergleicht den ganzen Fall vor und nach dem Löschen.
- `SICHERHEIT.md` und der Wächter sind nachgetragen.

### Testliste für Spock, das Wichtigste zuerst

1. **GitHub-App freigeben (G181):** GitHub → deine App → Repository access → `STNH-Analysewerkzeug` dazunehmen, Recht „Issues: Read and write“. Dann im Werkzeug unten rechts „🛠 Problem melden“, „Bei GitHub anmelden“, etwas eintippen, „🌐 Auf GitHub melden …“. In der Rückfrage muss dein Titel stehen. Danach öffnet sich der Bericht.
2. **Dasselbe ohne Anmeldung:** „Abmelden“, noch einmal melden. Im Browser stehen Titel und ein Satz, Strg + A, Strg + V.
3. **Benchmarks (G176):** Fenster so niedrig ziehen wie bei deinem Fund. Die Tabelle der Läufe muss zu sehen bleiben. Darüber steht „6 Läufe haben eine alte Bewertung.“, daneben „↻ Neu bewerten“.
4. **Farbschwäche (G173):** ⚙ Einstellungen, Aussehen, Haken setzen, durch „Meldungen“, Ampel und Benchmarks gehen. Reicht der Unterschied?
5. **MIDAS, Anführereigenschaften (G179, G170):** „▶ Prüfen, ohne KI“. Oben steht die Zahl der abgeschalteten. Dann „💡 Sammelfälle vorschlagen …“, einen Fund herausnehmen, „Markierte anlegen“.
6. **Melden ins Berichte-Repo (G178):** einen Fall mit Spielstand melden. Danach steht dort „Diese Dateien musst du noch anhängen“ mit drei Knöpfen.
7. **Reich (G174):** im Bugreport ins leere Feld klicken, dann „U“ tippen.
8. **Nachricht löschen (G172):** 💬 Entwickler …, „🗑 Löschen“, dann „↶ Rückgängig“.
9. **Fall holen (G175)** mit einem Bericht, den du schon hast: „Alles war schon da, nichts geändert.“
10. **Regeln messen (G177):** Sind die drei Schritte verständlich?

### Nicht geprüft

- Kein echter Bericht ging an GitHub, weder direkt noch über den Browser. Die Freigabe der App kann nur Spock testen.
- Keine echte Anfrage an eine KI. Ob die falschen Verdachtsfälle aus G179 weniger werden, zeigt erst ein Lauf mit deiner lokalen KI.
- Das Aussehen hat niemand auf einem echten Bildschirm angesehen. Die Farben sind nachgerechnet, nicht von jemandem mit Farbschwäche beurteilt.
- Der Hänger vom 27.12. ließ sich nicht nachstellen.
- Die MIDAS-Zahlen stammen von der Mod auf Grinsels PC, nicht von f97c0bb9.

### Fragen

- **An Spock, zu G181:** Über den Browser fehlt jetzt das Label „bug“. Stört dich das?
- **An Spock, zu G170:** Soll ein Vorschlag auch Funde aus mehreren Bereichen zusammenfassen dürfen, zum Beispiel alle fehlenden Texte?
- **An Grinsel, zu G164:** „Leader-Perks“ ist weiter offen.
