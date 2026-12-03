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
    """Circuit, deux joueurs et progression de la course."""

    def __init__(self):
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
        self.selected_circuit_index = (self.selected_circuit_index - 1) % len(self.available_circuits)

    def next_circuit(self):
        self.selected_circuit_index = (self.selected_circuit_index + 1) % len(self.available_circuits)

    def load_circuit(self):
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
        col, row, angle = self.race.get_respawn_position(player_id)
        car = self.cars[player_id - 1]
        car.reset_position(col, row, angle)
        self.previous_tiles[player_id] = (col, row)
