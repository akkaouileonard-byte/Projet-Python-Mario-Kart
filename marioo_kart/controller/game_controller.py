import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, PLAYER_2_ID, PLAYER_ID,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:

        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.SELECT_CIRCUIT:
            self.handle_select_circuit_key(key)
        elif state == GameState.RACING:
            self.handle_racing_key(key)
        elif state == GameState.PAUSE:
            self.handle_pause_key(key)

    def handle_menu_key(self, key: int) -> None:
        if key == pygame.K_RETURN:
            self.model.state = GameState.SELECT_CIRCUIT
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_select_circuit_key(self, key: int) -> None:
        if key == pygame.K_UP or key == pygame.K_LEFT: 
            self.model.previous_circuit()
        elif key == pygame.K_DOWN or key == pygame.K_RIGHT: 
            self.model.next_circuit()
        elif key == pygame.K_RETURN: 
            self.model.load_circuit() 
            self.model.state = GameState.RACING 
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_racing_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            self.model.state = GameState.PAUSE

    def handle_pause_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            self.model.state = GameState.RACING
        elif key == pygame.K_q:
            self.quit()

    def update(self) -> None:
        if self.model.state != GameState.RACING:
            return

        p1_input = self.input_handler.get_inputs()
        p2_input = self.input_handler.get_p2_inputs()

        self.apply_input(self.model.cars[PLAYER_ID], p1_input)
        self.apply_input(self.model.cars[PLAYER_2_ID], p2_input)
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        if player_input['accelerate']:
            car.accelerate()
        if player_input['brake']:
            car.brake()
        if player_input['turn_right']:
            car.turn_right()
        if player_input['turn_left']:
            car.turn_left()

    def render(self) -> None:
        self.view.draw(self.model)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
