
from abc import ABC, abstractmethod


class Observer(ABC):
    """Интерфейс наблюдателя."""

    @abstractmethod
    def update(self, event, data):
        pass


class GameEventManager:
    """Субъект, управляющий подписчиками."""

    def __init__(self):
        self._observers = []

    def subscribe(self, observer):
        """Добавляет наблюдателя."""
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer):
        """Удаляет наблюдателя."""
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event, data=None):
        """Уведомляет всех подписчиков."""
        for observer in self._observers:
            observer.update(event, data)


class ScoreObserver(Observer):
    """Наблюдатель за игровым счётом."""

    def __init__(self):
        self.score = 0

    def update(self, event, data):
        if event in ("score_changed", "state_restored"):
            self.score = data["score"]


class GameLogObserver(Observer):
    """Наблюдатель за игровыми событиями."""

    def update(self, event, data):
        if event == "apple_eaten":
            print("Змейка съела яблоко!")

        elif event == "score_changed":
            print(f"Текущий счёт: {data['score']}")

        elif event == "state_restored":
            print("Состояние игры восстановлено.")
