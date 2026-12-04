"""Point d'entrée principal du jeu de course 2D Marioo Kart."""

import pygame
from controller.game_controller import GameController


def main():
    """Initialise Pygame, lance la boucle principale du jeu et ferme proprement l'application."""
    
    pygame.init()
    pygame.display.set_caption("Projet Python - Jeu de course 2D")

    controller = GameController()
    controller.run()

    pygame.quit()


if __name__ == "__main__":
    main()
