
from abc import ABC, abstractmethod
import pygame


class GameState(ABC):
    """Базовый интерфейс состояния игры."""

    @abstractmethod
    def handle_event(self, game, event):
        pass

    @abstractmethod
    def update(self, game):
        pass


class PlayingState(GameState):
    """Состояние активной игры."""

    def handle_event(self, game, event):
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_p
        ):
            game.set_state(PausedState())
            print("Игра приостановлена.")
            return

        game.facade.handle_event(event)

    def update(self, game):
        game.facade.update()


class PausedState(GameState):
    """Состояние паузы."""

    def handle_event(self, game, event):
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_p
        ):
            game.set_state(PlayingState())
            print("Игра продолжена.")
            return

        # Во время паузы разрешаем закрыть игру.
        if (
            event.type == pygame.QUIT
            or (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_ESCAPE
            )
        ):
            game.facade.handle_event(event)

    def update(self, game):
        # Во время паузы игровое состояние не обновляется.
        pass
