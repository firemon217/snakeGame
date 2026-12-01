import pygame

from game_system import System
from Model.snake import GRID_SIZE, Snake, SnakeSegment
from Factory.apple_factory import AppleCreator
from Patterns.game_composite import GameGroup
from Controller.input_adapter import InputAdapter
from score_repository import JsonScoreRepository
from .game_memento import GameMemento

from Factory.snake_segment_factory import SnakeSegmentFactory
from Patterns.render_proxy import RenderProxy

from event_sourcing import (
    EventStore,
    GameEvent,
    EventReplayer,
    create_game_id
)

BOARD_BACKGROUND_COLOR = (0, 0, 0)


class GameFacade:
    """Упрощённый интерфейс для основных игровых подсистем."""

    def __init__(self, config=None, renderer=None):
        self.config = config
        self.renderer = renderer
        self.system = System()

        self.snake = Snake(renderer)
        self.apple_factory = AppleCreator()
        self.apple = RenderProxy(
            self.apple_factory.factory_method(renderer)
        )

        self.input_adapter = InputAdapter(self.snake)

        self.score_repository = JsonScoreRepository()
        self.score = 0
        self.best_score = self.score_repository.get_best_score()

        self.event_store = EventStore()
        self.game_id = create_game_id()
        self.score = 0

        self._record_event(
            "GameStarted",
            {
                "snake_positions": [
                    segment.position for segment in self.snake.segments
                ],
                "direction": self.snake.direction,
                "snake_length": self.snake.length,
                "apple_position": self.apple.position,
                "score": self.score
            }
        )

    def _record_event(self, event_type, data):
        """Создаёт и сохраняет игровое событие."""

        event = GameEvent(
            event_type=event_type,
            game_id=self.game_id,
            data=data
        )
        self.event_store.append(event)

    def handle_event(self, event):
        """Обрабатывает пользовательский ввод."""

        if event.type != pygame.KEYDOWN:
            return

        directions = {
            pygame.K_UP: (0, -1),
            pygame.K_DOWN: (0, 1),
            pygame.K_LEFT: (-1, 0),
            pygame.K_RIGHT: (1, 0)
        }

        new_direction = directions.get(event.key)

        if new_direction is None:
            return

        # Не записываем команду, если она противоположна движению.
        if new_direction == (
            -self.snake.direction[0],
            -self.snake.direction[1]
        ):
            return

        self.input_adapter.handle_event(event)

        if self.snake.next_direction == new_direction:
            self._record_event(
                "DirectionChanged",
                {"direction": new_direction}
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

        self.score = memento.score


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

    def update(self):
        """Обновляет состояние игровых объектов и записывает события."""

        old_positions = [
            segment.position for segment in self.snake.segments
        ]

        self.snake.move()

        new_positions = [
            segment.position for segment in self.snake.segments
        ]

        movement_data = {
            "snake_positions": new_positions,
            "direction": self.snake.direction,
            "next_direction": self.snake.next_direction,
            "snake_length": self.snake.length
        }

        # Если змейка столкнулась с собой, её состояние сбрасывается.
        if (
            len(old_positions) > 2
            and len(new_positions) == 1
            and new_positions[0] == (
                640 // 2 // GRID_SIZE * GRID_SIZE,
                480 // 2 // GRID_SIZE * GRID_SIZE
            )
        ):
            self._record_event("SnakeReset", movement_data)
        else:
            self._record_event("SnakeMoved", movement_data)

        if self.snake.get_head_position() == self.apple.position:
            self.snake.length += 1

            self.score += getattr(self.apple, "points", 1)

            if self.score > self.best_score:
                self.best_score = self.score
                self.score_repository.save_best_score(self.best_score)

            self.apple = self.apple.clone()
            self.apple.randomize_position()

            while self.apple.position in [
                segment.position for segment in self.snake.segments
            ]:
                self.apple.randomize_position()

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