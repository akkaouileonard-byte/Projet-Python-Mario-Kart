"""Suite de tests unitaires vérifiant la logique de course, les blocs et les circuits."""

import unittest
from model.course_manager import CourseManager
from model.game_model import GameModel, CIRCUIT_BLOCKS
from model.blocks import StartBlock, CheckpointBlock, BoostBlock, FinishBlock


class TestCourse(unittest.TestCase):
    """Cas de test pour la progression des tours, les blocs interactifs et le respawn."""

    def test_checkpoints_dans_ordre(self):
        """Vérifie la validation séquentielle des checkpoints, le comptage des tours et la victoire."""
        course = CourseManager(total_laps=2, checkpoint_count=3)
        course.add_player(1, 5, 10)
        course.add_player(2, 5, 9)
        self.assertFalse(course.cross_finish(1))
        self.assertFalse(course.reach_checkpoint(1, 2, 2, 2))
        self.assertEqual(course.next_checkpoint[1], 1)
        for number in (1, 2, 3):
            self.assertTrue(course.reach_checkpoint(1, number, 2, 2))
        self.assertFalse(course.reach_checkpoint(1, 3, 2, 2))
        self.assertTrue(course.cross_finish(1))
        self.assertEqual(course.laps[1], 1)
        self.assertEqual(course.laps[2], 0)
        self.assertFalse(course.cross_finish(1))
        for number in (1, 2, 3):
            course.reach_checkpoint(1, number, 4, 4)
        self.assertTrue(course.cross_finish(1))
        self.assertEqual(course.winner, 1)

    def test_blocs(self):
        """Vérifie l'activation des blocs CheckpointBlock, BoostBlock et FinishBlock."""
        class FakeCar:
            """Simulacre minimal de véhicule utilisé pour isoler le test des blocs."""

            player_id = 1
            angle = 270

            def __init__(self):
                """Initialise la valeur de boost reçue à zéro."""
                self.boost_value = 0

            def boost(self, value):
                """Enregistre la valeur du boost appliqué par le bloc."""
                self.boost_value = value
        car = FakeCar()
        course = CourseManager(total_laps=1, checkpoint_count=1)
        course.add_player(1, 1, 2)
        self.assertTrue(CheckpointBlock(1).activate(car, course, 3, 4))
        self.assertFalse(CheckpointBlock(1).activate(car, course, 3, 4))
        self.assertTrue(BoostBlock(1.5).activate(car, course, 3, 4))
        self.assertEqual(car.boost_value, 1.5)
        self.assertTrue(FinishBlock().activate(car, course, 5, 6))
        self.assertEqual(course.winner, 1)

    def test_circuits(self):
        """Vérifie le chargement de tous les circuits et le placement de leurs blocs."""
        model = GameModel()
        for i in range(len(model.available_circuits)):
            model.selected_circuit_index = i
            model.load_circuit()
            self.assertEqual(len(model.cars), 2)
            config = CIRCUIT_BLOCKS[i]
            for pid, (c, r, _) in enumerate(config['starts'], 1):
                self.assertIsInstance(model.circuit.get_tile(c, r).block, StartBlock)
            for number, positions in enumerate(config['checkpoints'], 1):
                for c, r in positions:
                    self.assertIsInstance(model.circuit.get_tile(c, r).block, CheckpointBlock)
            for c, r in config['finish']:
                self.assertIsInstance(model.circuit.get_tile(c, r).block, FinishBlock)

    def test_retour_checkpoint(self):
        """Vérifie que le respawn replace le kart au dernier checkpoint avec une vitesse nulle."""
        model = GameModel()
        model.load_circuit()
        car = model.cars[0]
        model.race.reach_checkpoint(1, 1, 13, 6, 180)
        car.x = -20
        car.speed = 4
        model.respawn_car(1)
        self.assertEqual((car.x, car.y), (13*64+32, 6*64+32))
        self.assertEqual((car.speed, car.vx, car.vy), (0, 0, 0))


if __name__ == '__main__':
    unittest.main()
