# Battle System - How to Play

## Game Flow

1. **Ship Deployment Phase** (Player 1, then Player 2)
   - Click on the board to place ships
   - Press **R** to rotate ship orientation
   - Cannot place ships outside your deployment zone (left half for P1, right half for P2)

2. **Battle Phase** (Player 1 turn, then Player 2 turn)

## Battle Controls

### To Attack:
1. **Click on one of your own ships** to select it
   - Selected ship turns **GREEN**
   - Attack targets are automatically calculated based on ship type
   - **Red circles** appear on the board showing where you'll attack

2. **Press A** to execute the attack
   - Attack happens immediately
   - Damage is calculated with accuracy modifier (50% if ship is on fire)
   - Results appear in the BATTLE LOG

### Ship Attack Ranges:
- **Battleship** (3 tiles): Attacks 4 random tiles within range 3
- **Submarine** (1 tile): Attacks 1 direct tile
- **Cruiser/Destroyer** (2 tiles): Attacks 2 random tiles within range 2
- **Carrier** (3 tiles): Attacks 4 random tiles within range 3

## Fire Mechanic
- Ships with 2+ tiles catch fire when hit
- **On Fire** reduces accuracy to 50% (misses more often)
- Double-click to extinguish (costs your turn)

## Battle Log
- Shows last 8 battle events
- Displays: HIT, MISS, SANK events
- Each shows coordinates and ship names

## Visual Feedback
- **Yellow**: Healthy ship
- **Orange/Red**: Ship on fire
- **Gray**: Sunk ship
- **Green**: Currently selected ship
- **Red circles**: Attack targets
