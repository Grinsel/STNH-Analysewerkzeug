# Tests automatisch auf GitHub laufen lassen

Status: offen (wartet auf Spock)
Ergebnis: –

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
