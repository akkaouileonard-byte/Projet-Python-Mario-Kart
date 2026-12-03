class CourseManager:
    """Suit la progression des joueurs pendant la course."""

    def __init__(self, total_laps=2, checkpoint_count=3):
        self.total_laps = total_laps
        self.checkpoint_count = checkpoint_count
        self.laps = {}
        self.next_checkpoint = {}
        self.last_checkpoint = {}
        self.winner = None

    def add_player(self, player_id, col, row, angle=270):
        self.laps[player_id] = 0
        self.next_checkpoint[player_id] = 1
        self.last_checkpoint[player_id] = (col, row, angle)

    def reach_checkpoint(self, player_id, checkpoint_id, col, row, angle=None):
        # Un checkpoint n'est validé que si c'est le suivant à franchir.
        if checkpoint_id != self.next_checkpoint[player_id]:
            return False
        self.next_checkpoint[player_id] += 1
        if angle is None:
            angle = self.last_checkpoint[player_id][2]
        self.last_checkpoint[player_id] = (col, row, angle)
        return True

    def cross_finish(self, player_id):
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
        return self.last_checkpoint[player_id]
