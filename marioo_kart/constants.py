WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_ACCELERATION = 0.12 #0.05 de base
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_BRAKE = 0.18
CAR_MAX_SPEED = 5.5   # 5.0 de base 
CAR_ROTATION_SPEED = 3.5 # 3.0 de base 
CAR_MAX_REVERSE_SPEED = 2.0  # 2.0 de base 

BOOST_VALUE = 1.5   # bonus de vitesse donné par un bloc boost
PLAYER_ID = 1       # un seul joueur pour l'instant
PLAYER_2_ID = 2 



class GameState:
    MENU = "menu"
    RACING = "racing"
    SELECT_CIRCUIT = "select_circuit"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
