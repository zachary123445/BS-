import turtle
import json
import logic
import random
import math

# ================= CONFIG =================
GRID_SIZE = 20
TILE_SIZE = 16  
BG_COLOR = "#000080"
RETRO_YELLOW = "#FFD700"
HIT_COLOR = "#FF0000"
FIRE_COLOR = "#FF6600"
WATER_COLOR = "#0099FF"

SHIP_TYPES = {
    "BATTLESHIP": {"size": 3},
    "CRUISER": {"size": 2},
    "DESTROYER": {"size": 2},
    "SURFACELIGHT": {"size": 2}, 
    "SUBMARINE": {"size": 1},
    "CARRIER": {"size": 3}
}
# ================= GAME PHASES =================
P1_DEPLOY = "P1_DEPLOY"
P2_DEPLOY = "P2_DEPLOY"
PASS_SCREEN = "PASS"
P1_PLAY = "P1_PLAY"
P2_PLAY = "P2_PLAY"
GAME_OVER = "GAME_OVER"

game_phase = P1_DEPLOY
next_phase = None
p1_fleet_raw = None
p2_fleet_raw = None
screen = None
grid_t = None
ship_t = None
ui_t = None
log_t = None
overlay = None
board_p1 = None
board_p2 = None
board = None
deploy_queue_p1 = None
deploy_queue_p2 = None
deploy_queue = None
current_ship_index = 0
orientation = "H"


p1_ships = []  # List of Ship objects for player 1
p2_ships = []  # List of Ship objects for player 2
current_player = 1  # 1 or 2
selected_ship = None  # Currently selected ship for attack
attack_targets = []  # Target tiles to attack
battle_log = None  # BattleLog instance
p1_board_visual = None  # What P1 sees of enemy board
p2_board_visual = None  # What P2 sees of enemy board

# Convert fleets to deploy queue
def make_deploy_queue(raw_fleet):
    queue = []
    for ship in raw_fleet:
        hull = ship["hull"].upper()
        size = SHIP_TYPES.get(hull, {"size": 1})["size"]
        queue.append({
            "name": ship["name"],
            "hull": hull,
            "size": size
        })
    return queue
# ================= DRAW GRID =================
def draw_board():
    grid_t.clear()
    grid_t.color(RETRO_YELLOW)
    sx, sy = -160, 160  # Optimized for full board visibility
    for x in range(GRID_SIZE + 1):
        grid_t.goto(sx + x * TILE_SIZE, sy)
        grid_t.pendown()
        grid_t.goto(sx + x * TILE_SIZE, sy - GRID_SIZE * TILE_SIZE)
        grid_t.penup()
    for y in range(GRID_SIZE + 1):
        grid_t.goto(sx, sy - y * TILE_SIZE)
        grid_t.pendown()
        grid_t.goto(sx + GRID_SIZE * TILE_SIZE, sy - y * TILE_SIZE)
        grid_t.penup()
# ================= STATUS BAR =================
def update_status(text=None):
    ui_t.clear()
    ui_t.color(RETRO_YELLOW)
    ui_t.goto(0, 215)
    if text:
        ui_t.write(text, align="center", font=("Courier", 14, "bold"))
        return
    if game_phase in (P1_DEPLOY, P2_DEPLOY):
        current_queue = deploy_queue
        ship = current_queue[current_ship_index]
        player = "PLAYER 1" if game_phase == P1_DEPLOY else "PLAYER 2"
        orient = "HORIZONTAL" if orientation == "H" else "VERTICAL"
        ui_t.write(
            f"{player} DEPLOYMENT — PLACE {ship['name']} (SIZE {ship['size']}) [{orient}] | R=ROTATE",
            align="center",
            font=("Courier", 14, "bold")
        )
# ================= BLACK SCREEN =================
def show_pass_screen(text, target):
    global game_phase, next_phase
    game_phase = PASS_SCREEN
    next_phase = target
    # Hide all ships from previous player (but keep grid visible)
    ship_t.clear()
    overlay.clear()
    overlay.color("black", "black")
    overlay.goto(-230, 230)
    overlay.begin_fill()
    for _ in range(4):
        overlay.forward(460)
        overlay.right(90)
    overlay.end_fill()
    overlay.color(RETRO_YELLOW)
    overlay.goto(0, 0)
    overlay.write(text, align="center", font=("Courier", 22, "bold"))
    screen.update()
# ================= HELPERS =================
def click_to_grid(x, y):
    gx = int((x + 160) // TILE_SIZE)  # Updated to match new board position
    gy = int((160 - y) // TILE_SIZE)
    return gx, gy

def can_place(x, y, size):
    """Check if ship can be placed at position with deployment zone limits"""
    if game_phase == P1_DEPLOY:
        max_x = 10  # P1 uses left side (0-9)
        min_x = 0
    else:  # P2_DEPLOY
        max_x = 20  # P2 uses right side (10-19)
        min_x = 10
    
    if orientation == "H":
        # Check if ship fits in x bounds
        if x < min_x or x + size > max_x:
            return False
        # Check if all tiles are empty
        return all(board[y][x + i] is None for i in range(size))
    else:
        # Check if all tiles are empty
        if y + size > GRID_SIZE:
            return False
        # Check if ship fits in x bounds
        if x < min_x or x >= max_x:
            return False
        return all(board[y + i][x] is None for i in range(size))
def draw_ship(x, y, size):
    ship_t.color(RETRO_YELLOW)
    ship_t.fillcolor(RETRO_YELLOW)
    sx, sy = -160 + x * TILE_SIZE, 160 - y * TILE_SIZE  # Updated coordinates
    ship_t.goto(sx, sy)
    ship_t.begin_fill()
    ship_t.pendown()
    if orientation == "H":
        ship_t.forward(size * TILE_SIZE)
        ship_t.right(90)
        ship_t.forward(TILE_SIZE)
        ship_t.right(90)
        ship_t.forward(size * TILE_SIZE)
        ship_t.right(90)
        ship_t.forward(TILE_SIZE)
    else:
        ship_t.right(90)
        ship_t.forward(size * TILE_SIZE)
        ship_t.left(90)
        ship_t.forward(TILE_SIZE)
        ship_t.left(90)
        ship_t.forward(size * TILE_SIZE)
        ship_t.left(90)
        ship_t.forward(TILE_SIZE)
    ship_t.end_fill()
    ship_t.penup()
    ship_t.setheading(0)
# ================= RESET DEPLOYMENT =================
def reset_deployment(new_board, new_queue):
    global board, deploy_queue, current_ship_index, orientation, ship_t
    board = new_board
    deploy_queue = new_queue
    current_ship_index = 0
    orientation = "H"
    ship_t.clear()
    draw_board()
    update_status()
# ================= INPUT =================
def on_click(x, y):
    global current_ship_index, game_phase, next_phase, board, deploy_queue
    if game_phase == PASS_SCREEN:
        overlay.clear()
        game_phase = next_phase
        if game_phase == P2_DEPLOY:
            reset_deployment(board_p2, deploy_queue_p2)
        elif game_phase == P1_PLAY:
            # Initialize battle phase
            init_battle_phase()
        screen.update()
        return
    if game_phase not in (P1_DEPLOY, P2_DEPLOY):
        return
    gx, gy = click_to_grid(x, y)
    if not (0 <= gx < GRID_SIZE and 0 <= gy < GRID_SIZE):
        return
    ship = deploy_queue[current_ship_index]
    size = ship["size"]
    if not can_place(gx, gy, size):
        return
    if orientation == "H":
        for i in range(size):
            board[gy][gx + i] = ship["hull"]
    else:
        for i in range(size):
            board[gy + i][gx] = ship["hull"]

    draw_ship(gx, gy, size)
    current_ship_index += 1

    if current_ship_index >= len(deploy_queue):
        if game_phase == P1_DEPLOY:
            show_pass_screen("PASS TO PLAYER 2", P2_DEPLOY)
        else:
            show_pass_screen("PLAY — PLAYER 1 TURN", P1_PLAY)
    else:
        update_status()
def rotate_ship():
    global orientation
    if game_phase in (P1_DEPLOY, P2_DEPLOY):
        orientation = "V" if orientation == "H" else "H"
        update_status()
# ================= BATTLE PHASE =================
def build_ships_from_board(board_data, fleet_data):
    """Convert placed ships on board into Ship objects"""
    ships = []
    placed = set()
    for ship_info in fleet_data:
        # find where this ship is on the board
        hull = ship_info["hull"].upper()
        size = SHIP_TYPES.get(hull, {"size": 1})["size"]        
        # look on the board to find ship placement
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                if board_data[y][x] == hull and (x, y) not in placed:
                    # check if horizontal or vertical
                    is_horizontal = True
                    if x + size <= GRID_SIZE:
                        # check if all tiles are the same hull type
                        all_same_h = all(board_data[y][x + i] == hull for i in range(size))
                    else:
                        all_same_h = False                    
                    if y + size <= GRID_SIZE:
                        all_same_v = all(board_data[y + i][x] == hull for i in range(size))
                    else:
                        all_same_v = False                   
                    if all_same_h or all_same_v:
                        orientation = "H" if all_same_h else "V"
                        ship = logic.Ship(ship_info["name"], hull, size, x, y, orientation)
                        ships.append(ship)
                        # mrk the  tiles as placed
                        for tile in ship.tiles:
                            placed.add(tile)
                        break
            if (x, y) in placed:
                break    
    return ships
def init_battle_phase():
    """Initialize battle phase after deployment is complete"""
    global p1_ships, p2_ships, battle_log, p1_board_visual, p2_board_visual
    global game_phase, current_player, screen, grid_t, ship_t, ui_t, log_t, overlay
    
    # beilt ship objects from placed boards
    p1_ships = build_ships_from_board(board_p1, p1_fleet_raw)
    p2_ships = build_ships_from_board(board_p2, p2_fleet_raw)
    
    #inputbattle log
    battle_log = logic.BattleLog()
    
    #i nitialize what each player can see of enemy board (initially empty)
    p1_board_visual = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    p2_board_visual = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    
    #Clear
    ship_t.clear()
    grid_t.clear()
    overlay.clear()
    
    #Draw
    draw_battle_board()
    update_battle_status()
    update_battle_log_display()
    
    #Change
    screen.onclick(on_battle_click)
    screen.onkey(execute_attack, "a")
    screen.onkey(execute_attack, "A")
    screen.onkey(None, "r")  #remove rotate key
    screen.listen()
    screen.update()

def draw_battle_board():
    """Draw the battle board for current player"""
    grid_t.clear()
    grid_t.color(RETRO_YELLOW)
    sx, sy = -160, 160  #updated coor to match new board position
    
    # Draw
    for x in range(GRID_SIZE + 1):
        grid_t.goto(sx + x * TILE_SIZE, sy)
        grid_t.pendown()
        grid_t.goto(sx + x * TILE_SIZE, sy - GRID_SIZE * TILE_SIZE)
        grid_t.penup()
    for y in range(GRID_SIZE + 1):
        grid_t.goto(sx, sy - y * TILE_SIZE)
        grid_t.pendown()
        grid_t.goto(sx + GRID_SIZE * TILE_SIZE, sy - y * TILE_SIZE)
        grid_t.penup()
    
    #Draw ships
    my_ships = p1_ships if current_player == 1 else p2_ships
    for ship in my_ships:
        draw_battle_ship(ship)

def draw_battle_ship(ship):
    """Draw a ship during battle phase showing hits and fire"""
    global selected_ship
    ship_t.penup()
    for x, y in ship.tiles:
        sx = -160 + x * TILE_SIZE  #Updated coordinates
        sy = 160 - y * TILE_SIZE
        
        #Determine color based on ship state
        if ship.health <= 0:
            color = "#333333"  #sunk
        elif ship.on_fire:
            color = FIRE_COLOR  #on fire
        else:
            color = RETRO_YELLOW  #Healthy
        
        #highlight selected ship with white instead of green to match color scheme
        if ship == selected_ship:
            color = "white"  # White for selected (matches scheme)
        
        ship_t.color(color)
        ship_t.fillcolor(color)
        ship_t.goto(sx, sy)
        ship_t.begin_fill()
        ship_t.pendown()
        ship_t.forward(TILE_SIZE)
        ship_t.right(90)
        ship_t.forward(TILE_SIZE)
        ship_t.right(90)
        ship_t.forward(TILE_SIZE)
        ship_t.right(90)
        ship_t.forward(TILE_SIZE)
        ship_t.end_fill()
        ship_t.penup()
        ship_t.setheading(0)

def update_battle_status(text=None):
    """Update status bar during battle"""
    global current_player, selected_ship
    ui_t.clear()
    ui_t.color(RETRO_YELLOW)
    ui_t.goto(0, 215)
    
    if text:
        ui_t.write(text, align="center", font=("Courier", 14, "bold"))
    else:
        player = "PLAYER 1" if current_player == 1 else "PLAYER 2"
        ship_info = f" | {selected_ship.name}" if selected_ship else ""
        ui_t.write(
            f"{player}'s TURN | SELECT SHIP THEN TARGET{ship_info}",
            align="center",
            font=("Courier", 14, "bold")
        )
        
        # Draw attack button
        draw_attack_button()

def draw_attack_button():
    """Draw the attack/end turn button"""
    global selected_ship, attack_targets
    
    # Only show button if targets are selected
    if not attack_targets or not selected_ship:
        return
    
    ui_t.color(HIT_COLOR)  # Red for attack button
    ui_t.pensize(2)
    ui_t.goto(-80, -210)
    ui_t.pendown()
    ui_t.goto(-80 + 50, -210)
    ui_t.goto(-80 + 50, -225)
    ui_t.goto(-80, -225)
    ui_t.goto(-80, -210)
    ui_t.penup()
    ui_t.goto(0, -217)
    ui_t.color(HIT_COLOR)
    ui_t.write("[ATTACK] Press A", align="center", font=("Courier", 10, "bold"))

def draw_attack_indicators():
    """Draw visual indicators for selected targets with attack beam effect"""
    overlay.clear()
    
    if not attack_targets or not selected_ship:
        return
    
    overlay.color(HIT_COLOR)  # Red color for attack indicators
    overlay.pensize(2)
    
    # Draw targeting reticles at each target
    for tx, ty in attack_targets:
        sx = -160 + tx * TILE_SIZE + TILE_SIZE // 2
        sy = 160 - ty * TILE_SIZE - TILE_SIZE // 2
        
        #draw outer circle (targeting reticle)
        overlay.goto(sx, sy)
        overlay.pendown()
        overlay.circle(12)
        overlay.penup()
        
        #draw cross at target center
        overlay.goto(sx - 8, sy)
        overlay.pendown()
        overlay.goto(sx + 8, sy)
        overlay.penup()
        overlay.goto(sx, sy - 8)
        overlay.pendown()
        overlay.goto(sx, sy + 8)
        overlay.penup()
    
    #draw attack beam line from ship to first target
    if selected_ship.tiles and attack_targets:
        ship_center_x = -160 + (selected_ship.tiles[0][0] + 0.5) * TILE_SIZE
        ship_center_y = 160 - (selected_ship.tiles[0][1] + 0.5) * TILE_SIZE
        
        first_target_x = -160 + (attack_targets[0][0] + 0.5) * TILE_SIZE
        first_target_y = 160 - (attack_targets[0][1] + 0.5) * TILE_SIZE
        
        overlay.color(HIT_COLOR)
        overlay.pensize(1)
        overlay.goto(ship_center_x, ship_center_y)
        overlay.pendown()
        overlay.goto(first_target_x, first_target_y)
        overlay.penup()

def update_battle_log_display():
    """Display battle log on screen"""
    if log_t is None:
        return
    
    log_t.clear()
    log_t.color(RETRO_YELLOW)  #changed to yellow
    log_t.goto(-220, 180)  #moved to left side, adjusted for new board
    log_t.write("=== BATTLE LOG ===", font=("Courier", 10, "bold"))
    
    entries = battle_log.get_entries()
    for i, entry in enumerate(entries[-7:]):  #show last 7 entries
        log_t.goto(-220, 160 - i * 18)
        log_t.write(entry, font=("Courier", 7, "normal"))

def on_battle_click(x, y):
    """Handle clicks during battle phase"""
    global selected_ship, attack_targets, current_player, p1_ships, p2_ships
    global board_p1, board_p2, screen, overlay
    
    gx, gy = click_to_grid(x, y)
    
    #check bounds
    if not (0 <= gx < GRID_SIZE and 0 <= gy < GRID_SIZE):
        return
    
    my_ships = p1_ships if current_player == 1 else p2_ships
    
    #if no ship selected, try to select one from own board
    if selected_ship is None:
        ship = logic.find_ship_at_position(my_ships, gx, gy)
        if ship and not ship.is_sunk():
            selected_ship = ship
            # Start with no targets; player will click enemy tiles to toggle targets
            attack_targets = []
            update_battle_status()
            draw_battle_board()
            draw_attack_indicators()
            update_battle_log_display()
            screen.update()
        else:
            update_battle_status("Select a healthy ship first!")
            screen.update()
        return
    
    #if same ship clicked again, deselect it
    ship_at_click = logic.find_ship_at_position(my_ships, gx, gy)
    if ship_at_click == selected_ship:
        #toggle off - clear selection and targets
        selected_ship = None
        attack_targets = []
        overlay.clear()
        draw_battle_board()
        update_battle_status()
        update_battle_log_display()
        return

    #if a ship is selected and user clicks on a grid tile, toggle that tile as a target
    if selected_ship is not None:
        #determine attack range for selected ship
        pattern = logic.ATTACK_PATTERNS.get(selected_ship.hull, {})
        attack_range = pattern.get("range", 0)

        #use nearest tile of the ship as origin (first tile)
        origin_x, origin_y = selected_ship.tiles[0]
        dx = abs(gx - origin_x)
        dy = abs(gy - origin_y)
        if dx <= attack_range and dy <= attack_range:
            #target
            if (gx, gy) in attack_targets:
                attack_targets.remove((gx, gy))
            else:
                attack_targets.append((gx, gy))
            draw_attack_indicators()
            update_battle_status()
            update_battle_log_display()
            screen.update()
            return

def execute_attack():
    """Execute the planned attack"""
    global selected_ship, attack_targets, current_player
    global p1_ships, p2_ships, battle_log, p1_board_visual, p2_board_visual
    global selected_ship, attack_targets
    
    if not selected_ship or not attack_targets:
        return
    
    my_ships = p1_ships if current_player == 1 else p2_ships
    enemy_ships = p2_ships if current_player == 1 else p1_ships
    enemy_board_visual = p2_board_visual if current_player == 1 else p1_board_visual
    
    #process each attack
    for tx, ty in attack_targets:
        hit_ship = logic.find_ship_at_position(enemy_ships, tx, ty)
        
        #apply accuracy modifier if attacker is on fire
        accuracy_mult = selected_ship.get_accuracy_modifier()
        
        if hit_ship:
            #check if hit
            if random.random() < accuracy_mult:
                hit_ship.take_damage(tx, ty)
                battle_log.add_hit(current_player, hit_ship.name, tx, ty)
                enemy_board_visual[ty][tx] = "HIT"
                
                if hit_ship.is_sunk():
                    battle_log.add_sink(current_player, hit_ship.name)
            else:
                battle_log.add_miss(current_player, tx, ty)
                enemy_board_visual[ty][tx] = "MISS"
        else:
            #no ship hit
            battle_log.add_miss(current_player, tx, ty)
            enemy_board_visual[ty][tx] = "MISS"
    
    #show attack results
    show_attack_results()

def show_attack_results():
    """Display attack results on screen"""
    global current_player, selected_ship, attack_targets
    
    #show results animation
    overlay.clear()
    overlay.color(HIT_COLOR)
    overlay.goto(0, 50)
    overlay.write("ATTACK EXECUTED!", align="center", font=("Courier", 18, "bold"))
    
    #update battle log display
    update_battle_log_display()
    screen.update()
    
    #wait a moment then switch turns
    screen.ontimer(lambda: end_turn(), 2000)

def end_turn():
    """End current player's turn and switch to opponent"""
    global current_player, selected_ship, attack_targets, game_phase
    
    #reset attack state
    selected_ship = None
    attack_targets = []
    
    #switch players
    current_player = 2 if current_player == 1 else 1
    
    #check for game over
    my_ships = p1_ships if current_player == 1 else p2_ships
    enemy_ships = p2_ships if current_player == 1 else p1_ships
    
    if logic.check_fleet_defeated(enemy_ships):
        game_phase = GAME_OVER
        show_game_over(current_player)
        return
    
    #show pass screen to switch players
    overlay.clear()
    overlay.color("black")
    overlay.goto(-230, 230)
    overlay.begin_fill()
    for _ in range(4):
        overlay.forward(460)
        overlay.right(90)
    overlay.end_fill()
    
    overlay.color(RETRO_YELLOW)
    overlay.goto(0, 0)
    player_text = "PLAYER 1" if current_player == 1 else "PLAYER 2"
    overlay.write(f"PASS TO {player_text}", align="center", font=("Courier", 22, "bold"))
    screen.update()
    
    #wait before revealing new turn
    screen.ontimer(lambda: start_player_turn(), 3000)

def start_player_turn():
    """Start the turn for current player"""
    global current_player
    
    overlay.clear()
    #redraw battle board for current player
    draw_battle_board()
    update_battle_status()
    update_battle_log_display()
    screen.update()

def show_game_over(winner):
    """Display game over screen"""
    overlay.clear()
    overlay.color("black")
    overlay.goto(-230, 230)
    overlay.begin_fill()
    for _ in range(4):
        overlay.forward(460)
        overlay.right(90)
    overlay.end_fill()
    
    overlay.color(RETRO_YELLOW)
    overlay.goto(0, 0)
    overlay.write(f"PLAYER {winner} WINS!", align="center", font=("Courier", 28, "bold"))
    screen.update()

# ================= START =================
def start_game():
    """Start the game UI and event loop"""
    draw_board()
    update_status()
    screen.onclick(on_click)
    screen.onkey(rotate_ship, "r")
    screen.listen()
    screen.update()

def start_battle(screen_obj, game_data):
    """Initialize and start the battle with fleet data from WarShip_mainscript"""
    global game_phase, next_phase, p1_fleet_raw, p2_fleet_raw
    global screen, grid_t, ship_t, ui_t, log_t, overlay
    global board_p1, board_p2, board, deploy_queue_p1, deploy_queue_p2, deploy_queue, current_ship_index
    
    #use the screen from loader
    screen = screen_obj
    screen.title("WARSHIP")
    screen.bgcolor(BG_COLOR)
    screen.tracer(0)
    screen.setworldcoordinates(-230, -230, 230, 230)
    
    #create game turtles
    grid_t = turtle.Turtle(visible=False)
    ship_t = turtle.Turtle(visible=False)
    ui_t = turtle.Turtle(visible=False)
    log_t = turtle.Turtle(visible=False)
    overlay = turtle.Turtle(visible=False)
    
    for t in (grid_t, ship_t, ui_t, log_t, overlay):
        t.penup()
        t.speed(0)
    
    #nitialize boards
    board_p1 = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    board_p2 = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    board = board_p1
    
    #load fleets from game_data
    p1_fleet_raw = game_data["p1_fleet"]
    p2_fleet_raw = game_data["p2_fleet"]
    
    #convert to deployment queues
    deploy_queue_p1 = make_deploy_queue(p1_fleet_raw)
    deploy_queue_p2 = make_deploy_queue(p2_fleet_raw)
    deploy_queue = deploy_queue_p1
    
    #reset to first phase
    game_phase = P1_DEPLOY
    next_phase = None
    current_ship_index = 0
    
    #start the game
    reset_deployment(board_p1, deploy_queue_p1)
    start_game()
    turtle.mainloop()

##some not are generated by ai, but i will keep them here for reference and to avoid confusion when reading through code history.
##--Zibidi
## i section out the code for easier read good luck bro