# A.R.G.U.S.

**Automated Report Generator & Unified Scanner**

A desktop helper for beta testers and players of the Stellaris mod **Star Trek: New Horizons** (beta and Steam Workshop version).
It finds the script behind a bug, lets you test a fix in a separate small mod, and prepares the report for the forum.

The tool only reads the mod. It never changes it.

## What it does

- **Bug hunting** – search by in-game text, key or event ID, follow trigger chains, analyse with a local AI (Ollama) or Claude Code
- **Dependencies** – what triggers an event, what it needs, what it sets and what it triggers, with file and line (no AI)
- **Localisation** – missing, untranslated and broken texts
- **Texts & preview** – look up texts seen in the game and correct them
- **Test mod** – try fixes in a copy
- **Bug report** – split into Discord-sized messages, with saves and logs
- **Mod versions** – what changed between two versions

Interface: British English, German, French, Finnish, Spanish, Italian, Brazilian Portuguese, Polish, Russian, Welsh and a little Klingon. Most of it was translated by AI and not checked by native speakers; corrections are welcome.

## Requirements

- Windows, and Python 3.12 or newer (standard library only, no packages to install). The package `ARGUS_….zip` under Releases brings its own Python
- Stellaris and a local copy of the mod
- Optional: [Ollama](https://ollama.com) for the local AI, Claude Code for the cross-check

## Start

Double-click `Starten.bat` (or `_ARGUS_START.bat` in the package without Python), then pick a level. The tool looks for the mod and Stellaris by itself; if it cannot find them, set the folders under ⚙ Settings.
Guides: [beginners](anleitung/en/anfaenger.md), [advanced](anleitung/en/fortgeschritten.md), [experts](anleitung/en/experte.md). Other languages are next to them in the folder `anleitung`, the German originals are at its top level. In the tool, the button “❓ Guide” opens the one for your level.

## Contributing

Pull requests are welcome. Every pull request that changes the tool should also

1. raise `VERSION` in `gui.py`: last digit for fixes (1.7.0 → 1.7.1), middle digit for new features (1.7.1 → 1.8.0)
2. add an entry at the top of `versionen.json` (`de`, `en`, `fi`; if a language is missing, copy the English text)
3. pass the tests: `python -m unittest discover tests`

## Please do not commit

Mod files, saves, logs or debug folders. The mod is not free to redistribute, and `.gitignore` already excludes these folders.

## Credits

- Tool: Spock
- Idea for the dependency search: G-Man
- Event pages: [STNH wiki](https://www.stnewhorizons.org/)

## Licence

MIT, see `LICENSE`. This covers the tool only. Star Trek: New Horizons and Stellaris belong to their respective owners.
