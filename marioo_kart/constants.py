"""Constantes globales de configuration du jeu Marioo Kart.

Regroupe les paramètres de la fenêtre et de la grille, les constantes
physiques des véhicules, la palette de couleurs de l'interface ainsi que
les états de navigation du jeu.
"""

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60
TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12
CAR_ACCELERATION = 0.13
CAR_STEER_SPEED = 3.2
CAR_MAX_SPEED = 5.2
CAR_MAX_REVERSE_SPEED = 2.0
CAR_WIDTH = 38
CAR_HEIGHT = 52
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

class GameState:
    """Énumération des différents états possibles du jeu.

    Attributes:
        MENU: Écran d'accueil principal du jeu.
        SELECT_CIRCUIT: Écran de sélection du circuit avant le départ.
        RACING: État actif pendant le déroulement d'une course.
    """
    
    MENU = 'menu'
    SELECT_CIRCUIT = 'select_circuit'
    RACING = 'racing'
