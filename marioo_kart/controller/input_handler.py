import pygame

MAPPING_P1 = {
    pygame.K_z: 'accelerate', pygame.K_w: 'accelerate',
    pygame.K_s: 'brake', pygame.K_q: 'turn_left', pygame.K_a: 'turn_left',
    pygame.K_d: 'turn_right',
}
MAPPING_P2 = {
    pygame.K_UP: 'accelerate', pygame.K_DOWN: 'brake',
    pygame.K_LEFT: 'turn_left', pygame.K_RIGHT: 'turn_right',
}

class InputHandler:
    def get_inputs(self, player_id=1):
        keys = pygame.key.get_pressed()
        mapping = MAPPING_P1 if player_id == 1 else MAPPING_P2
        result = {'accelerate': False, 'brake': False,
                  'turn_left': False, 'turn_right': False}
        for key, action in mapping.items():
            if keys[key]:
                result[action] = True
        return result
