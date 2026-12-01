import math
import pygame
from constants import (
    CAR_ACCELERATION, CAR_BRAKE, CAR_MAX_SPEED, CAR_MAX_REVERSE_SPEED,
    CAR_ROTATION_SPEED, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,
    DRIFT_LATERAL_THRESHOLD, DRIFT_MIN_SPEED
)


class Car:
    """Représente le kart sur le circuit et gère sa physique et son affichage.

    Attributes:
        x (float): Position horizontale du centre de la voiture en pixels.
        y (float): Position verticale du centre de la voiture en pixels.
        vx (float): Composante horizontale du vecteur vitesse.
        vy (float): Composante verticale du vecteur vitesse.
        angle (float): Orientation de la voiture en degrés (180.0 = vers le haut).
        current_traction (float): Traction du terrain sous la voiture.
        current_grip (float): Adhérence effective du terrain.
        drift_threshold (float): Vitesse latérale à partir de laquelle la voiture dérape.
        drift_friction (float): Frottement appliqué à l'avance pendant un dérapage.
        is_drifting (bool): True si la voiture dérape en ce moment.
        skid_marks (list[SkidMark]): Traces de dérapage encore visibles.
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
        self.is_drifting: bool = False
        self.skid_marks: list[SkidMark] = []

        self.color = color
        self.front_color = front_color
        self.sprite = self.build_sprite()

    def get_forward_vector(self) -> tuple[float, float]:
        """Retourne le vecteur unitaire pointant vers l'avant de la voiture."""
        rad = math.radians(self.angle)
        return -math.sin(rad), math.cos(rad)

    def accelerate(self) -> None:
        """Augmente la vitesse vers l'avant selon la traction du terrain."""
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
        """Limite la vitesse en marche avant et en marche arrière.

        La limite est "souple" : au-dessus du maximum, la vitesse n'est pas coupée
        net mais réduite de 1 % à chaque appel. Un boost peut donc dépasser le
        maximum un court instant, puis la voiture ralentit progressivement.
        """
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
        """Met à jour la vitesse et la position selon l'adhérence du terrain.

        La vitesse est séparée en une composante vers l'avant et une composante
        latérale (glissement). Le dérapage est détecté avant que l'adhérence
        ne réduise le glissement.
        """
        fx, fy = self.get_forward_vector()
        rx, ry = -fy, fx  # vecteur latéral (perpendiculaire à l'avant)

        # Décomposition de la vitesse : avance vs glissement latéral (dérapage)
        forward_speed = self.vx * fx + self.vy * fy
        lateral_speed = self.vx * rx + self.vy * ry

        self.is_drifting = (abs(lateral_speed) > DRIFT_LATERAL_THRESHOLD
                            and abs(forward_speed) > DRIFT_MIN_SPEED)

        # Application des frottements du terrain
        forward_speed *= linear_friction
        lateral_speed *= (1.0 - lateral_friction)

        # Recomposition du vecteur vitesse
        self.vx = forward_speed * fx + lateral_speed * rx
        self.vy = forward_speed * fy + lateral_speed * ry

        self.x += self.vx
        self.y += self.vy

        self.update_skid_marks()

    def update_skid_marks(self) -> None:
        """Ajoute une trace derrière la voiture si elle dérape, et retire les traces usées."""
        if self.is_drifting:
            fx, fy = self.get_forward_vector()
            back_x = self.x - fx * (CAR_HEIGHT // 2)
            back_y = self.y - fy * (CAR_HEIGHT // 2)
            self.skid_marks.append(SkidMark(back_x, back_y, self.angle))
        self.skid_marks = [mark for mark in self.skid_marks if mark.update()]

    def respawn(self, x: float, y: float) -> None:
        """Téléporte la voiture à une position donnée avec une vitesse nulle.

        Args:
            x (float): Nouvelle position horizontale en pixels.
            y (float): Nouvelle position verticale en pixels.
        """
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.is_drifting = False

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

class SkidMark:
    """Trace de dérapage laissée sur la piste, qui disparaît avec le temps.

    Attributes:
        x (float): Position horizontale de la trace en pixels.
        y (float): Position verticale de la trace en pixels.
        angle (float): Orientation de la voiture au moment de la trace (degrés).
        max_lifetime (int): Durée de vie initiale, en images.
        lifetime (int): Durée de vie restante, en images.
    """
    def __init__(self, x: float, y: float, angle: float, lifetime: int = 60):
        self.x = x
        self.y = y
        self.angle = angle
        self.max_lifetime = lifetime
        self.lifetime = lifetime
    def update(self) -> bool:
        """Fait vieillir la trace d'une image.
        
        Returns:
            bool: True si la trace est encore visible, False si elle doit être supprimée.
        """
        self.lifetime -= 1
        return self.lifetime > 0