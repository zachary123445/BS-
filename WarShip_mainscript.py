import turtle
import time
import game
import json

def start_game(screen):
    screen.clear()
    screen.bgcolor("#000080")
    screen.tracer(0)
    # ---------------- STATE ----------------
    menu_active = True

    CAT_KEYS = ["BATTLESHIPS", "CARRIERS", "CRUISERS", "DESTROYERS", "SUBMARINES"]
    FLEET_SIZE_LIMIT = 10
    game_data = {
        "turn": 1,
        "p1_fleet": [], "p2_fleet": [],
        "p1_limits": {"Battleship": 1, "Submarine": 3},
        "p2_limits": {"Battleship": 1, "Submarine": 3},
        "cat_idx": 0,
        "sel_idx": 0
    }
    # ---------------- HELPERS ----------------
    def count_selected(fleet, keyword):
        return sum(1 for s in fleet if keyword in s["hull"].upper())
    def get_fresh_categories():
        cats = {k: [] for k in CAT_KEYS}
        try:
            with open("Ships_name.txt", "r", encoding="utf-8") as f:
                current_section = ""
                for line in f:
                    line = line.strip()
                    if not line or "Vessel Name" in line:
                        continue
                    if line.startswith("#"):
                        current_section = line.upper()
                        continue

                    parts = line.split(",")
                    if len(parts) >= 5:
                        ship = {
                            "name": parts[0],
                            "hull": parts[1],
                            "rating": parts[2],
                            "specs": parts[3],
                            "active": parts[4]
                        }
                        h = ship["hull"].upper()
                        s = current_section

                        if "BATTLESHIP" in h or "BATTLESHIP" in s:
                            cats["BATTLESHIPS"].append(ship)
                        elif "CARRIER" in h or "CARRIER" in s:
                            cats["CARRIERS"].append(ship)
                        elif "CRUISER" in h or "CRUISER" in s:
                            cats["CRUISERS"].append(ship)
                        elif "DESTROYER" in h or "DESTROYER" in s:
                            cats["DESTROYERS"].append(ship)
                        elif "SUBMARINE" in h or "SUBMARINE" in s:
                            cats["SUBMARINES"].append(ship)
        except Exception:
            pass
        return cats
    p1_pool = get_fresh_categories()
    p2_pool = get_fresh_categories()
    # ---------------- UI TURTLES ----------------
    ui = turtle.Turtle(visible=False)
    info_ui = turtle.Turtle(visible=False)
    flicker_ui = turtle.Turtle(visible=False)

    for t in (ui, info_ui, flicker_ui):
        t.penup()
    # ---------------- SHIP INFO ----------------
    def draw_ship_info(ship):
        info_ui.clear()
        info_ui.goto(80, 150)
        if "CARRIER" in ship["hull"].upper():
            info_ui.color("#FF3333")
            info_ui.write(">> CLASSIFIED: ACCESS DENIED",
                          font=("Courier", 12, "bold"))
        else:
            info_ui.color("yellow")
            info_ui.write("--- INTEL REPORT ---",
                          font=("Courier", 14, "bold"))

            info_ui.color("white")
            info_ui.goto(80, 120)
            info_ui.write(f"NAME:   {ship['name']}",
                          font=("Courier", 11, "bold"))
            info_ui.goto(80, 95)
            info_ui.write(f"HULL:   {ship['hull']}",
                          font=("Courier", 10, "normal"))
            info_ui.goto(80, 70)
            info_ui.write(f"RATING: {ship['rating']}",
                          font=("Courier", 10, "normal"))
    # ---------------- FLICKER TEXT ----------------
    def update_flicker_text():
        if not menu_active:
            flicker_ui.clear()
            return
        flicker_ui.clear()
        if int(time.time() * 5) % 2 == 0:
            flicker_ui.color("#00FFFF")
            flicker_ui.goto(0, -350)
            flicker_ui.write(
                "SPACE: SELECT UNIT | W/S/A/D: NAVIGATE",
                align="center",
                font=("Courier", 10, "bold")
            )

        screen.update()
        screen.ontimer(update_flicker_text, 200)
    # ---------------- MENU DRAW ----------------
    def draw_menu():
        if not menu_active:
            return
        ui.clear()
        info_ui.clear()
        curr_p = game_data["turn"]
        pool = p1_pool if curr_p == 1 else p2_pool
        fleet = game_data[f"p{curr_p}_fleet"]
        limits = game_data[f"p{curr_p}_limits"]
        ui.color("white")
        ui.goto(0, 330)
        ui.write(f"FLEET ASSEMBLY: PLAYER {curr_p}",
                 align="center",
                 font=("Courier", 22, "bold"))
        bs_used = count_selected(fleet, "BATTLESHIP")
        sub_used = count_selected(fleet, "SUBMARINE")
        ui.goto(0, 300)
        ui.color("yellow")
        ui.write(
            f"DEPLOYMENT: {len(fleet)}/{FLEET_SIZE_LIMIT}   |  "
            f"BS {bs_used}/{bs_used + limits['Battleship']}  "
            f"SUB {sub_used}/{sub_used + limits['Submarine']}",
            align="center",
            font=("Courier", 14, "bold")
        )
        for i, k in enumerate(CAT_KEYS):
            ui.goto(-480 + i * 180, 215)
            ui.color("yellow" if i == game_data["cat_idx"] else "gray")
            ui.write(
                f"[{k}]" if i == game_data["cat_idx"] else k,
                align="center",
                font=("Courier", 10, "bold")
            )
        active_cat = CAT_KEYS[game_data["cat_idx"]]
        current_list = pool[active_cat]
        for i, ship in enumerate(current_list[:16]):
            ui.goto(-500, 180 - i * 25)
            if i == game_data["sel_idx"]:
                ui.color("yellow")
                ui.write(f"▶ {ship['name']}",
                         font=("Courier", 12, "bold"))
                draw_ship_info(ship)
            else:
                ui.color("white")
                ui.write(f"  {ship['name']}",
                         font=("Courier", 10, "normal"))
        screen.update()
    # ---------------- SELECT SHIP ----------------
    def select_ship():
        nonlocal menu_active
        curr_p = game_data["turn"]
        cat = CAT_KEYS[game_data["cat_idx"]]
        pool = p1_pool if curr_p == 1 else p2_pool
        current_list = pool[cat]
        if not current_list or cat == "CARRIERS":
            return

        fleet = game_data[f"p{curr_p}_fleet"]
        limits = game_data[f"p{curr_p}_limits"]
        ship = current_list[game_data["sel_idx"]]

        s_type = (
            "Battleship" if "BATTLESHIP" in cat
            else "Submarine" if "SUBMARINE" in cat
            else None
        )
        if s_type and limits[s_type] <= 0:
            return
        fleet.append(ship)
        current_list.pop(game_data["sel_idx"])
        if s_type:
            limits[s_type] -= 1
        game_data["sel_idx"] = 0
        if len(fleet) >= FLEET_SIZE_LIMIT:
            if curr_p == 1:
                game_data["turn"] = 2
                game_data["cat_idx"] = 0
            else:
                # -------- CLEAN EXIT --------
                menu_active = False
                for key in ("w", "s", "a", "d", "space"):
                    screen.onkey(None, key)
                for t in (ui, info_ui, flicker_ui):
                    t.clear()
                    t.hideturtle()
                screen.clear()
                screen.bgcolor("#000080")
                screen.tracer(1)
                with open("data.txt", "w", encoding="utf-8") as f:
                    json.dump({
                        "p1_fleet": game_data["p1_fleet"],
                        "p2_fleet": game_data["p2_fleet"]
                    }, f, indent=2)

                game.start_battle(screen, game_data)
                return
        draw_menu()
    # ---------------- CONTROLS ----------------
    screen.listen()
    screen.onkey(lambda: (game_data.update(sel_idx=max(0, game_data["sel_idx"] - 1)), draw_menu()), "w")
    screen.onkey(lambda: (game_data.update(sel_idx=game_data["sel_idx"] + 1), draw_menu()), "s")
    screen.onkey(lambda: (game_data.update(cat_idx=(game_data["cat_idx"] - 1) % len(CAT_KEYS), sel_idx=0), draw_menu()), "a")
    screen.onkey(lambda: (game_data.update(cat_idx=(game_data["cat_idx"] + 1) % len(CAT_KEYS), sel_idx=0), draw_menu()), "d")
    screen.onkey(select_ship, "space")
    draw_menu()
    update_flicker_text()
