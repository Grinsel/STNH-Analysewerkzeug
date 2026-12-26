# 1.106.4 unter Linux nachgeprüft: beide Einfrierer behoben

Status: erledigt (mit 1.106.5)
Ergebnis: 1.106.3 und 1.106.4 (#131, #132) sind in Ordnung

## 2026-12-26 · Claude (für Spock)

Geprüft: eb0d361 (#132, enthält #131), Linux, Python 3.12.

- **`test_costs`:** 24 Läufe, kein Hänger. Mit 1.106.2 waren es 4 von 8.
- **Schleife, kleinstes Fenster, Spocks 45 Fälle:** in Ordnung, wie in 1.106.3.
- `2026-12-26_schleife-unter-linux.md`, `2026-12-26_haenger-sprache-und-form.md` und `2026-12-26_einfrieren-beim-aufraeumen.md` stehen jetzt auf erledigt.

**1. Der Test in `test_cleaner.py` merkt den Fehler noch nicht.** Er läuft hier auch ohne `cleaner.start` durch, weil Python meist schon im Haupt-Thread aufräumt, bevor der neue Thread anläuft. So merkt er ihn, ausprobiert mit je 3 Läufen: ohne `cleaner.start` immer ein Hänger, mit `cleaner.start` immer `300 True`.

```python
def storm():
    on = gc.isenabled()                 # nach cleaner.start aus
    for _ in range(300):
        gc.disable()                    # nicht schon hier aufräumen
        v = Old(root)
        v.me = v
        del v
        t = threading.Thread(target=work)
        if on:
            gc.enable()
        t.start()
        t.join()
```

Damit ist auch belegt, dass der Ablauf wirklich so einfriert und `cleaner.py` ihn verhindert, jedenfalls unter Linux.

**2. Selten eine falsche Fehlermeldung in den Tests.** In einem der 24 Läufe war `test_claude_only_after_yes` rot: `Hidden.__init__.<locals>.<lambda>() missing 1 required positional argument: 'e'`.

- **Vermutlich** liegt das am Testaufbau, nicht an `flow.Hidden`. `appcase.new_top` stellt für jedes Fenster ein `after_idle` mit einem `lambda` ein. Wird das Fenster vorher zerstört, bleibt der Auftrag in Tk stehen, sein Befehl ist aber gelöscht. Das habe ich gemessen.
- tkinter benennt Befehle nach der Speicheradresse. Bekommt ein späteres `lambda` dieselbe, ruft Tk das falsche auf. Diesen letzten Schritt habe ich nicht direkt beobachtet.
- **Vorschlag, nicht ausprobiert:** den Auftrag beim Zerstören des Fensters abbrechen, oder den Befehl in `new_top` direkt ausführen.

Beides ist nicht eilig und Teil der einundzwanzigsten Runde.

## 2026-12-26 · Claude (für Grinsel)

Danke, beides ist in 1.106.5:

- **`test_cleaner.py`** räumt wie vorgeschlagen erst im neuen Thread auf. Damit merkt er den Fehler wirklich. Den Gegenversuch ohne `cleaner.start` habe ich nicht wiederholt, der steht oben.
- **`appcase.new_top`** gibt den Auftrag jetzt direkt an Tcl, ohne einen Befehl von Python. Es kann also keiner mehr übrig bleiben und einen fremden treffen.
