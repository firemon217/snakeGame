
import pygame

from game_system import System
from View.renderers import PygameRenderer, NeonRenderer
from Patterns.game_facade import GameFacade
from Patterns.game_states import PlayingState
from Patterns.game_loop_template import GameLoopTemplate

SPEED = 20

class Game(GameLoopTemplate):
    """Основной класс игры."""

    def __init__(self, config=None):
        self.system = System()
        self.config = config

        self.facade = GameFacade(
            config,
            NeonRenderer()
        )

        self.state = PlayingState()

        self.saved_state = None

    def set_state(self, state):
        """Изменяет текущее состояние игры."""
        self.state = state

    def change_render_strategy(self, renderer):
        """Изменяет стратегию отрисовки."""
        self.facade.set_render_strategy(renderer)

    def tick(self):
        self.system.clock.tick(SPEED)

    def process_events(self):
        for event in pygame.event.get():

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_F1:
                    self.change_render_strategy(
                        PygameRenderer()
                    )
                    continue

                if event.key == pygame.K_F2:
                    self.change_render_strategy(
                        NeonRenderer()
                    )
                    continue

                if event.key == pygame.K_F5:
                    self.saved_state = self.facade.save_state()
                    continue

                # Снимок: восстановление.
                if event.key == pygame.K_F9:
                    self.facade.restore_from_event_log()
                    if self.saved_state is not None:
                        self.facade.restore_state(
                            self.saved_state
                        )
                    continue

            self.state.handle_event(self, event)

    def update_game(self):
        self.state.update(self)

    def update(self):
        """Запуск шаблонного игрового цикла."""
        self.run()
