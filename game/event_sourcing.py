import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4


@dataclass
class GameEvent:
    """Игровое событие."""

    event_type: str
    game_id: str
    data: dict[str, Any] = field(default_factory=dict)


class EventStore:
    """Хранилище событий игры."""

    def __init__(self, file_path=None):
        self.file_path = (
            Path(file_path)
            if file_path
            else Path(__file__).with_name("game_events.jsonl")
        )

    def append(self, event: GameEvent):
        """Добавляет событие в журнал."""

        with self.file_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(
                {
                    "event_type": event.event_type,
                    "game_id": event.game_id,
                    "data": event.data
                },
                ensure_ascii=False
            ) + "\n")

    def get_events(self, game_id: str) -> list[GameEvent]:
        """Возвращает события указанной игровой сессии."""

        if not self.file_path.exists():
            return []

        events = []

        with self.file_path.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue

                item = json.loads(line)

                if item["game_id"] == game_id:
                    events.append(GameEvent(
                        event_type=item["event_type"],
                        game_id=item["game_id"],
                        data=item["data"]
                    ))

        return events


@dataclass
class GameSnapshot:
    """Состояние игры, полученное из журнала событий."""

    snake_positions: list[tuple[int, int]] = field(default_factory=list)
    direction: tuple[int, int] = (1, 0)
    next_direction: tuple[int, int] | None = None
    snake_length: int = 1
    apple_position: tuple[int, int] = (0, 0)
    score: int = 0


class EventReplayer:
    """Восстанавливает состояние игры из последовательности событий."""

    @staticmethod
    def replay(events: list[GameEvent]) -> GameSnapshot:
        snapshot = GameSnapshot()

        for event in events:
            data = event.data

            if event.event_type == "GameStarted":
                snapshot.snake_positions = [
                    tuple(position)
                    for position in data["snake_positions"]
                ]
                snapshot.direction = tuple(data["direction"])
                snapshot.next_direction = None
                snapshot.snake_length = data["snake_length"]
                snapshot.apple_position = tuple(data["apple_position"])
                snapshot.score = data["score"]

            elif event.event_type == "DirectionChanged":
                snapshot.next_direction = tuple(data["direction"])

            elif event.event_type in ("SnakeMoved", "SnakeReset"):
                snapshot.snake_positions = [
                    tuple(position)
                    for position in data["snake_positions"]
                ]
                snapshot.direction = tuple(data["direction"])
                snapshot.next_direction = (
                    tuple(data["next_direction"])
                    if data["next_direction"] is not None
                    else None
                )
                snapshot.snake_length = data["snake_length"]

            elif event.event_type == "AppleEaten":
                snapshot.apple_position = tuple(data["apple_position"])
                snapshot.snake_length = data["snake_length"]
                snapshot.score = data["score"]

        return snapshot


def create_game_id() -> str:
    """Создаёт уникальный идентификатор игровой сессии."""

    return str(uuid4())