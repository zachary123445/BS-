import turtle
import WarShip_mainscript
import time
import random
import math

SIDE_LABELS = [
    "CPU:", "MEM:", "NET:", "SECTOR:", "SHIP X:", "SHIP Y:",
    "LOAD:", "TEMP:", "FUEL:", "SYSTEM:"
]
NAVY_BLUE = "#000080"

def load_animation(screen):
    screen.tracer(0)
    screen.bgcolor(NAVY_BLUE) 
    screen.title("SYSTEM BOOT: LOADING...")
    
    stat_values = [0 for _ in SIDE_LABELS]
    stat_speeds = [random.uniform(0.5, 1.5) for _ in SIDE_LABELS]
    side_turtles = []
    for i in range(len(SIDE_LABELS)):
        t = turtle.Turtle()
        t.hideturtle(); t.penup(); t.color("yellow")
        t.goto(420, 350 - (i * 25))
        side_turtles.append(t)
    bar_t = turtle.Turtle(); bar_t.hideturtle(); bar_t.penup(); bar_t.pensize(5)
    text_t = turtle.Turtle(); text_t.hideturtle(); text_t.penup(); text_t.goto(0, -380)

    for i in range(101):
        bar_t.clear()
        bar_t.penup(); bar_t.goto(-300, -350); bar_t.pendown()
        bar_t.color("white"); bar_t.forward(600 * i / 100)
        for idx, t in enumerate(side_turtles):
            stat_values[idx] = min(100, stat_values[idx] + stat_speeds[idx])
            t.clear()
            t.write(f"{SIDE_LABELS[idx]} {int(stat_values[idx])}%", font=("Courier", 10, "bold"))
        text_t.clear(); text_t.color("White")
        text_t.write(f"INITIALIZING COMMAND CENTER... {i}%", align="center", font=("Courier", 16, "bold"))
        screen.update()
        time.sleep(0.02)
    bar_t.clear(); text_t.clear()
    for t in side_turtles: t.clear()

def show_menu(screen):
    screen.bgcolor(NAVY_BLUE)
    screen.running_menu = True 
    screen.title("WARSHIP COMMAND TERMINAL")  
    radar_center = (350, 0)
    radar_radius = 120   
    bg_t = turtle.Turtle(); bg_t.hideturtle(); bg_t.penup(); bg_t.color("#00FF00")
    for r in [40, 80, 120]:
        bg_t.goto(radar_center[0], radar_center[1] - r)
        bg_t.pendown(); bg_t.circle(r); bg_t.penup()   
    sweep_t = turtle.Turtle(); sweep_t.hideturtle()
    blip_t = turtle.Turtle(); blip_t.hideturtle()
    ui_t = turtle.Turtle(); ui_t.hideturtle(); ui_t.penup()
    panel_turtles = []
    for i in range(6):
        t = turtle.Turtle(); t.hideturtle(); t.penup()
        t.goto(-520, 180 - i*40)
        panel_turtles.append(t)
    state = {"angle": 0, "blips": []}
    for _ in range(5):
        bx = random.randint(radar_center[0]-90, radar_center[0]+90)
        by = random.randint(radar_center[1]-90, radar_center[1]+90)
        angle = math.degrees(math.atan2(by - radar_center[1], bx - radar_center[0])) % 360
        state["blips"].append({"pos": (bx, by), "angle": angle, "life": 0})
    def main_loop():
        if not getattr(screen, 'running_menu', True): return  
        sweep_t.clear()
        for trail in range(3):
            t_angle = (state["angle"] - (trail * 5)) % 360
            sweep_t.penup(); sweep_t.goto(radar_center)
            sweep_t.color(0, 1.0 - (trail*0.4), 0)
            sweep_t.setheading(t_angle); sweep_t.pendown(); sweep_t.forward(radar_radius)
        blip_t.clear()
        for b in state["blips"]:
            if abs(state["angle"] - b["angle"]) < 10: b["life"] = 1.0
            if b["life"] > 0:
                blip_t.penup(); blip_t.goto(b["pos"])
                blip_t.dot(8, (b["life"], 0, 0))
                b["life"] -= 0.05
        state["angle"] = (state["angle"] + 10) % 360
        v = random.randint(200, 255) / 255
        ui_t.clear()
        ui_t.color("yellow"); ui_t.goto(0, 300)
        ui_t.write("=== WARSHIP COMMAND CENTER ===", align="center", font=("Courier", 24, "bold"))
        ui_t.color(0, v, 0); ui_t.goto(radar_center[0]-60, -160)
        ui_t.write(f"SCANNER: {state['angle']}°", font=("Courier", 10, "bold"))
        ui_t.color("white"); ui_t.goto(0, -350)
        ui_t.write("Press 'S' to Start | Press 'Q' to Quit", align="center", font=("Courier", 16, "bold"))
        for idx, t in enumerate(panel_turtles):
            t.clear(); t.color(0, v, 0)
            t.write(f"> {SIDE_LABELS[idx]} ONLINE", font=("Courier", 12, "normal"))
        screen.update()
        screen.ontimer(main_loop, 50)
    main_loop()

def start_game_sequence(screen):
    screen.running_menu = False
    screen.clear()
    WarShip_mainscript.start_game(screen)

def quit_smooth(screen):
    screen.running_menu = False 
    screen.onkey(None, "q")
    screen.clear()
    screen.bgcolor("black")
    screen.title("SYSTEM OFFLINE")
    exit_t = turtle.Turtle(); exit_t.hideturtle(); exit_t.penup(); exit_t.color("white")
    exit_t.goto(0, 0)
    exit_t.write("SYSTEM OFFLINE", align="center", font=("Courier", 40, "bold"))
    screen.update()
    time.sleep(1.5)
    screen.bye()

def load_menu():
    screen = turtle.Screen()
    screen.setup(width=1200, height=900)
    screen.tracer(0)
    
    try:
        root = screen.getcanvas().winfo_toplevel()
        root.resizable(False, False)
    except Exception as e:
        print(f"Could not lock window size: {e}")
    load_animation(screen)
    show_menu(screen)
    screen.listen()
    screen.onkey(lambda: start_game_sequence(screen), "s")
    screen.onkey(lambda: quit_smooth(screen), "q")
    return screen


if __name__ == "__main__":
    main_screen = load_menu()
    main_screen.mainloop()