# A.R.G.U.S. für Anfänger

A.R.G.U.S. (Automated Report Generator & Unified Scanner) hilft dir, Fehler in der Stellaris-Mod Star Trek: New Horizons (STNH) zu melden. Du beschreibst, was passiert ist, das Werkzeug macht daraus einen fertigen Bericht. An Mod, Spiel und Spielständen ändert es nichts. Du brauchst Windows, Stellaris, die Mod und Discord.

## 1. Herunterladen und starten

Am einfachsten geht es mit dem fertigen Paket, dafür musst du nichts installieren:

1. Öffne [die Seite mit den fertigen Paketen](https://github.com/Spock55000/STNH-ARGUS/releases/latest) und lade `ARGUS_….zip`.
2. Rechtsklick auf die Datei, „Alle extrahieren …“. Wähle einen Ordner in deinen Dokumenten, nicht „Programme“: Dort darf das Werkzeug nichts speichern.
3. Doppelklicke im Ordner ARGUS auf `_ARGUS_START.bat`, die erste Datei unter den Ordnern. Windows fragt vielleicht nach, weil sie nicht unterschrieben ist.

Neue Versionen holst du später unter **⚙ Einstellungen** bei „Wartung“ mit **⬆ Nach neuer Version sehen …**. Deine Berichte bleiben.

Steht dort noch kein Paket, oder möchtest du dein eigenes Python benutzen:

1. Öffne [die Seite des Werkzeugs](https://github.com/Spock55000/STNH-ARGUS), klicke auf „Code“ und dann auf „Download ZIP“.
2. Rechtsklick auf die Datei, „Alle extrahieren …“. Wähle einen Ordner, in dem du speichern darfst, zum Beispiel in deinen Dokumenten.
3. Doppelklicke im neuen Ordner auf `Starten.bat`.
4. Fehlt das kostenlose Programm Python, sagt das Fenster es und öffnet nach einem Tastendruck die Seite dafür. Installiere Python 3.12 oder neuer. Fragt es nach „Add python.exe to PATH“, kreuze das an. Danach `Starten.bat` noch einmal doppelklicken.

## 2. Welche Stufe passt zu mir?

Beim ersten Start siehst du drei Karten:

- **Anfänger**: Fehler melden, Schritt für Schritt. Klicke auf **Hier anfangen**.
- **Fortgeschritten**: selbst suchen, viele Meldungen verwalten ([Anleitung](fortgeschritten.md)).
- **Experte**: für die Fehlersuche im Code, braucht weitere Programme ([Anleitung](experte.md)).

![Erster Start: „Willkommen bei A.R.G.U.S.“ mit den drei Karten Anfänger, Fortgeschritten und Experte, der Knopf „Hier anfangen“ ist hervorgehoben](bilder/anfaenger_1.png)

Umschalten geht jederzeit mit dem Knopf oben rechts, auf dem deine Stufe steht. Dein Bericht bleibt. Die Sprache ist die von Windows, oben rechts stellst du sie um.

Danach siehst du **🏠 Start** mit drei Karten: **🐞 Fehler melden**, **📋 Meine Meldungen** und **❓ Kurz erklärt**. Darunter steht, was auf dich wartet.

![Startseite für Anfänger: drei Karten, darunter „Weitermachen“ und „Wartet auf dich“ mit einer Rückfrage](bilder/anfaenger_7.png)

Mod und Stellaris sucht das Werkzeug selbst, nach einem Ordner fragt es dich nie. Es nimmt die Fassung, die im Launcher von Stellaris eingeschaltet ist, sonst die Beta, sonst die aus dem Steam-Workshop. Steht nicht fest, was dein Ordner ist, fragt es einmal, mit zwei Knöpfen: **Aus dem Steam-Workshop** oder **Beta vom Team**. Fehlt STNH ganz, abonniere die Mod im Steam-Workshop und klicke danach auf **↻ Noch einmal suchen**.

## 3. Dein erster Bericht

Klicke auf **🐞 Fehler melden**. **Weiter ▶** geht zum nächsten der vier Schritte, **◀ Zurück** zum vorigen.

### Schritt 1: Was ist passiert?

1. **Kurzer Titel**: zum Beispiel „Event window shows no empire name“.
2. Schreibe darunter, was passiert ist und was du erwartet hättest. Bitte auf Englisch, das Forum ist englisch. Texte aus dem Spiel in Anführungszeichen dürfen in deiner Sprache bleiben.
3. **Event-ID oder Text aus dem Spiel**: Die Überschrift des Ereignisfensters genügt. Die Event-ID ist seine Nummer. Darunter steht, wie du sie anzeigst.
4. „Letzte Aktion“: was du kurz vorher getan hast.
5. Bild: im Spiel Win + Shift + S, Bereich wählen, dann hier **📋 Bild aus Zwischenablage**.

![Schritt 1 ausgefüllt: Titel „Event window shows no empire name“, zwei Sätze Beschreibung auf Englisch, ein Bild ist angehängt](bilder/anfaenger_2.png)

### Schritt 2: Das wurde gefunden

Das Werkzeug sucht Event (Ereignis), neuesten Spielstand, Versionen und `error.log`, die Fehlerliste von Stellaris. Passen mehrere Events, klicke eines an. Findet es keines, ist das nicht schlimm. Falscher Spielstand? Nimm **Anderen Spielstand wählen …**.

![Schritt 2 nach der Suche: Zeilen mit Häkchen für Event, Spielstand, Versionen, error.log und Screenshot, darunter die Liste mit zwei passenden Events](bilder/anfaenger_3.png)

### Schritt 3: Bericht prüfen

Ergänze Reich, Jahr und Karte, wenn sie fehlen. Unten steht der Beitrag, darüber eine Ampel. Orange: Es fehlt etwas Nötiges, oder es steht noch deutscher Text da. Grau: Etwas Nützliches fehlt. Grün: fertig. Fehlt die Mod-Version, erscheint dafür ein Feld. Sie steht im Hauptmenü des Spiels. Was auf deinem Bild zu sehen ist, prüft das Werkzeug nicht.

![Schritt 3 mit grüner Ampel: Reich, Jahr und Karte sind ausgefüllt, darunter der fertige englische Beitrag](bilder/anfaenger_4.png)

### Schritt 4: Nach Discord

1. Öffne das Forum für Fehler mit dem Knopf oben im Fenster. Neu auf dem Discord-Server der Mod? Zuerst **↗ Einladung zum Discord-Server** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Drücke den großen Knopf und füge die Suchwörter in Discord mit Strg + V ein. Gibt es den Fehler schon, antworte dort, statt neu zu melden.
3. Drücke wieder den Knopf und füge ein: erst den Titel, dann den Text, dann die Anhänge. Der Knopf sagt immer, was dran ist.
4. Wähle in Discord die Tags (Schlagwörter), die der Knopf am Ende nennt, und sende den Beitrag.
5. Rechtsklick auf deinen Beitrag, „Link kopieren“. Füge den Link im Werkzeug ein und klicke auf **✓ Bericht abschließen**.

![Schritt 4: oben die Knöpfe zum Forum und zur Einladung, dann der große Knopf für den nächsten Schritt, darunter das Feld mit eingetragenem Link, der Haken „Auch ins öffentliche Berichte-Repo melden“ ist gesetzt](bilder/anfaenger_5.png)

Ohne Discord geht es auch: Schalte **Discord benutzen** unter **⚙ Einstellungen** → **Meldungen** aus. Dann heißt der Schritt „Bericht melden“, und du meldest nur im Berichte-Repo.

### Zum Schluss: das Berichte-Repo

Das ist die öffentliche Sammlung der Berichte auf GitHub. Der Haken **Auch ins öffentliche Berichte-Repo melden** ist schon gesetzt, darum geht nach **✓ Bericht abschließen** eine Vorschau auf.

- Du brauchst nur ein kostenloses Konto bei GitHub, niemand muss dich freischalten. **Bei GitHub anmelden** zeigt einen Code, den gibst du im Browser ein. Dein Passwort sieht das Werkzeug nie.
- Erst **🌐 Öffentlich melden** schickt den Bericht ab.
- Ohne Konto: **Ohne Berichte-Repo fertig**, dann fragt das Werkzeug nicht wieder.
- Bilder und Spielstände hängst du danach selbst im Browser an: **📂 Ordner öffnen** zeigt die Dateien, **↗ Bericht öffnen** die Seite. Ziehe sie dort in einen Kommentar.
- Klappt das Absenden nicht, führt **↗ Formular im Browser** zum selben Ziel.

![Fenster „Ins Berichte-Repo melden“, angemeldet: Vorschau des Berichts, unten der Knopf „🌐 Öffentlich melden“](bilder/anfaenger_6.png)

**＋ Neuer Bericht** beginnt den nächsten, **💡 Neuer Vorschlag** ist für Ideen. Fragt das Team nach, steht „1 Rückfrage“ auf „Start“. Ein Klick zeigt die Frage: Antwort schreiben, kopieren und im Beitrag einfügen.

## 4. Wo liegen meine Daten?

Alles liegt im Ordner des Werkzeugs auf deinem PC, deine Berichte in `faelle`. Lösche den Ordner darum nicht. Gespeichert wird von selbst.

Deinen PC verlässt nur, was du in Discord einfügst und was du mit **🌐 Öffentlich melden** abschickst. Das kann jeder im Internet lesen, es steht unter deinem GitHub-Namen. Dein Windows-Benutzername wird vorher aus Pfaden entfernt, Spielernamen aus Spielständen. In Logs bleiben Namen von Mitspielern stehen.
