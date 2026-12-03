import pygame
from constants import TILE_SIZE

class RoadTile:
    """Route : bonne traction et forte adhérence."""
    color = (83, 87, 100)
    traction = 1.0
    grip = 0.261
    drift_threshold = 1.0005
    drift_friction = 0.055

    def __init__(self, col, row, block=None):
        self.col = col
        self.row = row
        self.block = block
        self.sprite = None

    def get_sprite(self, tile_size=TILE_SIZE):
        if self.sprite is not None and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill(self.color)
        pygame.draw.rect(surface, tuple(max(0,c-12) for c in self.color), surface.get_rect(), 1)
        # Petits détails graphiques déterministes (sans images externes).
        if isinstance(self, HerbeTile):
            for i in range(5):
                x = (self.col * 19 + i * 27 + 9) % tile_size
                y = (self.row * 23 + i * 17 + 13) % tile_size
                pygame.draw.line(surface, (98, 182, 91), (x, y), (x + 3, y - 5), 2)
        elif isinstance(self, TerreTile):
            for i in range(5):
                x = (self.col * 13 + i * 17 + 9) % tile_size
                y = (self.row * 29 + i * 11 + 12) % tile_size
                pygame.draw.circle(surface, (185, 140, 88), (x, y), 2)
        elif isinstance(self, GlaceTile):
            for i in range(3):
                x = (self.col * 17 + i * 19 + 10) % tile_size
                y = (self.row * 13 + i * 21 + 10) % tile_size
                pygame.draw.line(surface, (238, 251, 255), (x-4, y), (x+4, y), 2)
                pygame.draw.line(surface, (238, 251, 255), (x, y-4), (x, y+4), 2)
        elif isinstance(self, VideTile):
            pygame.draw.circle(surface, (42, 44, 66), (tile_size//2, tile_size//2), 3)
        self.sprite = surface
        return self.sprite

class HerbeTile(RoadTile):
    """Herbe : traction et adhérence moyennes."""
    color = (65, 151, 77)
    traction = 0.62
    grip = 0.1131
    drift_threshold = 0.4524
    drift_friction = 0.038

class TerreTile(RoadTile):
    """Terre : trajectoire glissante et traction réduite."""
    color = (161, 112, 65)
    traction = 0.55
    grip = 0.08265
    drift_threshold = 0.348
    drift_friction = 0.021

class GlaceTile(RoadTile):
    """Glace : très faible traction, glisse prolongée."""
    color = (157, 213, 233)
    traction = 0.30
    grip = 0.01566
    drift_threshold = 0.1392
    drift_friction = 0.003

class VideTile(RoadTile):
    """Vide : renvoi au dernier point de passage."""
    color = (17, 19, 30)
    traction = 0.0
    grip = 0.0
    drift_threshold = 0.0
    drift_friction = 0.0
