"""Modèle physique et graphique d'un véhicule (kart) en course."""

import math
from pathlib import Path
import pygame
from constants import (CAR_ACCELERATION, CAR_STEER_SPEED, CAR_MAX_SPEED,
                       CAR_MAX_REVERSE_SPEED, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE)

class Car:
    """Représente un kart piloté par un joueur et gère sa physique de déplacement.

    Attributes:
        player_id: Identifiant du joueur propriétaire du kart (1 ou 2).
        x: Coordonnée horizontale du centre du véhicule en pixels.
        y: Coordonnée verticale du centre du véhicule en pixels.
        angle: Orientation du kart en degrés (0° vers le bas, 270° vers la droite).
        speed: Vitesse longitudinale courante du véhicule.
        vx: Composante horizontale du vecteur vitesse réel en pixels par image.
        vy: Composante verticale du vecteur vitesse réel en pixels par image.
        acceleration: Accélération appliquée sur l'image courante.
        steering: Direction de braquage (-1 gauche, 0 neutre, 1 droite).
        drifting: Indique si le kart est actuellement en phase de dérapage.
        boost_timer: Compteur d'images restantes pour l'effet d'accélération (boost).
        sprite: Surface Pygame contenant l'apparence de base du kart.
    """

    def __init__(self, start_col, start_row, player_id=1, angle=270):
        """Initialise un kart au centre d'une case de départ avec une orientation donnée.

        Args:
            start_col: Indice de colonne de départ dans la grille.
            start_row: Indice de ligne de départ dans la grille.
            player_id: Identifiant du joueur (1 pour rouge, 2 pour bleu).
            angle: Angle initial du kart en degrés (270 par défaut).
        """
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
        """Applique une accélération vers l'avant pour l'image courante."""
        self.acceleration = CAR_ACCELERATION

    def brake(self):
        """Applique un freinage ou une accélération en marche arrière pour l'image courante."""
        self.acceleration = -CAR_ACCELERATION

    def turn_left(self):
        """Commande un braquage des roues vers la gauche pour l'image courante."""
        self.steering = -1

    def turn_right(self):
        """Commande un braquage des roues vers la droite pour l'image courante."""
        self.steering = 1

    def boost(self, value=1.5):
        """Active une poussée temporaire de vitesse maximale et instantanée.

        Args:
            value: Bonus de vitesse ajouté immédiatement au kart (plafonné à 7.5).
        """
        self.boost_timer = 55
        self.speed = max(0.0, self.speed) + value
        self.speed = min(7.5, self.speed)

    def reset_position(self, col, row, angle=None):
        """Replace le kart au centre d'une case et annule toute vitesse et inertie.

        Args:
            col: Indice de colonne de destination dans la grille.
            row: Indice de ligne de destination dans la grille.
            angle: Nouvelle orientation en degrés, ou None pour conserver l'angle actuel.
        """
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
        """Calcule la nouvelle position, l'orientation et le dérapage selon le terrain.

        Intègre la traction, l'adhérence latérale, la résistance de l'air,
        l'inversion de direction en marche arrière et la décroissance du boost.

        Args:
            terrain: Instance de RoadTile fournissant les coefficients physiques
                (traction, grip, drift_threshold, drift_friction).
        """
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
        """Charge le sprite PNG du kart depuis assets/ ou génère un rectangle de secours.

        Returns:
            Surface Pygame représentant le kart orienté à 0° (vers le bas).
        """
        name = 'kart_rouge.png' if self.player_id == 1 else 'kart_bleu.png'
        filepath = Path(__file__).resolve().parent.parent / 'assets' / name
        if filepath.exists():
            image = pygame.image.load(str(filepath))
            if pygame.display.get_surface() is not None:
                return image.convert_alpha()
            return image
            #return pygame.image.load(str(filepath)).convert_alpha()
        # Solution de secours en cas d'image absente.
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        color = (230, 60, 65) if self.player_id == 1 else (35, 155, 240)
        pygame.draw.rect(surf, color, (2, 2, CAR_WIDTH-4, CAR_HEIGHT-4), border_radius=8)
        return surf

    def get_rotated_sprite(self):
        """Retourne le sprite pivoté selon l'angle courant et son rectangle centré.

        Returns:
            Un tuple (sprite, rect) prêt à être affiché sur l'écran avec blit().
        """
        sprite = pygame.transform.rotate(self.sprite, -self.angle)
        return sprite, sprite.get_rect(center=(int(self.x), int(self.y)))
