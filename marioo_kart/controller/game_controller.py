"""Contrôleur principal gérant la boucle de jeu, les entrées et la coordination MVC."""

import sys
import pygame
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler

class GameController:
    """Orchestre le déroulement du jeu entre le modèle, la vue et les entrées clavier.

    Attributes:
        screen: Surface principale de la fenêtre Pygame.
        clock: Horloge Pygame servant à réguler la fréquence d'images (FPS).
        model: Instance de GameModel contenant l'état et la logique du jeu.
        view: Instance de GameView chargée du rendu graphique à l'écran.
        input_handler: Gestionnaire lisant l'état continu des touches clavier.
        running: Booléen indiquant si la boucle principale est en cours d'exécution.
    """

    def __init__(self):
        """Initialise la fenêtre Pygame, le modèle, la vue et le gestionnaire d'entrées."""
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Mario Kart - Malick Urin Léonard')
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self):
        """Exécute la boucle principale du jeu jusqu'à sa fermeture."""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self):
        """Traite la file d'événements Pygame (fermeture de fenêtre et appuis de touches)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key):
        """Gère les actions ponctuelles liées à l'appui d'une touche selon l'état du jeu.

        Args:
            key: Code de la touche Pygame pressée (ex. pygame.K_RETURN, pygame.K_ESCAPE).
        """
        state = self.model.state
        if state == GameState.MENU:
            if key == pygame.K_RETURN:
                self.model.state = GameState.SELECT_CIRCUIT
            elif key == pygame.K_ESCAPE:
                self.quit()
        elif state == GameState.SELECT_CIRCUIT:
            if key in (pygame.K_UP, pygame.K_LEFT):
                self.model.previous_circuit()
            elif key in (pygame.K_DOWN, pygame.K_RIGHT):
                self.model.next_circuit()
            elif key == pygame.K_RETURN:
                self.model.load_circuit()
                self.model.state = GameState.RACING
            elif key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU
        elif state == GameState.RACING:
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.SELECT_CIRCUIT
            elif key == pygame.K_r:
                self.model.load_circuit()

    def update(self):
        """Met à jour les commandes des véhicules et fait avancer la simulation d'une image."""
        if self.model.state != GameState.RACING or self.model.race.winner is not None:
            return
        for car in self.model.cars:
            self.apply_input(car, self.input_handler.get_inputs(car.player_id))
        self.model.update()

    def apply_input(self, car, commands):
        """Applique les commandes de pilotage d'un joueur à son véhicule.

        Args:
            car: Instance de Car à piloter.
            commands: Dictionnaire de booléens pour les actions ('accelerate', 'brake',
                'turn_left', 'turn_right').
        """
        if commands['accelerate']:
            car.accelerate()
        if commands['brake']:
            car.brake()
        if commands['turn_left']:
            car.turn_left()
        if commands['turn_right']:
            car.turn_right()

    def render(self):
        """Demande à la vue de dessiner l'état courant du modèle à l'écran."""
        self.view.draw(self.model)

    def quit(self):
        """Arrête proprement la boucle de jeu, ferme Pygame et quitte le programme."""
        self.running = False
        pygame.quit()
        sys.exit()
