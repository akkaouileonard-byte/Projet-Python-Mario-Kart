"""Vue graphique du jeu assurant le rendu des menus, du circuit, des karts et du HUD."""

import pygame
from constants import (WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
                       COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL,
                       COLOR_PANEL_BORDER, GameState)
from model.blocks import StartBlock, CheckpointBlock, BoostBlock, FinishBlock
from model.road_tile import RoadTile, VideTile

class GameView:
    """Gère l'affichage Pygame de l'ensemble des écrans et éléments visuels du jeu.

    Attributes:
        screen: Surface principale de la fenêtre Pygame sur laquelle dessiner.
        font: Police standard utilisée pour les titres de menus et boutons.
        small_font: Petite police utilisée pour les aides, marqueurs de blocs et labels.
        big_font: Grande police utilisée pour l'annonce du vainqueur en fin de course.
    """

    def __init__(self, screen):
        """Initialise la vue avec la surface d'affichage et les polices système.

        Args:
            screen: Surface Pygame principale créée par le contrôleur.
        """
        self.screen = screen
        self.font = pygame.font.SysFont('Arial', 22, bold=True)
        self.small_font = pygame.font.SysFont('Arial', 17)
        self.big_font = pygame.font.SysFont('Arial', 43, bold=True)

    def draw(self, model):
        """Efface l'écran et dessine la scène correspondant à l'état courant du modèle.

        Args:
            model: Instance de GameModel contenant l'état du jeu à afficher.
        """
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.SELECT_CIRCUIT:
            self._draw_select_circuit(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model):
        """Dessine l'écran d'accueil principal avec les options de démarrage et de sortie.

        Args:
            model: Instance de GameModel (conservée pour homogénéité d'interface).
        """
        cx = WINDOW_WIDTH // 2
        title = self.font.render('Mario Kart - Malick Urin Léonard', True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, 160)))

        options = ['SELECTIONNEZ CIRCUIT (Enter)', 'QUITTER (Escape)']
        for i, label in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 160, y - 25, 320, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=8)
            text = self.font.render(label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_select_circuit(self, model):
        """Dessine l'écran de sélection du circuit et met en valeur le choix actif.

        Args:
            model: Instance de GameModel fournissant la liste et l'indice des circuits.
        """
        cx = WINDOW_WIDTH // 2
        title = self.font.render('CHOISIR UN CIRCUIT', True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, 140)))

        for i, name in enumerate(model.circuit_names):
            y = 270 + i * 80
            rect = pygame.Rect(cx - 180, y - 25, 360, 50)
            selected = i == model.selected_circuit_index
            color = COLOR_ACCENT if selected else COLOR_PANEL_BORDER
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, color, rect, 3 if selected else 1, border_radius=8)
            label = f'> {name} <' if selected else name
            text = self.font.render(label, True, COLOR_ACCENT if selected else COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))

        help_text = self.small_font.render('Haut/Bas : choisir    Entree : jouer    Echap : retour', True, COLOR_TEXT)
        self.screen.blit(help_text, help_text.get_rect(center=(cx, 590)))

    def _draw_racing(self, model):
        """Dessine la piste, les vibreurs, les blocs, les karts et l'écran de victoire.

        Args:
            model: Instance de GameModel contenant le circuit actif, les karts et la course.
        """
        if model.circuit is None:
            return
        for row in model.circuit.grid:
            for tile in row:
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(sprite, (tile.col * TILE_SIZE, tile.row * TILE_SIZE))
                # Bordures rouges et blanches autour de la route, style kart.
                if type(tile) is RoadTile:
                    x, y = tile.col * TILE_SIZE, tile.row * TILE_SIZE
                    for dc, dr, a, b in [(-1, 0, (x, y), (x, y+TILE_SIZE)),
                                          (1, 0, (x+TILE_SIZE-1, y), (x+TILE_SIZE-1, y+TILE_SIZE)),
                                          (0, -1, (x, y), (x+TILE_SIZE, y)),
                                          (0, 1, (x, y+TILE_SIZE-1), (x+TILE_SIZE, y+TILE_SIZE-1))]:
                        other = model.circuit.get_tile(tile.col+dc, tile.row+dr)
                        if other is None or type(other) is not RoadTile:
                            pygame.draw.line(self.screen,
                                             (238, 74, 74) if (tile.col+tile.row)%2 else (245, 239, 220),
                                             a, b, 5)
                self.draw_block(tile)

        for car in model.cars:
            if car.drifting:
                pygame.draw.circle(self.screen, (255, 232, 128), (int(car.x), int(car.y)), 19, 2)
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)
            label = self.small_font.render('J' + str(car.player_id), True, (255,255,255))
            self.screen.blit(label, (int(car.x)-9, int(car.y)-43))
        self.draw_winner(model)

    def draw_block(self, tile):
        """Dessine l'indicateur visuel du bloc fonctionnel posé sur une case.

        Affiche le numéro de départ, l'identifiant du checkpoint, le chevron de
        boost ou le damier de la ligne d'arrivée selon le type de bloc.

        Args:
            tile: Instance de RoadTile dont l'attribut block doit être affiché.
        """
        block = tile.block
        x, y = tile.col * TILE_SIZE, tile.row * TILE_SIZE
        rect = pygame.Rect(x + 4, y + 4, TILE_SIZE - 8, TILE_SIZE - 8)
        if isinstance(block, StartBlock):
            pygame.draw.rect(self.screen, (75, 110, 178), rect, border_radius=8)
            label = str(block.player_id)
        elif isinstance(block, CheckpointBlock):
            pygame.draw.rect(self.screen, (53, 123, 236), rect, 4, border_radius=8)
            label = 'C' + str(block.checkpoint_id)
        elif isinstance(block, BoostBlock):
            pygame.draw.rect(self.screen, (36, 185, 87), rect, border_radius=8)
            label = '>>'
        elif isinstance(block, FinishBlock):
            for r in range(4):
                for c in range(4):
                    square = pygame.Rect(x + c*16, y + r*16, 16, 16)
                    pygame.draw.rect(self.screen, (245, 245, 245) if (r+c)%2 else (30, 30, 38), square)
            label = ''
        else:
            return
        if label:
            text = self.small_font.render(label, True, COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))

    def draw_winner(self, model):
        """Affiche un voile sombre et l'écran d'annonce du vainqueur si la course est finie.

        Args:
            model: Instance de GameModel contenant le gestionnaire de course (race).
        """
        race = model.race
        if race.winner is not None:
            dark = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            dark.fill((8, 10, 20, 170))
            self.screen.blit(dark, (0, 0))
            winner = self.big_font.render(f'JOUEUR {race.winner} GAGNE !', True, COLOR_ACCENT)
            restart = self.font.render('R : recommencer    Echap : circuits', True, COLOR_TEXT)
            self.screen.blit(winner, winner.get_rect(center=(WINDOW_WIDTH // 2, 320)))
            self.screen.blit(restart, restart.get_rect(center=(WINDOW_WIDTH // 2, 381)))
