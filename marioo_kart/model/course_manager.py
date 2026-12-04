"""Gestionnaire de l'avancement d'une course (tours, checkpoints et victoire)."""

class CourseManager:
    """Suit la progression des joueurs pendant la course et détermine le vainqueur.

    Attributes:
        total_laps: Nombre de tours à accomplir pour remporter la course.
        checkpoint_count: Nombre total de points de passage intermédiaires par tour.
        laps: Dictionnaire associant chaque player_id au nombre de tours complétés.
        next_checkpoint: Dictionnaire associant chaque player_id au numéro du prochain
            point de passage attendu.
        last_checkpoint: Dictionnaire associant chaque player_id au tuple
            (col, row, angle) de sa dernière position de sauvegarde valide.
        winner: Identifiant du joueur vainqueur, ou None tant que la course est en cours.
    """

    def __init__(self, total_laps=2, checkpoint_count=3):
        """Initialise les compteurs de tours et de points de passage de la course.

        Args:
            total_laps: Nombre de tours requis pour gagner (2 par défaut).
            checkpoint_count: Nombre de checkpoints à franchir par tour (3 par défaut).
        """
        
        self.total_laps = total_laps
        self.checkpoint_count = checkpoint_count
        self.laps = {}
        self.next_checkpoint = {}
        self.last_checkpoint = {}
        self.winner = None

    def add_player(self, player_id, col, row, angle=270):
        """Inscrit un joueur dans la course et enregistre sa position initiale de respawn.

        Args:
            player_id: Identifiant du joueur (1 ou 2).
            col: Indice de colonne de départ dans la grille.
            row: Indice de ligne de départ dans la grille.
            angle: Orientation initiale en degrés (270 par défaut).
        """
        self.laps[player_id] = 0
        self.next_checkpoint[player_id] = 1
        self.last_checkpoint[player_id] = (col, row, angle)

    def reach_checkpoint(self, player_id, checkpoint_id, col, row, angle=None):
        """Valide le franchissement d'un checkpoint s'il correspond à l'ordre attendu.

        Met également à jour la position de réapparition en cas de sortie de piste.

        Args:
            player_id: Identifiant du joueur franchissant le point de passage.
            checkpoint_id: Numéro du checkpoint atteint.
            col: Indice de colonne du checkpoint dans la grille.
            row: Indice de ligne du checkpoint dans la grille.
            angle: Orientation du kart au moment du passage, ou None pour conserver
                l'angle précédent.

        Returns:
            True si le checkpoint était bien le prochain attendu et a été validé,
            False sinon.
        """
        # Un checkpoint n'est validé que si c'est le suivant à franchir.
        if checkpoint_id != self.next_checkpoint[player_id]:
            return False
        self.next_checkpoint[player_id] += 1
        if angle is None:
            angle = self.last_checkpoint[player_id][2]
        self.last_checkpoint[player_id] = (col, row, angle)
        return True

    def cross_finish(self, player_id):
        """Traite le franchissement de la ligne d'arrivée par un joueur.

        Incrémente le compteur de tours uniquement si tous les checkpoints du tour
        ont été validés, puis déclare le vainqueur lorsque total_laps est atteint.

        Args:
            player_id: Identifiant du joueur traversant la ligne d'arrivée.

        Returns:
            True si un tour complet vient d'être validé, False si la course est déjà
            terminée ou si des checkpoints n'ont pas été franchis.
        """
        if self.winner is not None:
            return False
        if self.next_checkpoint[player_id] != self.checkpoint_count + 1:
            return False
        self.laps[player_id] += 1
        self.next_checkpoint[player_id] = 1
        if self.laps[player_id] >= self.total_laps:
            self.winner = player_id
        return True

    def get_respawn_position(self, player_id):
        """Retourne les coordonnées de réapparition du joueur après une sortie de piste.

        Args:
            player_id: Identifiant du joueur à replacer.

        Returns:
            Un tuple (col, row, angle) correspondant au départ ou au dernier
            checkpoint validé.
        """
        return self.last_checkpoint[player_id]
