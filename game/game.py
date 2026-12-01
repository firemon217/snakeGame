
import pygame

from game_system import System
from renderers import NeonRenderer
from game_facade import GameFacade

SPEED = 20


class Game:
    def __init__(self, config=None):
        self.system = System()
        self.config = config

        self.facade = GameFacade(
            config,
            NeonRenderer()
        )

        self.saved_state = None

    def handle_keys(self):
        for event in pygame.event.get():

            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_F5
            ):
                self.saved_state = self.facade.save_state()
                continue

            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_F9
            ):
                if self.saved_state is not None:
                    self.facade.restore_state(
                        self.saved_state
                    )
                continue

            self.facade.handle_event(event)

    def update(self):
        while True:
            self.system.clock.tick(SPEED)

            self.handle_keys()
            self.facade.update()
