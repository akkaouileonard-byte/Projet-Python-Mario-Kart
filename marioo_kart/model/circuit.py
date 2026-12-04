"""Modèle représentant la grille d'un circuit et ses conversions en pixels."""

from constants import TILE_SIZE

class Circuit:
    """Représente la carte d'un circuit sous forme de grille 2D de cases de terrain.

    Attributes:
        grid: Matrice 2D (lignes x colonnes) d'instances de RoadTile.
        rows: Nombre de lignes de la grille du circuit.
        cols: Nombre de colonnes de la grille du circuit.
    """
    def __init__(self, grid):
        """Initialise un circuit à partir d'une grille de cases.

        Args:
            grid: Liste de listes contenant les cases (RoadTile) du circuit.
        """
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col, row):
        """Retourne la case située aux coordonnées de grille demandées.

        Args:
            col: Indice de colonne dans la grille.
            row: Indice de ligne dans la grille.

        Returns:
            L'instance de RoadTile correspondante, ou None si les coordonnées
            sont hors des limites du circuit.
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px, py):
        """Retourne la case située sous une position exprimée en pixels.

        Args:
            px: Coordonnée horizontale en pixels.
            py: Coordonnée verticale en pixels.

        Returns:
            L'instance de RoadTile sous le point (px, py), ou None si hors grille.
        """
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self):
        """Calcule la largeur totale du circuit en pixels.

        Returns:
            Largeur en pixels égale à cols * TILE_SIZE.
        """
        return self.cols * TILE_SIZE

    def pixel_height(self):
        """Calcule la hauteur totale du circuit en pixels.

        Returns:
            Hauteur en pixels égale à rows * TILE_SIZE.
        """
        return self.rows * TILE_SIZE
