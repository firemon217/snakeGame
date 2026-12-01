
class GameMediator:
    """Посредник для взаимодействия игровых объектов."""

    def __init__(self, snake, apple):
        self.snake = snake
        self.apple = apple
        self.score = 0

    def notify(self, sender, event):
        """Получает события от игровых объектов."""

        if sender == "snake" and event == "ate_apple":
            self._handle_apple_eaten()

    def _handle_apple_eaten(self):
        """Обрабатывает поедание яблока."""

        self.snake.length += 1

        # Начисляем очки за яблоко.
        self.score += getattr(self.apple, "points", 1)

        # Перемещаем яблоко.
        self.apple.randomize_position()

        # Проверяем, чтобы яблоко не оказалось внутри змейки.
        snake_positions = [
            segment.position
            for segment in self.snake.segments
        ]

        while self.apple.position in snake_positions:
            self.apple.randomize_position()

    def get_score(self):
        """Возвращает текущий счёт."""
        return self.score
