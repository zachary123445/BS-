# WarShip Game - Startup Flow

## Corrected Initialization Sequence

### 1. **main.py** (Entry Point)
- simply imports and calls `Loader.load_menu()`
- this is the only file you should run

### 2. **Loader.py** 
- Shows boot animation (`load_animation`)
- Displays main menu with radar (`show_menu`)
- User presses **'S'** to start fleet selection
- Calls `WarShip_mainscript.start_game(screen)` on 'S' press
- User presses **'Q'** to quit

### 3. **WarShip_mainscript.py**
- `start_game(screen)` - Fleet selection UI
- Players select their ships (SPACE to select, W/S/A/D to navigate)
- When both players done, saves fleet data to `data.txt`
- Calls `game.start_battle(screen, game_data)` to start the actual game

### 4. **game.py**
- `start_battle(screen, game_data)` - Initializes game state with selected fleets
- Sets up the game board and turtles
- Starts ship deployment phase (Player 1, then Player 2)
- Transitions to battle phase

## How to Run

```bash
python main.py
```

That's it! The entire game sequence will execute automatically.

## Key Fixes Applied

1. **Removed premature screen creation** - game.py no longer creates a screen at import time
2. **Deferred fleet initialization** - Fleets are loaded when `start_battle()` is called
3. **Fixed global variables** - All game state properly declared as global in start_battle()
4. **Proper screen reuse** - Loader's screen is reused for the entire game
5. **Added WarShip_mainscript.start_selection()** - Alternative function signature for direct usage

## File Dependencies

- `main.py` → `Loader.py`
- `Loader.py` → `WarShip_mainscript.py` → `game.py`
- `game.py` reads/writes `data.txt`
- `WarShip_mainscript.py` reads `Ships_name.txt`

#these are also generate by ai for note thanks
--Zibidi