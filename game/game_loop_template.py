
from abc import ABC, abstractmethod


class GameLoopTemplate(ABC):
    """Базовый класс с шаблонным алгоритмом игрового цикла."""

    def run(self):
        """Шаблонный метод игрового цикла."""

        while True:
            self.tick()
            self.process_events()
            self.update_game()

    @abstractmethod
    def tick(self):
        """Контроль скорости игрового цикла."""
        pass

    @abstractmethod
    def process_events(self):
        """Обработка игровых событий."""
        pass

    @abstractmethod
    def update_game(self):
        """Обновление игрового состояния."""
        pass
