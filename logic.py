"""
Game logic for WarShip battle system
Handles attack mechanics, fire management, and battle log
"""

import random
import math

# ================= SHIP ATTACK PATTERNS =================
ATTACK_PATTERNS = {
    "BATTLESHIP": {
        "range": 3,
        "attacks": 4,
        "description": "Attacks 4 random tiles in range of 3"
    },
    "SUBMARINE": {
        "range": 0,
        "attacks": 1,
        "description": "Attacks 1 tile where clicked"
    },
    "SURFACELIGHT": {
        "range": 2,
        "attacks": 2,
        "description": "Attacks 2 random tiles in range of 2"
    },
    "CARRIER": {
        "range": 3,
        "attacks": 4,
        "description": "Attacks 4 random tiles in range of 3"
    }
}

# ================= SHIP STATE =================
class Ship:
    """Represents a placed ship on the board"""
    def __init__(self, name, hull, size, x, y, orientation):
        self.name = name
        self.hull = hull
        self.size = size
        self.x = x
        self.y = y
        self.orientation = orientation 
        self.health = size 
        self.on_fire = False
        self.fire_duration = 0
        self.tiles = [] 
        self._calculate_tiles()
    
    def _calculate_tiles(self):
        """Calculate all tile positions for this ship"""
        self.tiles = []
        if self.orientation == "H":
            for i in range(self.size):
                self.tiles.append((self.x + i, self.y))
        else:
            for i in range(self.size):
                self.tiles.append((self.x, self.y + i))
    
    def is_hit(self, x, y):
        """Check if ship is hit at position (x, y)"""
        return (x, y) in self.tiles
    
    def take_damage(self, x, y):
        """Apply damage to ship, return True if hit"""
        if self.is_hit(x, y):
            self.health -= 1
            if self.size > 1:
                self.on_fire = True
                self.fire_duration = 2 
            return True
        return False
    
    def extinguish_fire(self):
        """Put out the fire on this ship"""
        self.on_fire = False
        self.fire_duration = 0
    
    def update_fire(self):
        """Update fire duration each turn"""
        if self.on_fire and self.fire_duration > 0:
            self.fire_duration -= 1
            if self.fire_duration <= 0:
                self.on_fire = False
    
    def is_sunk(self):
        """Check if ship is destroyed"""
        return self.health <= 0
    
    def get_accuracy_modifier(self):
        """Get accuracy modifier due to fire damage"""
        if self.on_fire:
            return 0.5 
        return 1.0  

# ================= ATTACK SYSTEM =================
def calculate_attack_targets(ship_hull, click_x, click_y, grid_size=20):
    """
    Calculate target tiles based on ship type
    Returns list of (x, y) tuples to attack
    """
    pattern = ATTACK_PATTERNS.get(ship_hull.upper(), ATTACK_PATTERNS["SUBMARINE"])
    targets = []
    
    attack_range = pattern["range"]
    num_attacks = pattern["attacks"]
    
    if num_attacks == 1:
        targets = [(click_x, click_y)]
    else:
        possible_targets = set()
        for dx in range(-attack_range, attack_range + 1):
            for dy in range(-attack_range, attack_range + 1):
                tx, ty = click_x + dx, click_y + dy
                if 0 <= tx < grid_size and 0 <= ty < grid_size:
                    if (tx, ty) != (click_x, click_y):  # Avoid center sometimes
                        possible_targets.add((tx, ty))
        
        if 0 <= click_x < grid_size and 0 <= click_y < grid_size:
            possible_targets.add((click_x, click_y))
        
        targets = random.sample(list(possible_targets), 
                               min(num_attacks, len(possible_targets)))
    
    return targets

# ================= BATTLE LOG =================
class BattleLog:
    """Manages battle log messages"""
    def __init__(self, max_entries=10):
        self.entries = []
        self.max_entries = max_entries
    
    def add_hit(self, attacker_player, ship_name, x, y):
        """Log a successful hit"""
        msg = f"P{attacker_player}: HIT {ship_name} at ({x},{y})"
        self.entries.append(msg)
        if len(self.entries) > self.max_entries:
            self.entries.pop(0)
    
    def add_miss(self, attacker_player, x, y):
        """Log a miss"""
        msg = f"P{attacker_player}: MISS at ({x},{y})"
        self.entries.append(msg)
        if len(self.entries) > self.max_entries:
            self.entries.pop(0)
    
    def add_sink(self, attacker_player, ship_name):
        """Log a ship sinking"""
        msg = f"P{attacker_player}: SANK {ship_name}!"
        self.entries.append(msg)
        if len(self.entries) > self.max_entries:
            self.entries.pop(0)
    
    def add_fire_extinguished(self, ship_name):
        """Log fire being put out"""
        msg = f"EXTINGUISHED: {ship_name} fire out"
        self.entries.append(msg)
        if len(self.entries) > self.max_entries:
            self.entries.pop(0)
    
    def get_entries(self):
        """Get all log entries"""
        return self.entries
    
    def clear(self):
        """Clear all entries"""
        self.entries = []

# ================= FLEET MANAGEMENT =================
def build_fleet(fleet_data):
    """Convert fleet data from WarShip_mainscript into Ship objects"""
    ships = []
    return ships

def find_ship_at_position(ships, x, y):
    """Find if there's a ship at grid position (x, y)"""
    for ship in ships:
        if ship.is_hit(x, y):
            return ship
    return None

def check_fleet_defeated(ships):
    """Check if all ships in fleet are sunk"""
    return all(ship.is_sunk() for ship in ships)
