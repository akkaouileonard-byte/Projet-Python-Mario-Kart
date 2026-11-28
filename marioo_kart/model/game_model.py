from constants import GameState, GRID_ROWS, GRID_COLS, TILE_SIZE, CAR_MAX_SPEED, BOOST_VALUE, PLAYER_ID
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile, HerbeTile, TerreTile, GlaceTile, VideTile 
from model.blocks import StartBlock, CheckpointBlock, BoostBlock, FinishBlock
from model.course_manager import CourseManager

# Correspondance entre les lettres du plan et les classes de tuiles
TILE_MAPPING = {
    "R": RoadTile,
    "H": HerbeTile,
    "T": TerreTile,
    "G": GlaceTile,
    "V": VideTile,
}

# Chaque circuit regroupe : son nom, son plan, sa case de départ (col, row)
# et la position de ses blocs sous forme de listes de cases (col, row).
CIRCUIT_1 = {
    "name": "Circuit 1 (Classic)",
    "layout": ["TTTRRRTTTRRRGGGG",
               "TTRRTRRTTTRTGGGG",
               "TRRRTTRRRTRVGGGG",
               "RRRVVVVVRRRVGVHH",
               "RRRGGGGVRRRVGRHH",
               "RRRVVVGVTTTVGRHH",
               "RRRTTVGVVVVVGVHH",
               "RRRRTVGGGGGGGVHH",
               "RRTRRVVVVVVVVVHH",
               "RRRRRRRRHHHHHHHH",
               "RRRRRRRRHHHHHHHH",
               "RRRRRRRRHHHHHHHH"],
    "start": (0, 11),
    "checkpoints": {
        1: [(3, 0), (4, 0), (5, 0)],   # route du haut
        2: [(9, 7)],                    # ligne de glace du bas
    },
    "boosts": [(0, 6), (1, 6), (2, 6)],
    "finish": [(col, 10) for col in range(8)],
}

CIRCUIT_2 = {
    "name": "Circuit 2 (Advance)",
    "layout": ["RRRRRRRRRRRRRRRR",
               "RHHHHHHHHHHHHHHR",
               "RHHHHHHHHHHHHHHR",
               "RHHHRRRRRRRRHHHR",
               "RHHHRHHHHHHRHHHR",
               "RHHHRHHHHHHRHHHR",
               "RHHHRHHHHHHRHHHR",
               "RHHHRRRRRRRRHHHR",
               "RHHHHHHHHHHHHHHR",
               "RHHHHHHHHHHHHHHR",
               "RRRRRRRRRRRRRRRR",
               "RRRRRRRRRRRRRRRR"],
    "start": (0, 11),
    "checkpoints": {
        1: [(col, 5) for col in range(0, 4)],     # côté gauche
        2: [(col, 5) for col in range(12, 16)],   # côté droit
    },
    "boosts": [(0, 3), (15, 7)],
    "finish": [(2, 9), (2, 10), (2, 11)],
}

class GameModel:
    """
    Gère l'état global, la logique et les entités principales du jeu.

    Attributes:
        - state (str): État actuel du jeu (ex. : menu, course en cours).
        - circuit (Circuit | None): Circuit chargé, ou None avant le chargement.
        - car (Car | None): Voiture du joueur, ou None avant son apparition.
        - available_circuits (list[dict]): Circuits proposés dans le menu.
        - selected_circuit_index (int): Indice du circuit sélectionné.
        - start_position (tuple[int, int]): Case de départ du circuit chargé.
        - race (CourseManager | None): Suivi de la course (tours, checkpoints).
        - previous_tile (tuple[int, int] | None): Dernière case traitée, pour ne déclencher un bloc qu'à l'entrée sur sa case.
    
    """
    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        self.available_circuits = [CIRCUIT_1, CIRCUIT_2] # ajouter les autres circuits ici si besoin
        self.selected_circuit_index: int = 0
        self.start_position: tuple[int, int] = (0, 11)
        self.race: CourseManager | None = None
        self.previous_tile = None

    def previous_circuit(self) -> None:
        # Sélectionne le circuit précédent (retour au dernier après le premier).
        self.selected_circuit_index = (self.selected_circuit_index - 1) % len(self.available_circuits)

    def next_circuit(self) -> None:
        # Sélectionne le circuit suivant (retour au premier après le dernier).
        self.selected_circuit_index = (self.selected_circuit_index + 1) % len(self.available_circuits)

    def load_circuit(self) -> None:
        # Construit le circuit sélectionné, place ses blocs et lance la course.
        config = self.available_circuits[self.selected_circuit_index]
        layout = config["layout"]
    
        grid = [
            [
                TILE_MAPPING[layout[row_idx][col_idx]](col=col_idx, row=row_idx) 
                for col_idx in range(GRID_COLS)
            ] 
            for row_idx in range(GRID_ROWS)
        ]

        self.place_blocks(grid, config)

        self.start_position = config["start"]
        self.circuit = Circuit(grid=grid) 
        start_col, start_row = self.start_position

        self.race = CourseManager(total_laps=2, checkpoint_count=len(config["checkpoints"]))
        self.race.add_player(PLAYER_ID, start_col, start_row)  # Ajoute le joueur 1 avec son ID et sa position de départ
        self.previous_tile = None
        self.spawn_car()

    def place_blocks(self, grid: list, config: dict) -> None:
        # Pose sur la grille les blocs décrits dans la configuration du circuit.
        start_col, start_row = config["start"]
        grid[start_row][start_col].block = StartBlock(PLAYER_ID)

        for checkpoint_id, cells in config["checkpoints"].items():
            for col, row in cells:
                grid[row][col].block = CheckpointBlock(checkpoint_id)

        for col, row in config["boosts"]:
            grid[row][col].block = BoostBlock(BOOST_VALUE)

        for col, row in config["finish"]:
            grid[row][col].block = FinishBlock()

    def spawn_car(self) -> None:
    # Crée et place la voiture sur sa case de départ.
        start_col, start_row = self.start_position
        self.car = Car(start_col, start_row)

    def update(self) -> None:
    # Met à jour la simulation du jeu à chaque image lorsque la course est active.
        if self.state != GameState.RACING or self.circuit is None:
            return
        if self.race.winner is not None:
            return

        self.car.update_position()
        tile = self.circuit.get_tile_at_pixel(self.car.x, self.car.y)

        # Sortie de la grille ou case de vide : retour au dernier checkpoint.
        if tile is None or isinstance(tile, VideTile):
            self.respawn_car()
            return

        # Un bloc ne se déclenche qu'à l'entrée sur sa case.
        current_tile = (tile.col, tile.row)
        if current_tile != self.previous_tile:
            self.previous_tile = current_tile
            self.handle_block(tile, PLAYER_ID)

    def handle_block(self, tile, player_id: int) -> None:
        # Déclenche l'effet du bloc de la case où la voiture vient d'entrer.
        block = tile.block

        if isinstance(block, CheckpointBlock):
            self.race.reach_checkpoint(
                player_id, block.checkpoint_id, tile.col, tile.row)
            print("Checkpoint", block.checkpoint_id, "validé")

        elif isinstance(block, BoostBlock):
            # Effet simple en attendant la physique définitive des voitures.
            self.car.speed = min(self.car.speed + block.boost_value,
                                 CAR_MAX_SPEED)
            print("BOOST !")

        elif isinstance(block, FinishBlock):
            if self.race.cross_finish(player_id):
                print("Tour validé :", self.race.laps[player_id])
                if self.race.winner is not None:
                    print("Victoire du joueur", self.race.winner)
            else:
                print("Checkpoints manquants !")

    def respawn_car(self, player_id: int = PLAYER_ID) -> None:
        # Replace la voiture au dernier checkpoint, à l'arrêt.
        col, row = self.race.get_respawn_position(player_id)
        self.car.x = col * TILE_SIZE + TILE_SIZE // 2
        self.car.y = row * TILE_SIZE + TILE_SIZE // 2
        self.car.speed = 0
        self.previous_tile = (col, row)