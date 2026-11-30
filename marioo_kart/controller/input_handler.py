import pygame


MAPPING = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:   "brake",
    pygame.K_LEFT:   "turn_left",
    pygame.K_RIGHT:  "turn_right",
}


class InputHandler:

    def __init__(self):
        self.mapping = MAPPING

    def get_inputs(self) -> dict:
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping.values()}

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True

        return p

    def get_p2_inputs(self) -> dict[str, bool]:
        """Lit les touches ZQSD pour le joueur 2 (compatible clavier AZERTY)."""
        keys = pygame.key.get_pressed()
        return {
            "accelerate": keys[pygame.K_z],
            "brake": keys[pygame.K_s],
            "turn_left": keys[pygame.K_q],
            "turn_right": keys[pygame.K_d],
        }
