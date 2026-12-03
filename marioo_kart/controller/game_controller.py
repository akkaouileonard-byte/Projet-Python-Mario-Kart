import sys
import pygame
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler

class GameController:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Mario Kart - Malick Urin Léonard')
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key):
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
        if self.model.state != GameState.RACING or self.model.race.winner is not None:
            return
        for car in self.model.cars:
            self.apply_input(car, self.input_handler.get_inputs(car.player_id))
        self.model.update()

    def apply_input(self, car, commands):
        if commands['accelerate']:
            car.accelerate()
        if commands['brake']:
            car.brake()
        if commands['turn_left']:
            car.turn_left()
        if commands['turn_right']:
            car.turn_right()

    def render(self):
        self.view.draw(self.model)

    def quit(self):
        self.running = False
        pygame.quit()
        sys.exit()
