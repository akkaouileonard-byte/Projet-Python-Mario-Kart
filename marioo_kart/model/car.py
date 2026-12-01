import math
import pygame
from constants import (
    CAR_ACCELERATION, CAR_BRAKE, CAR_MAX_SPEED, CAR_MAX_REVERSE_SPEED,
    CAR_ROTATION_SPEED, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE
)


class Car:
    """Représente le kart sur le circuit et gère sa physique et son affichage.

    Attributes:
        x (float): Position horizontale du centre de la voiture en pixels.
        y (float): Position verticale du centre de la voiture en pixels.
        vx (float): Composante horizontale du vecteur vitesse.
        vy (float): Composante verticale du vecteur vitesse.
        angle (float): Orientation de la voiture en degrés (180.0 = vers le haut).
        current_traction (float): Coefficient de traction du terrain sous la voiture.
        last_checkpoint (tuple[float, float]): Coordonnées (x, y) du dernier point sûr.
        sprite (pygame.Surface): Image de base de la voiture avec son marqueur avant.
    """

    def __init__(
        self,
        start_col: int,
        start_row: int,
        color: tuple[int, int, int] = (255, 0, 0),
        front_color: tuple[int, int, int] = (255, 160, 160),
    ):
        self.x = float(start_col * TILE_SIZE + TILE_SIZE // 2)
        self.y = float(start_row * TILE_SIZE + TILE_SIZE // 2)
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.angle: float = 180.0
        self.current_traction: float = 1.0
        self.color = color
        self.front_color = front_color
        self.sprite = self.build_sprite()

    def get_forward_vector(self) -> tuple[float, float]:
        """Retourne le vecteur unitaire pointant vers l'avant de la voiture."""
        rad = math.radians(self.angle)
        return -math.sin(rad), math.cos(rad)

    def accelerate(self) -> None:
        """Augmente la vitesse vers l'avant selon la traction du terrain, plafonnée à CAR_MAX_SPEED."""
        fx, fy = self.get_forward_vector()
        self.vx += fx * CAR_ACCELERATION * self.current_traction
        self.vy += fy * CAR_ACCELERATION * self.current_traction
        self._clamp_speed()

    def brake(self) -> None:
        """Freine ou passe en marche arrière selon la traction du terrain."""
        fx, fy = self.get_forward_vector()
        self.vx -= fx * CAR_BRAKE * self.current_traction
        self.vy -= fy * CAR_BRAKE * self.current_traction
        self._clamp_speed()

    def _clamp_speed(self) -> None:
        """Limite la vitesse maximale en marche avant et en marche arrière."""
        fx, fy = self.get_forward_vector()
        forward_speed = self.vx * fx + self.vy * fy
        base_limit = CAR_MAX_SPEED if forward_speed >= 0 else CAR_MAX_REVERSE_SPEED

        total_speed = math.hypot(self.vx, self.vy)
        max_limit = max(base_limit, total_speed * 0.99)
        if total_speed > max_limit:
            scale = max_limit / total_speed
            self.vx *= scale
            self.vy *= scale

    def turn_right(self) -> None:
        """Fait pivoter la voiture vers la droite."""
        self.angle += CAR_ROTATION_SPEED

    def turn_left(self) -> None:
        """Fait pivoter la voiture vers la gauche."""
        self.angle -= CAR_ROTATION_SPEED

    def update_position(self, lateral_friction: float = 0.85, linear_friction: float = 0.95) -> None:
        """Met à jour les coordonnées (x, y) en appliquant l'adhérence et les frottements du terrain."""
        fx, fy = self.get_forward_vector()
        rx, ry = -fy, fx  # Vecteur perpendiculaire (latéral)

        # Décomposition de la vitesse : avance vs glissement latéral (dérapage)
        forward_speed = self.vx * fx + self.vy * fy
        lateral_speed = self.vx * rx + self.vy * ry

        # Application des frottements du terrain
        forward_speed *= linear_friction
        lateral_speed *= (1.0 - lateral_friction)

        # Recomposition du vecteur vitesse
        self.vx = forward_speed * fx + lateral_speed * rx
        self.vy = forward_speed * fy + lateral_speed * ry

        self.x += self.vx
        self.y += self.vy

    def respawn(self) -> None:
        """Téléporte la voiture au dernier point de passage avec une vitesse nulle."""
        self.x, self.y = self.last_checkpoint
        self.vx = 0.0
        self.vy = 0.0

    def build_sprite(self) -> pygame.Surface:
        """Génère la surface graphique de la voiture avec son marqueur avant."""
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, self.color, (0, 0, CAR_WIDTH, CAR_HEIGHT), border_radius=5)

        front_height = int(CAR_HEIGHT * 0.25)
        margin = 4
        pygame.draw.rect(
            surf,
            self.front_color,
            (margin, CAR_HEIGHT - front_height - 5, CAR_WIDTH - 2 * margin, front_height),
            border_radius=1,
        )
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Pivote l'image de la voiture selon son angle actuel et recentre son rectangle."""
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
