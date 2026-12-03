class Block:
    """Bloc que l'on peut placer sur une case du circuit."""

    def activate(self, car, course, col, row):
        return False


class StartBlock(Block):
    def __init__(self, player_id):
        self.player_id = player_id


class CheckpointBlock(Block):
    def __init__(self, checkpoint_id):
        self.checkpoint_id = checkpoint_id

    def activate(self, car, course, col, row):
        return course.reach_checkpoint(car.player_id, self.checkpoint_id,
                                       col, row, car.angle)


class BoostBlock(Block):
    def __init__(self, boost_value=1.5):
        self.boost_value = boost_value

    def activate(self, car, course, col, row):
        car.boost(self.boost_value)
        return True


class FinishBlock(Block):
    def activate(self, car, course, col, row):
        return course.cross_finish(car.player_id)
