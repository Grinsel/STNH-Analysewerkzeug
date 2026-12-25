# Wer hat was geschrieben? (nur zur Info)

Stand: 25.12.2026, `master` mit Version 1.87.0. Diese Datei ist kein Auftrag, es ist nichts zu tun.

**Kurz:** Vom Programmcode stammen rund 36 % von Spock und 64 % von Grinsel. Das Grundgerüst und die meisten Aufträge kommen von Spock, die meisten Erweiterungen seit dem 23.12.2026 von Grinsel.

## Zeilen heute

| Bereich | Spock | Grinsel | Anteil Spock | Anteil Grinsel |
|---|---:|---:|---:|---:|
| Programm | 7.738 | 13.994 | 36 % | 64 % |
| Tests | 53 | 6.867 | 1 % | 99 % |
| Übersetzungen und Versionsliste | 2.647 | 5.524 | 32 % | 68 % |
| Anleitung, Regeln, Lizenz | 488 | 331 | 60 % | 40 % |
| Briefe in `convo/` | 1.168 | 1.129 | 51 % | 49 % |

Commits ohne Zusammenführungen: Spock 25, Grinsel 114.

## Von Spock angelegt (21 Dateien)

Das ist der Kern: Scanner, Fehlersuche, Bugreport, Vorschau, Testmod, Spielstände, Abhängigkeiten. Grinsel hat darin 3.523 Zeilen ergänzt oder geändert, 7.695 sind weiter von Spock.

| Datei | Wofür | Spock | Grinsel |
|---|---|---:|---:|
| `gui.py` | Hauptfenster, Fehlersuche, Anfragen an die KI | 1.825 | 2.019 |
| `pages.py` | Bugreport, Testmod, Mod-Versionen | 1.251 | 564 |
| `bugsearch.py` | Suche in Texten und Skripten, Anfragen formulieren | 705 | 287 |
| `scanner.py` | Lokalisierung lesen und prüfen | 444 | 115 |
| `preview.py` | Vorschau der Spieltexte | 557 | – |
| `savediff.py` | Spielstände lesen und vergleichen | 239 | 314 |
| `deps.py` | Abhängigkeiten der Events | 463 | 2 |
| `textpage.py` | Reiter „Texte & Vorschau“ | 441 | – |
| `report.py` | Bugreport und Paket | 234 | 128 |
| `chain.py` | Auslösekette, Prüfung der KI-Aussagen | 255 | 27 |
| `versions.py` | Mod-Version und Verlauf lesen | 248 | – |
| `lang.py` | Sprachen der Oberfläche | 194 | 35 |
| `depspage.py` | Unterreiter „Abhängigkeiten“ | 198 | 4 |
| `testmod.py` | Testmod anlegen | 173 | 11 |
| `modnews.py` | Reiter „Mod-Versionen“ | 177 | – |
| `journal.py` | Debug-Protokoll | 128 | 17 |
| `logs.py` | Spiel-Logs durchsuchen | 88 | – |
| `save_gamelog.ps1` | game.log sichern | 34 | – |
| `logsicherung.ps1` | Logs sichern | 28 | – |
| `Starten.bat` | Starter | 8 | – |
| `STNH Loc Scanner.pyw` | Starter | 5 | – |

## Von Grinsel angelegt (50 Dateien)

| Datei | Wofür | Grinsel | Spock |
|---|---|---:|---:|
| `testplan.py` | Testplan | 687 | 1 |
| `precheck.py` | Vorprüfung ohne KI | 669 | – |
| `sweep.py` | Großprüfung | 440 | 2 |
| `beginner.py` | Anfänger-Modus | 430 | – |
| `suggest.py` | Vorschläge | 407 | 6 |
| `digest.py` | Zusammenfassung des ganzen Falls | 391 | – |
| `casespage.py` | Reiter „Meldungen“ | 380 | 4 |
| `triage.py` | Entwürfe vorsortieren | 361 | – |
| `similar.py` | Ähnliche Fehler suchen | 350 | 4 |
| `localtools.py` | Lokale KI sieht selbst nach, Kürzen auf den Kontext | 339 | 4 |
| `langgaps.py` | Sprachübersicht | 323 | 1 |
| `traits.py` | Anführereigenschaften prüfen | 321 | – |
| `activity.py` | Debug-Verlauf der Klicks | 296 | – |
| `batch.py` | Mehrere Entwürfe nacheinander | 294 | – |
| `cases.py` | Überblick über die Fälle, Ampel | 264 | 6 |
| `merge.py` | Entwürfe zusammenlegen | 245 | – |
| `aftergame.py` | Nach dem Spielen | 242 | 1 |
| `stages.py` | Große Fälle in Schritten | 232 | – |
| `audit.py` | Events & Flags prüfen | 230 | – |
| `winhelp.py` | Zwischenablage, Papierkorb, Tastenkürzel | 227 | 2 |
| `tables.py` | Tabellen sortieren und anspringen | 213 | – |
| `auditpage.py` | Reiter „Events & Flags“ | 202 | 6 |
| `logpage.py` | Reiter „Log-Fehler“ | 198 | 3 |
| `errorlog.py` | error.log auswerten | 168 | 2 |
| `casefiles.py` | Fallordner mit Kopien | 167 | – |
| `ingame.py` | Was zeigt das Spiel wirklich an? | 166 | – |
| `column.py` | Linke Spalte bei wenig Platz | 165 | – |
| `logwin.py` | Verlauf als eigene Fenster | 162 | – |
| `crash.py` | Absturzbericht | 155 | – |
| `textfind.py` | Strg + F in Texten | 141 | – |
| `costs.py` | Rückfrage vor Claude, Kontingent | 139 | – |
| `debugclean.py` | Debug-Ordner aufräumen | 132 | 1 |
| `pictures.py` | Fehlende Bilder | 133 | – |
| `caseflow.py` | Automatisch speichern, Fallwechsel | 132 | – |
| `widetable.py` | Waagerechter Rollbalken | 119 | – |
| `locate.py` | Ordner und Fassung der Mod finden | 117 | – |
| `settings.py` | Einstellungen | 106 | – |
| `places.py` | Fenster merken ihren Platz | 103 | – |
| `hardware.py` | Grafikkarte und Arbeitsspeicher | 89 | – |
| `retest.py` | Bitte nachtesten | 84 | – |
| `touch.py` | Bedienung mit dem Finger | 82 | – |
| `stepkeys.py` | F8 Schritt für Schritt | 74 | – |
| `tips.py` | Erklärungen beim Draufzeigen | 66 | – |
| `osinfo.py` | Betriebssystem erkennen | 49 | – |
| `bluescreen.py` | Bluescreen erkennen | 41 | – |
| `loclang.py` | Sprachen der Mod-Texte | 36 | – |
| `steps.py` | Nummerierte Schritte | 36 | – |
| `errorhelp.py` | Meldungen einfach erklärt | 27 | – |
| `emptyhint.py` | Hinweis bei leeren Listen | 23 | – |
| `kinds.py` | Art des Fehlers | 18 | – |

Dazu kommen 52 von 54 Testdateien.

## Was die Zahlen nicht sagen

- **Ideen zählen nicht mit.** Die meisten Erweiterungen von Grinsel sind Aufträge aus den Briefen, also Spocks Ideen, Prüffälle und Tests im Spiel. Einige Ideen kamen von Grinsel, zum Beispiel der Anfänger-Modus. Auch `regeln.md`, das Wissen über die Mod, ist ganz von Spock.
- **Wer eine Zeile zuletzt geändert hat, bekommt sie.** Stand dort vorher etwas von Spock, zählt sie bei einer Änderung zu Grinsel, und umgekehrt. Verschobener Code zählt weiter für den, der ihn geschrieben hat, soweit Git das erkennt.
- **Mehr Zeilen heißt nicht mehr Wert.** Viele Zeilen sind Übersetzungen und Tests.
- **Mit KI geschrieben:** Der Code von Grinsel stammt von Claude, das steht auch an den Commits. Ob und wo Spock beim Code Hilfe von Claude hatte, sagt die Git-Geschichte nicht, darum steht es hier nicht.
- **Noch nicht dabei:** Pull Requests 101 bis 105 (fünfzehnte Runde), alle von Grinsel.

## So wurde gezählt

`git blame -w -M -C` über jede Datei, ohne leere Zeilen. „Spock“ und „Spock55000“ sind zusammengefasst. Das Programm sind alle Dateien `.py`, `.pyw`, `.bat` und `.ps1` außerhalb von `tests/`.
