import pygame
import math
from constants import (
    CAR_WIDTH, WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel
from model.blocks import StartBlock, CheckpointBlock, BoostBlock, FinishBlock


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.skid_layer = pygame.Surface(screen.get_size(), pygame.SRCALPHA)

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.SELECT_CIRCUIT:
            self._draw_select_circuit(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.PAUSE:
            self.draw_pause_overlay()
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("SELECTIONNEZ CIRCUIT (Enter)", GameState.SELECT_CIRCUIT),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 160, y - 25, 320, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_select_circuit(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2
        title_surf = self.font.render("CHOISIR UN CIRCUIT", True, COLOR_ACCENT) 
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 140)))
        circuit_names = [c["name"] for c in model.available_circuits]
        for i, name in enumerate(circuit_names):
            y = 280 + i * 80 
            rect = pygame.Rect(cx - 160, y - 25, 320, 50)

            is_selected = (i == model.selected_circuit_index)  

            border_color = COLOR_ACCENT if is_selected else COLOR_PANEL_BORDER 
            text_color = COLOR_ACCENT if is_selected else COLOR_TEXT 
            border_width = 3 if is_selected else 1 

            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, border_color, rect, border_width, border_radius=8)
            
            display_text = f"> {name} <" if is_selected else name 
            text_surf = self.font.render(display_text, True, text_color)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))
            
        help_surf = self.font.render("Up/Down: Choisir | Enter: Jouer | ESC: Retour", True, COLOR_TEXT)
        self.screen.blit(help_surf, help_surf.get_rect(center=(cx, 550)))

    def _draw_racing(self, model: GameModel) -> None:
        if model.circuit is None:
            return

        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))
                self.draw_block(tile)

        for car in model.cars.values():     
            self.draw_skid_marks(car)
        for car in model.cars.values():    
            rotated_sprite, rect = car.get_rotated_sprite()
            self.screen.blit(rotated_sprite, rect)
        self.draw_race_info(model)

    def draw_block(self, tile) -> None:
        """Dessine une étiquette sur les cases qui contiennent un bloc."""
        block = tile.block
        if isinstance(block, StartBlock):
            color, label = (120, 120, 180), str(block.player_id)
        elif isinstance(block, CheckpointBlock):
            color, label = (50, 120, 220), "C" + str(block.checkpoint_id)
        elif isinstance(block, BoostBlock):
            color, label = (40, 180, 70), "B"
        elif isinstance(block, FinishBlock):
            color, label = (230, 160, 40), "F"
        else:
            return

        rect = pygame.Rect(tile.col * TILE_SIZE + 5,
                           tile.row * TILE_SIZE + 5,
                           TILE_SIZE - 10, TILE_SIZE - 10)
        pygame.draw.rect(self.screen, color, rect, border_radius=5)
        text = self.font.render(label, True, (255, 255, 255))
        self.screen.blit(text, text.get_rect(center=rect.center))

    def draw_race_info(self, model: GameModel) -> None:
        """Affiche les tours, checkpoints et éventuellement le vainqueur."""
        if model.race is None:
            return

        race = model.race

        # Création d'une surface semi-transparente (alpha = 130 sur 255)
        banner = pygame.Surface((WINDOW_WIDTH, 35), pygame.SRCALPHA)
        banner.fill((*COLOR_PANEL[:3], 130))  # 0 = invisible, 255 = opaque
        self.screen.blit(banner, (0, 0))

        info_p1 = (f"J1 (Rouge) - Tours : {race.laps[1]}/{race.total_laps}"
                   f" | CP : {len(race.checkpoints[1])}/{race.checkpoint_count}")
        text_p1 = self.font.render(info_p1, True, (255, 130, 130))
        self.screen.blit(text_p1, (10, 5))

        if 2 in race.laps:
            info_p2 = (f"J2 (Bleu) - Tours : {race.laps[2]}/{race.total_laps}"
                       f" | CP : {len(race.checkpoints[2])}/{race.checkpoint_count}")
            text_p2 = self.font.render(info_p2, True, (130, 190, 255))
            self.screen.blit(text_p2, (WINDOW_WIDTH // 2 + 10, 5))

        if race.winner is not None:
            message = self.font.render(
                f"JOUEUR {race.winner} GAGNANT !", True, COLOR_ACCENT)
            self.screen.blit(message, message.get_rect(
                center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))

    def draw_skid_marks(self, car) -> None:
        """Dessine les traces de dérapage sous la voiture; elles s'effacent avec le temps."""
        if not car.skid_marks:
            return
    
        self.skid_layer.fill((0, 0, 0, 0)) # film transparent
        wheel_offset = CAR_WIDTH * 0.35 # distance du centre aux roues
        half_length = 4 # demi-longueur d'un segment

        for mark in car.skid_marks:
            alpha = int(170 * mark.lifetime / mark.max_lifetime)
            rad = math.radians(mark.angle)
            fx, fy = -math.sin(rad), math.cos(rad) # direction avant
            sx, sy = -fy, fx # direction latérale
            for side in (-1, 1): # roue gauche et roue droite
                cx = mark.x + side * sx * wheel_offset
                cy = mark.y + side * sy * wheel_offset
                start = (cx - fx * half_length, cy - fy * half_length)
                end = (cx + fx * half_length, cy + fy * half_length)
                pygame.draw.line(self.skid_layer, (20, 20, 20, alpha), start, end, 3)

        self.screen.blit(self.skid_layer, (0, 0))

    def draw_pause_overlay(self) -> None:
        """Dessine un écran de pause semi-transparent avec un message."""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))   # 알파값 160 정도 (반투명)
        self.screen.blit(overlay, (0, 0))

        font = pygame.font.SysFont("arial", 48, bold=True)
        text = font.render("PAUSED - Press ESC to Resume", True, (255, 255, 255))
        text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        self.screen.blit(text, text_rect)
