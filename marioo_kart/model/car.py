import math
from pathlib import Path
import pygame
from constants import (CAR_ACCELERATION, CAR_STEER_SPEED, CAR_MAX_SPEED,
                       CAR_MAX_REVERSE_SPEED, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE)

class Car:
    """Voiture : commandes, vitesse et glissement sur le terrain."""

    def __init__(self, start_col, start_row, player_id=1, angle=270):
        self.player_id = player_id
        self.x = start_col * TILE_SIZE + TILE_SIZE / 2
        self.y = start_row * TILE_SIZE + TILE_SIZE / 2
        self.angle = float(angle)
        self.speed = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.acceleration = 0.0
        self.steering = 0
        self.drifting = False
        self.boost_timer = 0
        self.sprite = self.build_sprite()

    def accelerate(self):
        self.acceleration = CAR_ACCELERATION

    def brake(self):
        self.acceleration = -CAR_ACCELERATION

    def turn_left(self):
        self.steering = -1

    def turn_right(self):
        self.steering = 1

    def boost(self, value=1.5):
        self.boost_timer = 55
        self.speed = max(0.0, self.speed) + value
        self.speed = min(7.5, self.speed)

    def reset_position(self, col, row, angle=None):
        self.x = col * TILE_SIZE + TILE_SIZE / 2
        self.y = row * TILE_SIZE + TILE_SIZE / 2
        if angle is not None:
            self.angle = float(angle)
        self.speed = 0.0
        self.vx = self.vy = 0.0
        self.acceleration = 0.0
        self.steering = 0
        self.drifting = False
        self.boost_timer = 0

    def update_position(self, terrain):
        """La voiture peut pointer ailleurs que dans sa direction de déplacement."""
        max_speed = 7.5 if self.boost_timer > 0 else CAR_MAX_SPEED
        self.speed += self.acceleration * terrain.traction
        self.speed = max(-CAR_MAX_REVERSE_SPEED, min(max_speed, self.speed))
        # Résistance de l'air, même sans freinage.
        self.speed *= 0.992
        if abs(self.speed) < 0.015:
            self.speed = 0.0

        # En marche arrière, le braquage fait pivoter l'avant en sens inverse.
        if abs(self.speed) > 0.1:
            direction = 1 if self.speed > 0 else -1
            self.angle += self.steering * CAR_STEER_SPEED * direction * min(abs(self.speed) / 2, 1)
            self.angle %= 360

        a = math.radians(self.angle)
        forward_x, forward_y = -math.sin(a), math.cos(a)
        target_vx = forward_x * self.speed
        target_vy = forward_y * self.speed

        # Le terrain corrige plus ou moins vite la vitesse vers le cap du kart.
        self.vx += (target_vx - self.vx) * terrain.grip
        self.vy += (target_vy - self.vy) * terrain.grip

        lateral_speed = abs(self.vx * forward_y - self.vy * forward_x)
        self.drifting = abs(self.speed) > 0.4 and lateral_speed > terrain.drift_threshold
        if self.drifting:
            self.vx *= 1 - terrain.drift_friction
            self.vy *= 1 - terrain.drift_friction

        self.x += self.vx
        self.y += self.vy
        self.acceleration = 0.0
        self.steering = 0
        if self.boost_timer > 0:
            self.boost_timer -= 1

    def build_sprite(self):
        name = 'kart_rouge.png' if self.player_id == 1 else 'kart_bleu.png'
        filepath = Path(__file__).resolve().parent.parent / 'assets' / name
        if filepath.exists():
            return pygame.image.load(str(filepath)).convert_alpha()
        # Solution de secours en cas d'image absente.
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        color = (230, 60, 65) if self.player_id == 1 else (35, 155, 240)
        pygame.draw.rect(surf, color, (2, 2, CAR_WIDTH-4, CAR_HEIGHT-4), border_radius=8)
        return surf

    def get_rotated_sprite(self):
        sprite = pygame.transform.rotate(self.sprite, -self.angle)
        return sprite, sprite.get_rect(center=(int(self.x), int(self.y)))
