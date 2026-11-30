import pygame
from constants import TILE_SIZE


class Tile:
    """Classe de base représentant une case du circuit et ses propriétés physiques."""

    def __init__(
        self,
        col: int,
        row: int,
        fill_color: tuple[int, int, int],
        border_color: tuple[int, int, int],
        traction: float,
        lateral_friction: float,
        linear_friction: float,
    ):
        self.col = col
        self.row = row
        self.block = None
        self.fill_color = fill_color
        self.border_color = border_color
        self.traction = traction
        self.lateral_friction = lateral_friction
        self.linear_friction = linear_friction
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill(self.fill_color)
        pygame.draw.rect(surface, self.border_color, surface.get_rect(), 2)
        self.sprite = surface
        return self.sprite


class RoadTile(Tile):
    """Route : traction élevée, difficile de déraper, frottements très importants en dérapage."""

    def __init__(self, col: int, row: int, color: tuple[int, int, int] = (80, 80, 90), block=None):
        super().__init__(
            col, row,
            fill_color=color,
            border_color=(60, 60, 70),
            traction=1.0,
            lateral_friction=0.45,
            linear_friction=0.985,
        )
        self.block = block


class HerbeTile(Tile):
    """Herbe : traction moyenne, facile de déraper, frottements importants en dérapage."""

    def __init__(self, col: int, row: int):
        super().__init__(
            col, row,
            fill_color=(50, 160, 60),
            border_color=(40, 130, 50),
            traction=0.55,
            lateral_friction=0.22,
            linear_friction=0.965,
        )


class TerreTile(Tile):
    """Terre : traction moyenne, très facile de déraper, frottements intermédiaires en dérapage."""

    def __init__(self, col: int, row: int):
        super().__init__(
            col, row,
            fill_color=(139, 90, 43),
            border_color=(110, 70, 30),
            traction=0.65,
            lateral_friction=0.10,
            linear_friction=0.980,
        )


class GlaceTile(Tile):
    """Glace : faible traction, difficile de ne pas déraper, presque aucun frottement en dérapage."""

    def __init__(self, col: int, row: int):
        super().__init__(
            col, row,
            fill_color=(175, 238, 238),
            border_color=(130, 210, 225),
            traction=0.20,
            lateral_friction=0.02,
            linear_friction=0.997,
        )


class VideTile(Tile):
    """Vide : téléporte la voiture au dernier point de passage avec une vitesse nulle."""

    def __init__(self, col: int, row: int):
        super().__init__(
            col, row,
            fill_color=(15, 15, 20),
            border_color=(30, 30, 40),
            traction=0.0,
            lateral_friction=0.0,
            linear_friction=0.0,
        )