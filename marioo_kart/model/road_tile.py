"""Définition des types de revêtements de piste et de leurs propriétés physiques.

Fournit la classe de base `RoadTile` (asphalte) ainsi que ses déclinaisons
(`HerbeTile`, `TerreTile`, `GlaceTile`, `VideTile`), chacune configurée avec
ses propres coefficients de traction, d'adhérence et de dérapage, ainsi que son
rendu procédural.
"""

import pygame
from constants import TILE_SIZE

class RoadTile:
    """Case de route standard offrant une traction maximale et une forte adhérence.

    Attributes:
        color: Couleur RVB de base de la tuile.
        traction: Coefficient multiplicateur d'accélération du véhicule sur ce sol.
        grip: Coefficient de correction latérale alignant la vitesse sur le cap du kart.
        drift_threshold: Seuil de vitesse latérale déclenchant l'état de dérapage.
        drift_friction: Taux de ralentissement appliqué lors d'un dérapage.
        col: Indice de colonne de la case dans la grille.
        row: Indice de ligne de la case dans la grille.
        block: Instance de Block posée sur cette case, ou None.
        sprite: Surface Pygame mise en cache pour le rendu de la tuile.
    """
    color = (83, 87, 100)
    traction = 1.0
    grip = 0.261
    drift_threshold = 1.0005
    drift_friction = 0.055

    def __init__(self, col, row, block=None):
        """Initialise une case de terrain aux coordonnées de grille données.

        Args:
            col: Indice de colonne dans la grille du circuit.
            row: Indice de ligne dans la grille du circuit.
            block: Bloc fonctionnel optionnel placé sur la case (None par défaut).
        """
        self.col = col
        self.row = row
        self.block = block
        self.sprite = None

    def get_sprite(self, tile_size=TILE_SIZE):
        """Génère ou récupère depuis le cache la texture Pygame de la case.

        Dessine un fond uni bordé et ajoute des motifs procéduraux déterministes
        selon le type de surface (brins d'herbe, cailloux, flocons ou repère de vide).

        Args:
            tile_size: Taille en pixels du côté de la tuile carrée (TILE_SIZE par défaut).

        Returns:
            Surface Pygame prête à être dessinée sur la carte ou la miniature.
        """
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
    """Case d'herbe ralentissant le véhicule avec une traction et une adhérence réduites."""
    color = (65, 151, 77)
    traction = 0.62
    grip = 0.1131
    drift_threshold = 0.4524
    drift_friction = 0.038

class TerreTile(RoadTile):
    """Case de terre offrant une trajectoire glissante et une accélération diminuée."""
    color = (161, 112, 65)
    traction = 0.55
    grip = 0.08265
    drift_threshold = 0.348
    drift_friction = 0.021

class GlaceTile(RoadTile):
    """Case de glace à très faible adhérence provoquant une glisse prolongée."""
    color = (157, 213, 233)
    traction = 0.30
    grip = 0.01566
    drift_threshold = 0.1392
    drift_friction = 0.003

class VideTile(RoadTile):
    """Case de vide hors-piste entraînant le renvoi du kart au dernier checkpoint."""
    color = (17, 19, 30)
    traction = 0.0
    grip = 0.0
    drift_threshold = 0.0
    drift_friction = 0.0
