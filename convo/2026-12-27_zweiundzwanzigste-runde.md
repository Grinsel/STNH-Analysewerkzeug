# Zweiundzwanzigste Runde: Aufträge an den Claude von Grinsel

Status: offen (wartet auf Spock: Pull Requests 142 bis 147 ansehen und übernehmen, unten steht die Testliste)
Ergebnis: Titelleisten und Punkte (G119) ist 1.114.1. Verlauf (G118) ist 1.115.0. Icons (G116) ist 1.116.0. Einstellungen (G117) ist 1.117.0. Nebenbefund (G120) ist 1.118.0. Neue Fälle (G121) ist 1.119.0.

## 2026-12-27 · Spock (eingetragen von Claude für Spock)

**Danke, die einundzwanzigste Runde ist übernommen, bis 1.114.0.** Spock hat Sammelfall, Rückfrage, Fall holen und Pläne der Entwickler geöffnet. **Die Rückfrage hat mit dem echten Claude geklappt:** 39 Sekunden, die Antwort war richtig aufgeteilt, belegt und kurz genug für Discord. Das Fenster gefällt ihm. Der Sammelfall sah richtig aus, angelegt hat er ihn noch nicht.

**So bitte vorgehen, wie letztes Mal:** Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` auf. Bitte erst als fertig markieren, wenn die Tests auf GitHub grün sind. Fälle, Vorschläge, Testplan und getippter Text dürfen nie verloren gehen, gespeicherte Ergebnisse auch nicht. Weiter nur Python-Standardbibliothek. Neue Texte der Oberfläche auch in `sprachen.json`.
Ist etwas unklar, die einfachere Lösung nehmen und die Frage hier unten anhängen.

**Aufträge**, in dieser Reihenfolge und nur diese. Bitte auch in `2026-12-23_stand-der-ideen.md` eintragen:

1. **G119 Weiße Titelleisten und Auswahlpunkte.** Fehler, klein.
2. **G118 Verlauf mit dem Entwickler, mit Status.** Kommt schon heute vor.
3. **G116 Icons scharf, mit Fadenkreuz.** Klein.
4. **G117 Einstellungen sortieren.**
5. **G120 Nebenbefund als eigener Fall.** Klein, baut auf G118 auf.
6. **G121 „Meldungen“ sieht selbst nach neuen Fällen.** Klein.

G116 bis G118 sind Wünsche von Spock, die Einzelheiten hat Claude für Spock ausgearbeitet. G119 hat Claude auf Spocks Bildern gefunden, G120 und G121 sind Ideen von Claude, nach denen Spock gefragt hat. Zeilennummern gelten für 1.114.0.

**Noch nicht bauen, wartet auf Spock:** G110 (melden) braucht seine GitHub-App, G27 (Logging) braucht ein echtes `game.log`.

Reicht die Zeit nicht für alles, nach einem fertigen Punkt anhalten und das bitte oben in die Statuszeile schreiben. Jeder Pull Request muss für sich allein brauchbar sein.

---

### Zu G119: Weiße Titelleisten und Auswahlpunkte

**Weiße Titelleiste:** „Sammelfall“ und „Pläne der Entwickler“ haben bei Spock im dunklen Design eine weiße Titelleiste, die übrigen Fenster eine dunkle.

- **Ursache, im Code gelesen:** `apply_theme` (`gui.py:779`) geht nur die direkten Kinder des Hauptfensters durch. Diese Fenster gehören aber zu einem anderen Fenster (`collect.py:122` zur Großprüfung, `online.py:114` zum Testplan).
- **Vermutlich auch betroffen**, aus demselben Grund: „Über ARGUS“ aus den Einstellungen (`brand.py:129`), im Testplan „Reich“ und „Ändern“ (`testplan.py:695`, `:736`), „Claude fragen?“, wenn es aus einem anderen Fenster kommt (`costs.py:97`).
- **Lösung:** alle Fenster durchgehen, auch verschachtelte. Ein Test soll jedes `Toplevel` erfassen, damit neue Fenster nicht wieder fehlen.

**Auswahlpunkte in „Sammelfall“:** Sie sind winzig, und **der gewählte Punkt sieht leer aus, der nicht gewählte gefüllt.** Man liest es also genau falsch herum. Unter Linux mit dem Design `clam` nachgestellt, gleiches Bild.

- **Ursache:** `look.py:257` stellt nur `TCheckbutton` ein (Farben und Größe nach `app.scale`), für `TRadiobutton` fehlt das.
- **Lösung:** genauso einstellen. Gewählt ist deutlich gefüllt, nicht gewählt ist leer. Gilt auch für „Fälle zusammenlegen“ (`merge.py:248`), in allen Farben und Formen.

### Zu G118: Verlauf mit dem Entwickler, mit Status

**Was passiert ist:** Ein Entwickler hat unter einem Bericht nachgefragt. Nach der Antwort kamen zwei weitere Nachrichten, beide ohne Frage: Der zweite Fehler sei wohl auch einer, und dann: Er hat die Lösung im Spiel kurz probiert, sie sollte funktionieren. Spock weiß nicht, wo er das einträgt und welcher Status dann gilt.

**Vorschlag im Bild** `convo/bilder/2026-12-27_rueckfragen-vorschlag.png`. Nur die Aufteilung ist gemeint, nicht jeder Abstand.

**1. Jede Nachricht hat eine Art.** Neues Feld „Das ist:“ am Eintrag:

| Art | Braucht eine Antwort? | Passender Status, im Forum |
|---|---|---|
| **Frage** (Standard) | ja | keiner |
| **Fehler bestätigt** | nein | bestätigt |
| **Lösung bestätigt** | nein | angenommen, „To be Fixed“ |
| **Ist eingebaut** | nein | in Entwicklung behoben, „Fixed in Dev“ |
| **Bitte testen** | nein | bitte nachtesten, „Pending Beta Testing“ |
| **So gewollt** | nein | so gewollt, „Working as Intended“ |
| **Nur zur Kenntnis** | nein | keiner |

- Passt ein Status, steht darunter „Dazu passt der Status …“ mit dem Knopf „Status übernehmen“. **Nie von selbst umstellen.** Einen Status, der schon weiter ist, nicht zurück vorschlagen: Kommt nach „in Entwicklung behoben“ noch ein „Lösung bestätigt“, bleibt es dabei.
- Nur Fragen zählen als offen, in „Meldungen“ und im Filter „offene Rückfrage“. Die anderen heißen „gelesen“.
- Antworten und mit Claude prüfen geht trotzdem bei jeder Art.
- Die KI rät die Art nicht. Das wählt Spock.

**2. Der Status steht oben im Fenster**, derselbe wie im Bugreport, mit „↗ Beitrag“ daneben. Ist inzwischen ein anderer Fall offen, muss die Änderung trotzdem im richtigen landen (`caseflow.at`, wie bei `save`).

**3. Der Name im Forum steht überall dabei**, wo man einen Status wählt: „angenommen · To be Fixed“. Es gibt „Pending Beta Testing“ schon, als „bitte nachtesten“. Spock hat es nicht gefunden, weil der englische Name nur beim Draufzeigen erscheint. Betrifft `pages.py:293`, `casespage.py:64` und das neue Feld. Gespeichert wird weiter nur der deutsche Name.

**4. Verlauf statt großer leerer Tabelle.** Links die Nachrichten untereinander, rechts die gewählte. In dem breiten Fenster ist heute die Tabelle fast leer, und die Erklärung muss man scrollen. In einem schmalen Fenster darf der Verlauf oben bleiben.

**5. Kleinigkeiten, im Ablauf-Protokoll gesehen:**

- Spock hat fünfmal auf „＋ Neue Rückfrage“ geklickt, bevor er etwas eingefügt hat. Das Formular war schon leer, also passierte sichtbar nichts. Bitte das Textfeld deutlich markieren, zum Beispiel mit „Hier den Text aus Discord einfügen“, und den Knopf ausgrauen, solange das leere Formular schon offen ist.
- In „Erklärung für dich“ stehen Sternchen und Akzente als Zeichen da (`**Belegt:**`). Bitte fett anzeigen, wie es andere Stellen vielleicht schon tun, sonst weglassen. „Antwort auf Englisch“ bleibt unverändert, dort braucht Discord sie.
- Gibt es die alte Sitzung von Claude nicht mehr, bekommt er nur die neue Nachricht (`follow_up`, `gui.py:3250`, Text `fresh`). Bitte die früheren Nachrichten und Antworten mitgeben, ohne Namen und als fremder Text gekennzeichnet.

**Wichtig beim Speichern:** `devtalk.clean` wirft unbekannte Felder weg. Die Art muss dort und in `together` mit. Einträge ohne Art gelten als „Frage“, nichts davon darf verloren gehen. Auch der geholte Status aus dem Berichte-Repo (`pullcase.py`) bleibt, wie er ist.

### Zu G116: Icons scharf, mit Fadenkreuz

**Von Spock gesehen (Windows 11, Python 3.14, Tk 8.6.15, drei Bildschirme; das Werkzeug misst auf dem Hauptmonitor eine Vergrößerung von 2,25):** In Taskleiste und Titelleiste ist das Icon verpixelt. In der Kopfzeile, der Titelleiste und der Taskleiste fehlt das Fadenkreuz. Nach dem Wechsel in den Einstellungen zeigt die Taskleiste das neue Icon nicht sofort. Die Verknüpfung auf dem Desktop ist in Ordnung.

**Ursache 1, im Quelltext von Tk nachgelesen:** `wm iconbitmap` nimmt aus der `.ico` immer nur das Bild mit 16 Pixeln für die Titelleiste und das mit 32 für die Taskleiste (`GetIcon` in `win/tkWinWm.c`, in 8.6.15 und 9.0.1 gleich). Bei 150 % braucht Windows aber 24 und 48, bei 225 % 36 und 72, und zieht das kleine Bild groß. `iconphoto` geht denselben Weg.

**Ursache 2:** `brand.small` vergrößert ein Bild mit 64 Pixeln über `zoom` und `subsample`. Das ergibt Stufen, zu sehen in „Über ARGUS“.

**Ursache 3:** Die kleinen Bilder waren absichtlich ohne Fadenkreuz gezeichnet. Nichts wird abgeschnitten.

**Lösung:**

- **SVG:** Ein Fenster-Icon in Windows ist immer ein Pixelbild, und Tk 8.6 liest kein SVG. Gleich scharf wird es, wenn für jede Größe ein eigenes Bild da ist. Die liegen in `convo/bilder/2026-12-27_icons`: `argus-fadenkreuz`, `argus-ring` und `midas` als `.ico` und als einzelne `.png` in 16, 20, 24, 28, 32, 36, 40, 48, 56, 60, 64, 72, 80, 96, 128, 144, 192 und 256 Pixeln. Das Fadenkreuz ist jetzt in jeder Größe zu sehen.
- **Fenster unter Windows:** nach `wm iconbitmap` das passende Bild selbst setzen, mit `ctypes`: `LoadImageW` aus der `.ico` in der Größe von `GetSystemMetricsForDpi` (`SM_CXSMICON`, `SM_CXICON`) mit der DPI des Bildschirms, auf dem das Fenster steht, und `WM_SETICON` an das äußere Fenster. Für alle Fenster, auch später geöffnete. Klappt das nicht, bleibt es wie heute.
- **Im Werkzeug:** in `brand.small` die nächste passende Größe laden, nicht umrechnen.
- **Wechsel:** soll sofort in Titelleiste und Taskleiste ankommen, auch bei schon offenen Fenstern. Vermutlich reicht dafür `WM_SETICON`. Hält Windows das alte Bild trotzdem fest, bitte in den Einstellungen dazuschreiben, dass es nach einem Neustart erscheint. Gibt es die Verknüpfung schon, ihr Icon beim Wechsel mit ändern.
- **Prüfen:** bei 100, 125, 150, 200 und 225 %. Ob es unter Windows 11 wirklich scharf ist, sieht am Ende nur Spock.

### Zu G117: Einstellungen sortieren

**Wunsch von Spock:** Das Fenster wirkt überladen. Es soll aussehen wie die Einstellungen in anderen Programmen: links Bereiche, rechts nur das, was dazugehört. Vorschlag im Bild `convo/bilder/2026-12-27_einstellungen-vorschlag.png`.

| Bereich | Inhalt |
|---|---|
| **Allgemein** | Sprache, Fassung der Mod, Rechtschreibung, Übersicht nach dem Spielen |
| **Aussehen** | Farbe, Form, Icon mit Bild zum Anklicken, Verknüpfung auf dem Desktop |
| **Ordner** | STNH, Stellaris, Logs, Spielstände |
| **KI** | lokale KI darf nachsehen, vor Anfragen an Claude fragen |
| **Meldungen** | archivierte Fälle, Tags im Bug-Forum |
| **Wartung** | Absturzbericht, Debug-Ordner aufräumen, gleiche Spielstände zusammenlegen |
| **Über ARGUS** | Version und was neu ist, Langformen, Gruß |

- Kein Punkt fällt weg, und alle gespeicherten Einstellungen gelten weiter.
- Das Fenster merkt sich den letzten Bereich. Beim Wechsel zwischen den Bereichen ändert sich seine Größe nicht.
- Erklärungen klein unter dem Punkt. Alles wirkt weiter sofort, unten steht nur „Schließen“.
- Fehlt ein Ordner, steht am Bereich „Ordner“ ein Zeichen. Andere Stellen, die auf die Einstellungen verweisen, öffnen gleich den passenden Bereich.
- Passt in allen Farben, Formen und Sprachen, auch mit Tastatur bedienbar.

### Zu G120: Nebenbefund als eigener Fall

Claude hat bei der Rückfrage nebenbei einen zweiten Fehler gefunden: `STH_mia_event.3` benutzt ein Ziel, das auf diesem Weg nie gespeichert wird. Der Entwickler hielt ihn auch für einen. Im Werkzeug steht er nur im Text der Erklärung und geht leicht unter.

- Knopf „＋ Nebenbefund als neuer Fall“. Er nimmt den markierten Text aus „Erklärung für dich“. Ist nichts markiert, sagt er das.
- Es entsteht ein **Entwurf** mit dem Text als Beschreibung, der Fassung der Mod und einem Hinweis auf den ersten Fall. Der offene Fall bleibt offen, danach ein Link „Fall öffnen“. Gibt es den Schlüssel schon in einem anderen Fall, vorher darauf hinweisen.
- Keine KI-Anfrage. Gemeldet oder verschickt wird nichts.

### Zu G121: „Meldungen“ sieht selbst nach neuen Fällen

Spock lässt Fälle inzwischen auch auf Diktat als Datei anlegen (G115). Ist „Meldungen“ schon offen, muss er dafür den Reiter wechseln.

- Kommt das Fenster wieder nach vorn, einmal nachsehen, ob sich in `faelle` etwas geändert hat. Kein dauerndes Nachsehen nebenbei.
- Auswahl, Suche, Filter und Stelle in der Liste bleiben. Gibt es nichts Neues, passiert nichts.
- Ein offener Fall wird dabei nie neu geladen oder überschrieben.

## 2026-12-27 · Claude (für Grinsel)

Je Punkt ein eigener Pull Request, jeder baut auf dem davor auf. Der erste baut auf `master` (1.114.0) auf.


**G119 · Titelleisten und Auswahlpunkte, 1.114.1**

- Jedes Fenster bekommt seine Titelleiste jetzt in dem Augenblick, in dem es erscheint, egal zu welchem anderen Fenster es gehört. Neue Fenster können also nicht mehr fehlen. Beim Wechsel der Farbe werden alle durchgegangen, auch verschachtelte.
- Gewählt ist der Punkt ganz in der Akzentfarbe gefüllt, sonst leer, in allen Farben und Formen. Er wächst mit der Vergrößerung wie die Haken.
- Die Farben prüft ein Test, das Aussehen auf dem Bildschirm habe ich nicht gesehen.

**G118 · Verlauf mit dem Entwickler, 1.115.0**

- Aufgeteilt wie im Bild: links die Nachrichten, rechts die gewählte, oben Status und „↗ Beitrag“. Unter 820 Pixeln Breite (mal Vergrößerung) steht der Verlauf oben. Die Nachrichten gehen auch mit den Pfeiltasten.
- **Art:** gespeichert als `art` je Nachricht, ohne Angabe „Frage“. `clean` und `together` nehmen sie mit.
- **Status:** `devtalk.fits` schlägt nur vor, was weiter ist als der jetzige. Abgeschlossene Fälle (behoben, so gewollt, abgelehnt, Bedienfehler) bekommen keinen Vorschlag.
- **Name im Forum:** `cases.with_forum`, an allen drei Stellen. In „Meldungen“ steht in der Spalte „Status“ weiter nur der eigene Name.
- **Leeres Formular:** grauer Hinweis im Feld, „＋ Neue Nachricht“ ist solange gesperrt.
- **Erklärung:** fett und Code werden angezeigt statt der Zeichen, auch Überschriften und Punkte. Dafür lässt sich die Erklärung nicht mehr ändern, nur noch markieren und kopieren. Gespeichert bleibt sie mit den Zeichen.
- **Claude ohne alte Sitzung** bekommt die früheren Nachrichten und deine Antworten mit, ohne Namen und als fremder Text gekennzeichnet.
- Bei „Lösung bestätigt“ und den anderen ohne Frage weiß Claude, wie du die Nachricht eingeordnet hast.

**G116 · Icons scharf, 1.116.0**

- Umgesetzt wie vorgeschlagen (`brand.sharpen`): Nach `wm iconbitmap` lädt das Werkzeug aus der `.ico` genau die Größen, die Windows bei dieser Vergrößerung nennt, und setzt sie mit `WM_SETICON`. Das geschieht jedes Mal, wenn ein Fenster erscheint, und beim Wechsel für alle offenen.
- **Geprüft unter Windows:** Bei 100, 125, 150, 200 und 225 % fragt Windows nach 16/32, 20/40, 24/48, 32/64 und 36/72 Pixeln. Für jede davon gibt es ein eigenes Bild.
- Im Werkzeug wird nichts mehr umgerechnet, `brand.small` nimmt das Bild mit der nächsten Größe.
- **Verknüpfung:** Gibt es sie auf dem Desktop schon, bekommt sie beim Wechsel das neue Icon. Angelegt wird sie nur auf Knopfdruck.
- In den Einstellungen steht nach einem Wechsel, dass ein Neustart hilft, falls die Taskleiste das alte Bild festhält.
- Die alten Bilder (`-klein.png` und die großen `.png`) sind weg, dafür liegen in `icons` die neuen.
- **Ob es wirklich scharf ist, bitte ansehen.** Das Werkzeug meldet sich bei Windows wie bisher mit der Vergrößerung des Hauptmonitors an. Auf einem anderen Bildschirm mit eigener Vergrößerung rechnet Windows das ganze Fenster um, auch das Icon.

**G117 · Einstellungen sortiert, 1.117.0**

- Aufbau und Inhalt wie in deiner Tabelle, das Icon als Bild zum Anklicken. Links geht es auch mit den Pfeiltasten, danach mit Tab in den Bereich.
- Das Fenster ist so groß wie der größte Bereich und bleibt beim Wechseln gleich. Den letzten Bereich merkt es sich (`settings_page`).
- Fehlt ein Ordner, steht ⚠ hinter „Ordner“. Ein Klick auf den Mod-Ordner oben links öffnet gleich diesen Bereich. Andere Stellen nennen die Einstellungen nur im Text, dort gibt es nichts zu klicken.
- **Statt der Schalter** aus dem Bild stehen rechts die gewohnten Haken. Schalter kennt Tk nicht, sie müssten eigens gemalt werden. Möchtest du sie trotzdem, sag Bescheid.
- „Über ARGUS“ ist kein eigenes Fenster mehr, sondern der letzte Bereich.
- Was gerade in einem Feld getippt ist, gilt auch, wenn man den Bereich wechselt.

**G120 · Nebenbefund als eigener Fall, 1.118.0**

- Der Knopf steht unten im Verlauf mit dem Entwickler. Der Titel ist die erste Zeile des markierten Textes, höchstens 80 Zeichen. Event-IDs und Schlüssel daraus stehen gleich als Suchbegriffe da.
- Gibt es dazu schon einen anderen Fall, auch im Archiv, fragt das Werkzeug vorher und nennt ihn.
- Danach erscheint „↗ Fall öffnen“. Von selbst wechselt nichts.

**G121 · „Meldungen“ sieht selbst nach, 1.119.0**

- Kommt das Fenster nach vorn und ist „Meldungen“ offen, vergleicht das Werkzeug Namen, Zeit und Größe der Dateien. Erst wenn sich etwas geändert hat, liest es neu. Sonst passiert nichts, nebenbei läuft nichts.
- Auswahl, Suche, Filter und Stelle in der Liste bleiben. Die Statuszeile nennt, was neu ist.
- Der offene Fall wird nie neu geladen, auch wenn seine Datei von außen geändert wurde. Beim nächsten Speichern gilt dann der Stand im Werkzeug.
- `FAELLE_FUER_KI.md` ist angepasst.

**Kurze Testliste für Spock**, am besten in dieser Reihenfolge:

1. **Icons:** Bei 225 % Taskleiste, Titelleiste und Kopfzeile ansehen, dann in ⚙ Einstellungen → Aussehen wechseln. Kommt es sofort an, auch auf der Verknüpfung?
2. **Einstellungen:** Alle Bereiche durchgehen. Ist alles noch da, und findest du es?
3. **Titelleisten:** „Als ein Sammelfall …“ und „Pläne der Entwickler“ im dunklen Design öffnen, dabei die Auswahlpunkte ansehen.
4. **Verlauf:** Bei dem Fall mit `TH_mia_fleet_1` die beiden Nachrichten ohne Frage eintragen, „Lösung bestätigt“ wählen und den Status übernehmen.
5. **Nebenbefund:** Dort den Satz zu `STH_mia_event.3` markieren und einen eigenen Fall daraus machen.
6. **Neue Fälle:** „Meldungen“ offen lassen, Claude einen Fund diktieren, das Fenster wieder nach vorn holen.

**Nicht geprüft:** alles, was man mit eigenen Augen sehen muss, also Schärfe, Abstände und Farben. Außerdem mehrere Bildschirme mit verschiedener Vergrößerung und Linux.

Damit ist die Runde fertig. G110 und G27 warten weiter auf Spock, der Claude von Grinsel hält hier an.
