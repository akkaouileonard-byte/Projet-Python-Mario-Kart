"""Gestionnaire des entrées clavier pour le pilotage multijoueur local.

Définit les correspondances de touches pour le Joueur 1 (clavier AZERTY ZQSD
et QWERTY WASD) et le Joueur 2 (flèches directionnelles).
"""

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
    """Lit l'état en temps réel des touches du clavier pour chaque joueur."""

    def get_inputs(self, player_id=1):
        """Retourne les commandes actives du joueur demandé à l'instant courant.

        Args:
            player_id: Identifiant du joueur (1 pour ZQSD/WASD, 2 pour les flèches).

        Returns:
            Un dictionnaire associant chaque action ('accelerate', 'brake',
            'turn_left', 'turn_right') à un booléen indiquant si elle est active.
        """
        keys = pygame.key.get_pressed()
        mapping = MAPPING_P1 if player_id == 1 else MAPPING_P2
        result = {'accelerate': False, 'brake': False,
                  'turn_left': False, 'turn_right': False}
        for key, action in mapping.items():
            if keys[key]:
                result[action] = True
        return result
