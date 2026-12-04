"""Blocs fonctionnels pouvant être placés sur les cases d'un circuit.

Implémente le patron polymorphique des éléments interactifs de la piste
(grille de départ, points de passage, accélérateurs et ligne d'arrivée).
"""

class Block:
    """Bloc que l'on peut placer sur une case du circuit."""

    def activate(self, car, course, col, row):
        """Déclenche l'effet du bloc lorsqu'une voiture passe sur la case.

        Args:
            car: Instance de Car traversant la case.
            course: Instance de CourseManager gérant la progression de la course.
            col: Indice de colonne de la case dans la grille.
            row: Indice de ligne de la case dans la grille.

        Returns:
            Toujours False pour un bloc générique sans effet.
        """
        return False


class StartBlock(Block):
    """Bloc marquant l'emplacement initial d'un joueur sur la grille de départ.

    Attributes:
        player_id: Identifiant du joueur assigné à cette position de départ.
    """
    def __init__(self, player_id):
        """Initialise un bloc de départ pour un joueur donné.

        Args:
            player_id: Identifiant du joueur (1 ou 2).
        """
        self.player_id = player_id


class CheckpointBlock(Block):
    """Bloc représentant un point de passage intermédiaire obligatoire sur le circuit.

    Attributes:
        checkpoint_id: Numéro d'ordre du point de passage.
    """
    def __init__(self, checkpoint_id):
        """Initialise un point de passage avec son numéro d'ordre.

        Args:
            checkpoint_id: Identifiant séquentiel du point de passage.
        """
        self.checkpoint_id = checkpoint_id

    def activate(self, car, course, col, row):
        """Enregistre le passage du véhicule sur ce point de contrôle auprès du gestionnaire.

        Args:
            car: Instance de Car franchissant le checkpoint.
            course: Instance de CourseManager suivant l'avancement des joueurs.
            col: Indice de colonne de la case du checkpoint.
            row: Indice de ligne de la case du checkpoint.

        Returns:
            True si le checkpoint est validé dans le bon ordre, False sinon.
        """
        return course.reach_checkpoint(car.player_id, self.checkpoint_id,
                                       col, row, car.angle)


class BoostBlock(Block):
    """Bloc d'accélération augmentant temporairement la vitesse d'un véhicule.

    Attributes:
        boost_value: Bonus de vitesse appliqué au véhicule lors du passage.
    """
    def __init__(self, boost_value=1.5):
        """Initialise un bloc accélérateur avec une valeur de poussée donnée.

        Args:
            boost_value: Incrément de vitesse appliqué au kart (1.5 par défaut).
        """
        self.boost_value = boost_value

    def activate(self, car, course, col, row):
        """Applique une accélération immédiate au véhicule qui traverse le bloc.

        Args:
            car: Instance de Car recevant le boost.
            course: Instance de CourseManager (non utilisée ici).
            col: Indice de colonne de la case.
            row: Indice de ligne de la case.

        Returns:
            Toujours True, indiquant que le boost a bien été activé.
        """
        car.boost(self.boost_value)
        return True


class FinishBlock(Block):
    """Bloc matérialisant la ligne d'arrivée et le comptage des tours."""
    def activate(self, car, course, col, row):
        """Notifie le gestionnaire de course qu'un véhicule franchit la ligne d'arrivée.

        Args:
            car: Instance de Car traversant la ligne.
            course: Instance de CourseManager validant le tour ou la victoire.
            col: Indice de colonne de la case.
            row: Indice de ligne de la case.

        Returns:
            True si le tour complet est validé, False si des checkpoints manquent.
        """
        return course.cross_finish(car.player_id)
