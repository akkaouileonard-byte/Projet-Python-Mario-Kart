"""Modèle central du jeu gérant la sélection des circuits, les véhicules et la course.

Définit également les grilles des circuits disponibles (`LAYOUT_MALICK_1`,
`LAYOUT_CLASSIC_2`) ainsi que le placement de leurs blocs fonctionnels
(`CIRCUIT_BLOCKS`).
"""

from constants import GameState, GRID_ROWS, GRID_COLS
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile, HerbeTile, TerreTile, GlaceTile, VideTile
from model.blocks import StartBlock, CheckpointBlock, BoostBlock, FinishBlock
from model.course_manager import CourseManager

LAYOUT_MALICK_1 = [
    'TTTRRRTTTRRRGGGG',
    'TTRRTRRTTTRTGGGG',
    'TRRRTTRRRTRVGGGG',
    'RRRVVVVVRRRVGVHH',
    'RRRGGGGVRRRVGRHH',
    'RRRVVVGVTTTVGRHH',
    'RRRTTVGVVVVVGVHH',
    'RRRRTVGGGGGGGVHH',
    'RRTRRVVVVVVVVVHH',
    'RRRRRRRRHHHHHHHH',
    'RRRRRRRRHHHHHHHH',
    'RRRRRRRRHHHHHHHH',
]
LAYOUT_CLASSIC_2 = [
    'HHHHHHHHHHHHHHHH',
    'HRRRRRRGGGRRRRRH',
    'HRRRRRRGGGRRRRRH',
    'HRRHHHHHHHHHHRRH',
    'HRRHHHTTTTHHHRRH',
    'HRRHHHTVVTHHHTTH',
    'HRRHHHTVVTHHHTTH',
    'HRRHHHTTTTHHHRRH',
    'HRRHHHHHHHHHHRRH',
    'HRRRRRRRRRRRRRRH',
    'HRRRRRRRRRRRRRRH',
    'HHHHHHHHHHHHHHHH',
]


# Chaque entrée comprend deux départs, 3 points de passage et une arrivée.
# Les checkpoints couvrent la largeur utile de la piste.
CIRCUIT_BLOCKS = [
    {
            'starts': [(1, 10, 180), (2, 10, 180)],
            'finish': [(1, 9), (2, 9)],
            'checkpoints': [[(1, 4), (2, 4)], [(13, 6), (14, 6)]],
            'boosts': [(11, 9), (10, 9)],
    },
    {
        'starts': [(0, 8, 180), (1, 8, 180)],
        'finish': [(0, 7), (1, 7), (2, 7), (3, 7)],
        'checkpoints': [[(0, 4), (1, 4), (2, 4)], [(14, 6),(15, 6)]],
        'boosts': [(13, 9), (13, 10),(13, 11)],
    },
]

class GameModel:
    """Centralise l'état global du jeu, le circuit actif, les deux karts et la course.

    Attributes:
        state: État courant de navigation du jeu (valeur issue de GameState).
        circuit: Instance de Circuit actuellement chargée, ou None avant le départ.
        available_circuits: Liste des matrices ASCII représentant les circuits disponibles.
        circuit_names: Noms affichables associés à chaque circuit disponible.
        selected_circuit_index: Indice du circuit actuellement sélectionné dans le menu.
        cars: Liste des instances de Car engagées dans la course.
        car: Référence au kart du joueur 1 (conservée pour compatibilité).
        race: Instance de CourseManager suivant les tours et checkpoints.
        previous_tiles: Dictionnaire mémorisant les dernières coordonnées (col, row)
            occupées par chaque joueur pour détecter les changements de case.
        elapsed_frames: Compteur d'images écoulées depuis le lancement de la course.
    """

    def __init__(self):
        """Initialise le modèle dans l'état menu avec la liste des circuits disponibles."""
        self.state = GameState.MENU
        self.circuit = None
        self.available_circuits = [LAYOUT_CLASSIC_2, LAYOUT_MALICK_1]
        self.circuit_names = ['Classic', 'Custom']
        self.selected_circuit_index = 0
        self.cars = []
        self.car = None  # Ancien nom conservé pour faciliter l'intégration.
        self.race = None
        self.previous_tiles = {1: None, 2: None}
        self.elapsed_frames = 0

    def previous_circuit(self):
        """Sélectionne le circuit précédent dans la liste de manière circulaire."""
        self.selected_circuit_index = (self.selected_circuit_index - 1) % len(self.available_circuits)

    def next_circuit(self):
        """Sélectionne le circuit suivant dans la liste de manière circulaire."""
        self.selected_circuit_index = (self.selected_circuit_index + 1) % len(self.available_circuits)

    def load_circuit(self):
        """Construit la grille du circuit sélectionné, place ses blocs et initialise les karts."""
        layout = self.available_circuits[self.selected_circuit_index]
        mapping = {'R': RoadTile, 'H': HerbeTile, 'T': TerreTile,
                   'G': GlaceTile, 'V': VideTile}
        grid = [[mapping[layout[row][col]](col, row)
                 for col in range(GRID_COLS)] for row in range(GRID_ROWS)]
        config = CIRCUIT_BLOCKS[self.selected_circuit_index]
        for player_id, (col, row, _) in enumerate(config['starts'], start=1):
            grid[row][col].block = StartBlock(player_id)
        for cp_id, positions in enumerate(config['checkpoints'], start=1):
            for col, row in positions:
                grid[row][col].block = CheckpointBlock(cp_id)
        for col, row in config['boosts']:
            grid[row][col].block = BoostBlock(1.5)
        for col, row in config['finish']:
            grid[row][col].block = FinishBlock()

        self.circuit = Circuit(grid)
        self.race = CourseManager(total_laps=2, checkpoint_count=len(config['checkpoints']))
        self.cars = []
        for player_id, (col, row, angle) in enumerate(config['starts'], start=1):
            self.race.add_player(player_id, col, row, angle)
            self.cars.append(Car(col, row, player_id, angle))
        self.car = self.cars[0]
        self.previous_tiles = {1: None, 2: None}
        self.elapsed_frames = 0

    def update(self):
        """Fait avancer la simulation d'une image pour chaque véhicule en course.

        Met à jour la physique des karts, détecte les sorties de piste ou chutes
        dans le vide, et déclenche l'activation des blocs lors d'un changement de case.
        """
        if self.state != GameState.RACING or self.circuit is None or self.race.winner is not None:
            return
        self.elapsed_frames += 1
        for car in self.cars:
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            if tile is None or isinstance(tile, VideTile):
                self.respawn_car(car.player_id)
                continue
            car.update_position(tile)
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            if tile is None or isinstance(tile, VideTile):
                self.respawn_car(car.player_id)
                continue
            current_tile = (tile.col, tile.row)
            if current_tile != self.previous_tiles[car.player_id]:
                self.previous_tiles[car.player_id] = current_tile
                self.handle_block(tile, car)

    def handle_block(self, tile, car):
        """Active le bloc fonctionnel présent sur une case lorsque le kart y entre.

        Args:
            tile: Instance de RoadTile sur laquelle le véhicule vient d'arriver.
            car: Instance de Car concernée par le passage sur la case.
        """
        block = tile.block
        if block is None:
            return

        # C'est le bloc qui décide de ce qu'il fait.
        activated = block.activate(car, self.race, tile.col, tile.row)
        if activated and isinstance(block, CheckpointBlock):
            print(f'Joueur {car.player_id} : checkpoint {block.checkpoint_id}')
        elif activated and isinstance(block, FinishBlock):
            print(f'Joueur {car.player_id} : tour {self.race.laps[car.player_id]}')
            if self.race.winner is not None:
                print(f'Victoire du joueur {self.race.winner} !')

    def respawn_car(self, player_id):
        """Replace le véhicule d'un joueur sur son dernier point de sauvegarde valide.

        Args:
            player_id: Identifiant du joueur à replacer sur la piste.
        """
        col, row, angle = self.race.get_respawn_position(player_id)
        car = self.cars[player_id - 1]
        car.reset_position(col, row, angle)
        self.previous_tiles[player_id] = (col, row)
