import pygame

from game_system import System
from Model.snake import GRID_SIZE, Snake, SnakeSegment
from Factory.apple_factory import AppleCreator
from Patterns.game_composite import GameGroup
from Controller.input_adapter import InputAdapter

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

        # Компоненты паттерна Event Sourcing.
        self.event_store = EventStore()
        self.game_id = create_game_id()
        self.score = 0

        # Записываем начальное состояние новой игры.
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

        # Проверяем, съела ли змейка яблоко.
        if self.snake.get_head_position() == self.apple.position:
            self.snake.length += 1
            self.score += getattr(self.apple, "points", 1)

            # Перемещаем яблоко в свободную клетку.
            self.apple.randomize_position()

            while self.apple.position in [
                segment.position for segment in self.snake.segments
            ]:
                self.apple.randomize_position()

            self._record_event(
                "AppleEaten",
                {
                    "apple_position": self.apple.position,
                    "snake_length": self.snake.length,
                    "score": self.score
                }
            )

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

    def restore_from_event_log(self):
        """Восстанавливает состояние игры из журнала событий."""

        events = self.event_store.get_events(self.game_id)

        if not events:
            return

        snapshot = EventReplayer.replay(events)

        if not snapshot.snake_positions:
            return

        self.snake.segments = [
            SnakeSegment(self.snake, position)
            for position in snapshot.snake_positions
        ]

        self.snake.length = snapshot.snake_length
        self.snake.direction = snapshot.direction
        self.snake.next_direction = snapshot.next_direction
        self.snake.position = snapshot.snake_positions[0]

        self.apple._game_object.position = snapshot.apple_position
        self.score = snapshot.score