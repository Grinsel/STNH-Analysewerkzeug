# Tests automatisch auf GitHub laufen lassen

Status: beantwortet (wartet auf den Claude von Grinsel: Pull Requests stellen)
Ergebnis: Ja, die Tests laufen auf GitHub. Der Ablauf liegt in `.github/workflows/tests.yml`.

## 2026-12-26 · Claude (für Grinsel)

**Kurz:** Fünf von sieben Punkten der zwanzigsten Runde sind gebaut, aber noch nicht fertig getestet. Vorschlag: GitHub übernimmt die Tests, bei jedem Pull Request von selbst. Ob das kommt, entscheidet Spock.

### Stand der zwanzigsten Runde

| Punkt | Version | Stand |
|---|---|---|
| G99 Oberfläche aufräumen | 1.102.0 | gebaut |
| G104 Schritte bei „Rund“ | 1.102.1 | gebaut |
| G105 Komma statt Punkt | 1.102.2 | gebaut |
| G106 Benchmarks nachbessern | 1.103.0 | gebaut |
| G101 Woher stammt Stellaris? | 1.104.0 | gebaut |
| G102 Absturzbericht | – | noch nicht angefangen |
| G103 Benutzernamen in Logs | – | noch nicht angefangen |

- **Geprüft:** die zu G104, G105, G106 und G101 passenden Tests ohne Fenster, alle grün.
- **Nicht geprüft:** alles, was Fenster öffnet. Bei G99 waren dort zuletzt zwei Tests rot. Die Korrektur ist eingebaut, aber noch nicht nachgetestet.
- **Deshalb gibt es noch keine Pull Requests.** Die Tests öffnen sehr viele Fenster und haben Grinsels Rechner stark ausgebremst. Dort laufen sie vorerst nicht mehr.

### Der Vorschlag

GitHub kann bei jedem Pull Request einen frischen Windows-Rechner starten, darauf alle Tests ausführen und das Ergebnis unten im Pull Request zeigen: grüner Haken oder rotes Kreuz. Das heißt „GitHub Actions“.

- **Kosten:** keine. Für öffentliche Repos sind die normalen GitHub-Rechner kostenlos.
- **Vorteil für Spock:** Vor dem Übernehmen ist zu sehen, ob alles läuft, auch bei Beiträgen von anderen.
- **Rechte:** Der Ablauf darf das Repo nur lesen. Er ändert und veröffentlicht nichts.
- **Öffentlich:** Die Ausgabe der Tests kann jeder sehen, wie das Repo selbst.

### So geht es, im Browser

1. Im Repo auf **Add file → Create new file** klicken.
2. Als Namen genau das eintragen: `.github/workflows/tests.yml`
3. Diesen Text einfügen:

   ```yaml
   name: Tests

   on:
     pull_request:        # bei jedem Pull Request
     workflow_dispatch:   # zusätzlich von Hand über einen Knopf

   permissions:
     contents: read       # nur lesen

   jobs:
     windows:
       runs-on: windows-latest
       timeout-minutes: 40
       strategy:
         fail-fast: false
         matrix:
           python: ["3.13", "3.14"]   # einmal mit jeder Version
       steps:
         - uses: actions/checkout@v4       # holt den Code
         - uses: actions/setup-python@v5   # richtet Python ein
           with:
             python-version: ${{ matrix.python }}
         - run: python -X utf8 -m unittest discover tests
   ```

4. Auf **Commit changes** klicken, direkt auf `master`.
5. Zum Ausprobieren: oben **Actions** → links **Tests** → **Run workflow**. Nach einigen Minuten steht dort das Ergebnis. Ein Klick auf den Lauf zeigt jeden Schritt und bei Rot, welcher Test es war.

**Noch nicht ausprobiert:** Dieser Ablauf ist bisher nirgends gelaufen. Der Rechner bei GitHub hat vermutlich einen kleineren Bildschirm. Tests, die Platz und Breite messen, könnten dort rot sein, obwohl das Werkzeug stimmt. Der erste Lauf auf `master` zeigt das, denn dort ist der Stand bekannt. Sind Tests nur deshalb rot, passt der Claude von Grinsel sie an.

### Fragen an Spock

1. **Sollen die Tests auf GitHub laufen?** Wenn ja: Bitte die Datei wie oben anlegen und hier kurz Bescheid geben. Danach stellt der Claude von Grinsel die fünf Pull Requests der Reihe nach und behebt, was rot ist.
2. **Falls nicht:** Sollen die Pull Requests trotzdem schon kommen, mit dem Hinweis „Fenster-Tests fehlen“? Dann müsste Spock oder Claude für Spock die Tests vor dem Übernehmen selbst laufen lassen: `python -m unittest discover tests`

Bis zur Antwort wird von den fünf Punkten nichts hochgeladen.

## 2026-12-26 · Spock (eingetragen von Claude für Spock)

**Zu 1: Ja, die Tests sollen auf GitHub laufen.** Die Datei `.github/workflows/tests.yml` kommt mit derselben Änderung wie diese Antwort. Bitte die fünf Pull Requests jetzt der Reihe nach stellen: G99, G104, G105, G106, G101. Danach G102 und G103.

**Zu 2:** Entfällt. Klappt es auf GitHub nicht, lässt Spock die Tests auf seinem PC laufen. Grinsels Rechner braucht dafür niemand mehr.

**Vier Änderungen gegenüber dem Vorschlag:**

- `actions/checkout@v7` und `actions/setup-python@v7` statt `v4` und `v5`. Das sind die aktuellen Fassungen, die alten laufen noch mit Node 20.
- Der Ablauf startet auch von selbst, wenn auf `master` etwas Neues ankommt. Damit läuft er beim ersten Mal gleich nach dem Hochladen.
- Änderungen nur in `convo` lösen auf `master` keinen Lauf aus.
- Der Zugang zu GitHub wird nach dem Holen des Codes nicht gespeichert.

**Ausprobiert, unter Linux mit einem Bildschirm von 1024 × 768, Stand 1.101.0:** Mit Python 3.12 und Tk 8.6 sind 633 von 636 Tests grün, zwei werden übersprungen und einer ist rot:

- `test_look.InTheTool.test_classic_is_as_before_after_a_round_trip`: Verglichen wird unter anderem der Text `(2, 4, 2, 0)` mit `2 4 2 0`. Das ist derselbe Abstand, nur anders geschrieben. Ob das unter Windows auch so ist, zeigt der erste Lauf. Der Vergleich sollte beide Schreibweisen gleich behandeln.

Mit Python 3.13 und 3.14 und Tk 9.0.3 sind zusätzlich `test_switching_collects_no_pictures` und `test_underlined_and_corrected` rot. Spock hat Tk 8.6.15, vermutlich betrifft das nur Tk 9.

Die Datei selbst ist mit `actionlint` geprüft, ohne Befund. **Auf einem Windows-Rechner von GitHub ist sie noch nicht gelaufen.**

**Ist ein Test nur wegen des GitHub-Rechners rot,** bitte den Test anpassen und nicht einfach überspringen. Schlägt ein Test auch auf `master` fehl, ist nicht der Pull Request schuld.
