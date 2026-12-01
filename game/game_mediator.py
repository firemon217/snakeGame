
class GameMediator:
    """Посредник для взаимодействия игровых объектов."""

    def __init__(self, snake, apple, event_manager=None):
        self.snake = snake
        self.apple = apple
        self.score = 0
        self.event_manager = event_manager

    def notify(self, sender, event):
        if sender == "snake" and event == "ate_apple":
            self._handle_apple_eaten()

    def _handle_apple_eaten(self):
        self.snake.length += 1

        self.score += getattr(self.apple, "points", 1)

        self.apple.randomize_position()

        snake_positions = [
            segment.position
            for segment in self.snake.segments
        ]

        while self.apple.position in snake_positions:
            self.apple.randomize_position()

        if self.event_manager:
            self.event_manager.notify(
                "apple_eaten",
                {"score": self.score}
            )

            self.event_manager.notify(
                "score_changed",
                {"score": self.score}
            )

    def get_score(self):
        return self.score
