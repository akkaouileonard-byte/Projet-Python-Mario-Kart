import pygame


MAPPING_1 = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:   "brake",
    pygame.K_LEFT:   "turn_left",
    pygame.K_RIGHT:  "turn_right",
}

MAPPING_2 = {
    pygame.K_z:     "accelerate",
    pygame.K_s:   "brake",
    pygame.K_q:   "turn_left",
    pygame.K_d:  "turn_right",
}


class InputHandler:

    def __init__(self):
        self.mapping_1 = MAPPING_1
        self.mapping_2 = MAPPING_2

    def get_inputs(self) -> dict:
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping_1.values()}

        for key, action in self.mapping_1.items():
            if keys[key]:
                p[action] = True

        return p

    def get_p2_inputs(self) -> dict:
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping_2.values()}

        for key, action in self.mapping_2.items():
            if keys[key]:
                p[action] = True
    
        return p
