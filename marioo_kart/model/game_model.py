from constants import (
    GameState, GRID_ROWS, GRID_COLS, TILE_SIZE,
    CAR_MAX_SPEED, BOOST_VALUE, PLAYER_ID, PLAYER_2_ID, CAR_MAX_REVERSE_SPEED
)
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

# Chaque circuit regroupe : son nom, son plan, ses cases de départ (col, row)
# et la position de ses blocs sous forme de listes de cases (col, row).
CIRCUIT_1 = {
    "name": "Circuit 1 (Classic)",
    "layout": [
        "TTTRRRTTTRRRGGGG",
        "TTRRTRRTTTRTGGGG",
        "TRRRTTRRRTRVGGGG",
        "RRRVVVVVRRRVGVHH",
        "RRRGGGGVRRRVGVHH",
        "RRRVVVGVTTTVGVHH",
        "RRRTTVGVVVVVGRTT",
        "RRRRTVGGGGGGGVTT",
        "RRTRRVVVVVVVVVTT",
        "RRRRRRRRHHHHHHHH",
        "RRRRRRRRHHHHHHHH",
        "RRRRRRRRHHHHHHHH",
    ],
    "start": (0, 11),
    "start2": (1, 11),
    "checkpoints": {
        1: [(3, 0), (3, 1), (3, 2), (2, 4)],  # route du haut
        2: [(13, 9), (13, 10), (13,11)],      # ligne de glace du bas
    },
    "boosts": [(1, 6), (2, 6)],
    "finish": [(9, 9), (9, 10), (9, 11)],
}

CIRCUIT_2 = {
    "name": "Circuit 2 (Boucle)",
    "layout": [
        "HHHHHHHHHHHHHHHH",
        "HRRRRRRRRRRRRRRH",
        "HRRRRRRRRRRRRRRH",
        "HRRRHHHHHHHHHRRH",
        "HRRRHRRRRRRRHRRH",
        "HRRRHRRRRRRRHRRH",
        "HRRRHRRRRRRRHRRH",
        "HRRRHHHHHHHHHRRH",
        "HRRRRRRRRRRRRRRH",
        "HRRRRRRRRRRRRRRH",
        "HHHHHHHHHHHHHHHH",
        "HHHHHHHHHHHHHHHH",
    ],
    "start": (2, 9),     
    "start2": (3, 9), 
    "checkpoints": {
        1: [(col, 5) for col in range(1, 4)],
        2: [(col, 5) for col in range(13, 15)],
    },
    "boosts": [(1, 2), (14, 8)],                
    "finish": [(4, 8), (4, 9)],       
}

CIRCUIT_3 = {
    "name": "Circuit 3 (Glacier)",
    "layout": [
        "HHHHHHHHHHHHHHHH",
        "HGGGGGGGGGGGGGHH",
        "HGGGGGGGGGGGGGHH",
        "HGGRRRRRRRRGGGHH",
        "HGGRGGGGGGGRGGHH",
        "HGGRGGGGGGGRGGHH",
        "HGGRGGGGGGGRGGHH",
        "HGGRRRRRRRRGGGHH",
        "HGGGGGGGGGGGGGHH",
        "HGGGGGGGGGGGGGHH",
        "HGGGGGGGGGGGGGHH",
        "HHHHHHHHHHHHHHHH",
    ],
    "start": (3, 3),
    "start2": (4, 3),
    "checkpoints": {
        1: [(5, 3), (6, 3), (7, 3)],          # 시작 도로
        2: [(5, 5), (6, 5)],                  # 중앙 빙판
        3: [(5, 7), (6, 7), (7, 7)],          # 후반 도로
    },
    "boosts": [(4, 5), (9, 5)],
    "finish": [(3, 7), (4, 7)],
}

class GameModel:
    """
    Gère l'état global, la logique et les entités principales du jeu.

    Attributes:
        state (str): État actuel du jeu (ex. : menu, course en cours).
        circuit (Circuit | None): Circuit chargé, ou None avant le chargement.
        cars (dict[int, Car]): Dictionnaire associant chaque identifiant joueur à sa voiture.
        previous_tiles (dict[int, tuple[int, int] | None]): Dernière case traitée pour chaque joueur.
        available_circuits (list[dict]): Circuits proposés dans le menu.
        selected_circuit_index (int): Indice du circuit sélectionné.
        start_position (tuple[int, int]): Case de départ du joueur 1 sur le circuit chargé.
        race (CourseManager | None): Suivi de la course (tours, checkpoints).
    """

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: dict[int, Car] = {}
        self.previous_tiles: dict[int, tuple[int, int] | None] = {}
        self.available_circuits = [CIRCUIT_1, CIRCUIT_2, CIRCUIT_3]
        self.selected_circuit_index: int = 0
        self.start_position: tuple[int, int] = (0, 11)
        self.race: CourseManager | None = None

    def get_player_car(self, player_id: int = PLAYER_ID) -> Car | None:
        """Retourne la voiture associée à l'identifiant du joueur."""
        return self.cars.get(player_id)

    def previous_circuit(self) -> None:
        """Sélectionne le circuit précédent (retour au dernier après le premier)."""
        self.selected_circuit_index = (self.selected_circuit_index - 1) % len(self.available_circuits)

    def next_circuit(self) -> None:
        """Sélectionne le circuit suivant (retour au premier après le dernier)."""
        self.selected_circuit_index = (self.selected_circuit_index + 1) % len(self.available_circuits)

    def load_circuit(self) -> None:
        """Construit le circuit sélectionné, place ses blocs et crée les voitures."""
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
        start2_col, start2_row = config.get("start2", (start_col + 1, start_row))

        self.race = CourseManager(total_laps=2, checkpoint_count=len(config["checkpoints"]))
        self.race.add_player(PLAYER_ID, start_col, start_row)
        self.race.add_player(PLAYER_2_ID, start2_col, start2_row)

        self.previous_tiles = {PLAYER_ID: None, PLAYER_2_ID: None}
        self.cars = {
            PLAYER_ID: Car(start_col, start_row, color=(255, 0, 0), front_color=(255, 160, 160)),
            PLAYER_2_ID: Car(start2_col, start2_row, color=(30, 120, 255), front_color=(160, 210, 255)),
        }

    def place_blocks(self, grid: list, config: dict) -> None:
        """Pose sur la grille les blocs décrits dans la configuration du circuit."""
        start_col, start_row = config["start"]
        grid[start_row][start_col].block = StartBlock(PLAYER_ID)

        start2_col, start2_row = config.get("start2", (start_col + 1, start_row))
        grid[start2_row][start2_col].block = StartBlock(PLAYER_2_ID)

        for checkpoint_id, cells in config["checkpoints"].items():
            for col, row in cells:
                grid[row][col].block = CheckpointBlock(checkpoint_id)

        for col, row in config["boosts"]:
            grid[row][col].block = BoostBlock(BOOST_VALUE)

        for col, row in config["finish"]:
            grid[row][col].block = FinishBlock()

    def update(self) -> None:
        """Met à jour la simulation de chaque voiture lorsque la course est active."""
        if self.state != GameState.RACING or self.circuit is None or not self.cars:
            return
        if self.race.winner is not None:
            return

        for player_id, car in self.cars.items():
            # 1. Lecture du terrain actuel sous cette voiture
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            if tile is None or isinstance(tile, VideTile):
                self.respawn_car(player_id)
                continue

            # 2. Application des propriétés du terrain et mise à jour de sa position
            car.current_traction = tile.traction
            car.update_position(
                lateral_friction=tile.lateral_friction,
                linear_friction=tile.linear_friction,
            )

            # 3. Vérification de la nouvelle case après déplacement (Vide ou bloc)
            new_tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            if new_tile is None or isinstance(new_tile, VideTile):
                self.respawn_car(player_id)
                continue

            current_tile = (new_tile.col, new_tile.row)
            if current_tile != self.previous_tiles[player_id]:
                self.previous_tiles[player_id] = current_tile
                self.handle_block(new_tile, player_id)

    def handle_block(self, tile, player_id: int) -> None:
        """Déclenche l'effet du bloc de la case où la voiture vient d'entrer."""
        block = tile.block
        car = self.cars[player_id]

        if isinstance(block, CheckpointBlock):
            self.race.reach_checkpoint(
                player_id, block.checkpoint_id, tile.col, tile.row
            )
            print(f"Joueur {player_id} - Checkpoint {block.checkpoint_id} validé")

        elif isinstance(block, BoostBlock):
            fx, fy = car.get_forward_vector()

            # Produit scalaire : positif si la voiture avance, négatif si elle recule
            forward_speed = car.vx * fx + car.vy * fy
            direction = -1.0 if forward_speed < -0.1 else 1.0

            car.vx += fx * block.boost_value * direction
            car.vy += fy * block.boost_value * direction

            # Plafond de survitesse (différent selon marche avant ou arrière)
            base_max = CAR_MAX_SPEED if direction > 0 else CAR_MAX_REVERSE_SPEED
            boost_max_speed = base_max * 1.6
            speed = (car.vx ** 2 + car.vy ** 2) ** 0.5
            if speed > boost_max_speed:
                scale = boost_max_speed / speed
                car.vx *= scale
                car.vy *= scale

            print(f"Joueur {player_id} - BOOST !")

        elif isinstance(block, FinishBlock):
            if self.race.cross_finish(player_id):
                print(f"Joueur {player_id} - Tour validé : {self.race.laps[player_id]}")
                if self.race.winner is not None:
                    print("Victoire du joueur", self.race.winner)
            else:
                print(f"Joueur {player_id} - Checkpoints manquants !")

    def respawn_car(self, player_id: int = PLAYER_ID) -> None:
        """Replace la voiture du joueur au dernier checkpoint validé, avec une vitesse nulle."""
        car = self.cars[player_id]
        col, row = self.race.get_respawn_position(player_id)
        car.x = float(col * TILE_SIZE + TILE_SIZE // 2)
        car.y = float(row * TILE_SIZE + TILE_SIZE // 2)
        car.vx = 0.0
        car.vy = 0.0
        self.previous_tiles[player_id] = (col, row)