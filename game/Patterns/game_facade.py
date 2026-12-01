
import pygame

from game_system import System
from game.Model.snake import GRID_SIZE, Snake, SnakeSegment
from factory.apple_factory import AppleCreator
from game.Patterns.game_composite import GameGroup
from factory.snake_segment_factory import SnakeSegmentFactory
from game.Patterns.render_proxy import RenderProxy

from game.Patterns.event_handlers import create_game_event_chain
from game.Patterns.game_mediator import GameMediator
from game.Patterns.game_memento import GameMemento

from game.Patterns.game_observer import (
    GameEventManager,
    ScoreObserver,
    GameLogObserver
)

BOARD_BACKGROUND_COLOR = (0, 0, 0)


class GameFacade:
    def __init__(self, config=None, renderer=None):
        self.config = config
        self.renderer = renderer
        self.system = System()

        self.snake = Snake(renderer)

        self.apple_factory = AppleCreator()
        self.apple = RenderProxy(
            self.apple_factory.factory_method(renderer)
        )

        self.event_handler = create_game_event_chain(self.snake)

        self.event_manager = GameEventManager()

        self.score_observer = ScoreObserver()
        self.log_observer = GameLogObserver()

        self.event_manager.subscribe(self.score_observer)
        self.event_manager.subscribe(self.log_observer)

        self.mediator = GameMediator(
            self.snake,
            self.apple,
            self.event_manager
        )

    def handle_event(self, event):
        """Передаёт событие цепочке обработчиков."""
        self.event_handler.handle(event)

    @property
    def score(self):
        return self.mediator.get_score()

    def update(self):
        """Обновляет игровое состояние."""

        self.snake.move()

        # Проверяем столкновение через посредника.
        if self.snake.get_head_position() == self.apple.position:
            self.mediator.notify("snake", "ate_apple")

        # Отрисовка игрового экрана.
        self.system.screen.fill(BOARD_BACKGROUND_COLOR)

        snake_group = GameGroup()

        for segment in self.snake.segments:
            snake_group.add(segment)

        flyweight = SnakeSegmentFactory.get_flyweight(
            self.system.screen,
            self.snake.body_color,
            GRID_SIZE,
            self.snake.renderer
        )

        snake_group.draw(flyweight)
        self.apple.draw(self.system.screen)

        pygame.display.update()

    # -------------------------------
    # Паттерн Снимок (Memento)
    # -------------------------------

    def save_state(self):
        """Создаёт снимок текущего состояния игры."""

        snake_positions = [
            segment.position
            for segment in self.snake.segments
        ]

        return GameMemento(
            snake_positions=snake_positions,
            snake_length=self.snake.length,
            direction=self.snake.direction,
            next_direction=self.snake.next_direction,
            apple_position=self.apple.position,
            score=self.score
        )

    def restore_state(self, memento):
        """Восстанавливает состояние игры из снимка."""

        self.snake.length = memento.snake_length

        self.snake.direction = memento.direction
        self.snake.next_direction = memento.next_direction

        self.snake.segments = [
            SnakeSegment(self.snake, position)
            for position in memento.snake_positions
        ]

        self.apple._game_object.position = (
            memento.apple_position
        )

        self.mediator.score = memento.score

        self.mediator.score = memento.score

        self.event_manager.notify(
            "state_restored",
            {"score": memento.score}
        )

    def set_render_strategy(self, renderer):
        """Устанавливает новую стратегию отрисовки."""

        self.renderer = renderer
        self.snake.renderer = renderer
        self.apple._game_object.renderer = renderer
