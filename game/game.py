
import pygame

from game_system import System
from renderers import NeonRenderer
from game_facade import GameFacade

from game_states import PlayingState


SPEED = 20


class Game:
    def __init__(self, config=None):
        self.system = System()
        self.config = config

        self.facade = GameFacade(
            config,
            NeonRenderer()
        )

        # Паттерн Состояние.
        self.state = PlayingState()

        # Сохранённый снимок игры.
        self.saved_state = None

    def set_state(self, state):
        """Изменяет текущее состояние игры."""
        self.state = state

    def handle_keys(self):
        for event in pygame.event.get():

            # Сохранение состояния (Memento).
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_F5
            ):
                self.saved_state = self.facade.save_state()
                print("Игра сохранена.")
                continue

            # Восстановление состояния (Memento).
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_F9
            ):
                if self.saved_state is not None:
                    self.facade.restore_state(
                        self.saved_state
                    )
                continue

            # Передача события текущему состоянию.
            self.state.handle_event(self, event)

    def update(self):
        while True:
            self.system.clock.tick(SPEED)

            self.handle_keys()

            # Поведение зависит от текущего состояния.
            self.state.update(self)
