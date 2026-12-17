# Minesweeper (FP seminar)

Layered architecture, same structure as assignment 10.

| Layer | Folder | Role |
|---|---|---|
| domain | `src/domain` | `Board`, validators, exceptions |
| repository | `src/repository` | where the game is stored (memory / pickle file), settings reader |
| services | `src/services` | game rules |
| ui (frontend) | `src/ui` | `console.py`, `gui.py` (tkinter); they call only the services |
| tests | `tests` | unittest, one file per layer |

Each file has a docstring saying what goes in it.

## Run
```
python main.py           # UI from settings.properties
python main.py console
python main.py gui
```

`settings.properties`:
```
ui = cli                 # cli (or console) | gui
repository = memory      # memory | binary
game_file = game.pickle  # binary only, relative to settings.properties
```

## Tests
```
python -m unittest discover -s tests -t . -v
```
