import json
from abc import ABC, abstractmethod
from pathlib import Path


class ScoreRepository(ABC):
    """Абстрактный репозиторий для работы с рекордами."""

    @abstractmethod
    def get_best_score(self) -> int:
        """Возвращает лучший результат."""
        pass

    @abstractmethod
    def save_best_score(self, score: int) -> None:
        """Сохраняет новый лучший результат."""
        pass


class JsonScoreRepository(ScoreRepository):
    """Репозиторий, хранящий рекорд в JSON-файле."""

    def __init__(self, file_path=None):
        self.file_path = (
            Path(file_path)
            if file_path is not None
            else Path(__file__).with_name("scores.json")
        )

    def get_best_score(self) -> int:
        """Читает лучший результат из JSON."""

        if not self.file_path.exists():
            return 0

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            return max(0, int(data.get("best_score", 0)))

        except (json.JSONDecodeError, OSError, TypeError, ValueError):
            return 0

    def save_best_score(self, score: int) -> None:
        """Записывает результат, если он лучше текущего рекорда."""

        score = int(score)

        if score < 0:
            raise ValueError("Счёт не может быть отрицательным.")

        current_best = self.get_best_score()

        if score <= current_best:
            return

        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(
                {"best_score": score},
                file,
                ensure_ascii=False,
                indent=4
            )