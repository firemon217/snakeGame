
class GameMemento:
    """Хранит снимок состояния игры."""

    def __init__(
        self,
        snake_positions,
        snake_length,
        direction,
        next_direction,
        apple_position,
        score
    ):
        self._snake_positions = tuple(snake_positions)
        self._snake_length = snake_length
        self._direction = direction
        self._next_direction = next_direction
        self._apple_position = apple_position
        self._score = score

    @property
    def snake_positions(self):
        return self._snake_positions

    @property
    def snake_length(self):
        return self._snake_length

    @property
    def direction(self):
        return self._direction

    @property
    def next_direction(self):
        return self._next_direction

    @property
    def apple_position(self):
        return self._apple_position

    @property
    def score(self):
        return self._score
