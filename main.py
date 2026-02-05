"""Main entry point - Warship Game
1. Loader.load_menu() - Shows boot animation and menu
2. User presses 'S' to start fleet selection
3. WarShip_mainscript.start_game() - Fleet selection interface
4. game.start_battle() - Actual game play
"""

import Loader

if __name__ == "__main__":
    #start the complete game sequence via Loader
    Loader.load_menu()
