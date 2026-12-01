WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_ACCELERATION = 0.18 
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_BRAKE = 0.24
CAR_MAX_SPEED = 5.5   
CAR_ROTATION_SPEED = 2.4  
CAR_MAX_REVERSE_SPEED = 2.0
DRIFT_LATERAL_THRESHOLD = 0.5  # vitesse latérale à partir de laquelle la voiture dérape
DRIFT_MIN_SPEED = 2.0

BOOST_VALUE = 4.0   # bonus de vitesse donné par un bloc boost
PLAYER_ID = 1       # un seul joueur pour l'instant
PLAYER_2_ID = 2 



class GameState:
    MENU = "menu"
    RACING = "racing"
    SELECT_CIRCUIT = "select_circuit"
    PAUSE = "pause"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
