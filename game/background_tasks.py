
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


class ScoreTaskPool:
    """Пул потоков для фонового сохранения рекорда."""

    def __init__(self, file_path=None):
        self.file_path = (
            Path(file_path)
            if file_path is not None
            else Path(__file__).with_name("best_score.json")
        )

        # Один рабочий поток сохраняет задачи последовательно,
        # чтобы более старый рекорд не перезаписал новый.
        self.executor = ThreadPoolExecutor(
            max_workers=1,
            thread_name_prefix="snake-score"
        )

        self.futures = []

    def load_best_score(self):
        """Загружает рекорд при запуске игры."""

        if not self.file_path.exists():
            return 0

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            return max(0, int(data.get("best_score", 0)))

        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return 0

    def save_best_score(self, score):
        """Передаёт сохранение рекорда рабочему потоку."""

        future = self.executor.submit(
            self._write_score,
            score
        )

        self.futures.append(future)
        return future

    def _write_score(self, score):
        """Выполняется в фоновом потоке."""

        current_best = self.load_best_score()
        new_best = max(current_best, score)

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(
                {"best_score": new_best},
                file,
                ensure_ascii=False,
                indent=4
            )

        return new_best

    def check_completed_tasks(self):
        """Проверяет завершённые задачи и получает их результаты."""

        remaining = []

        for future in self.futures:
            if future.done():
                # Получение результата также позволяет обнаружить ошибку
                # при выполнении фоновой задачи.
                future.result()
            else:
                remaining.append(future)

        self.futures = remaining

    def shutdown(self):
        """Дожидается завершения фоновых задач."""

        self.executor.shutdown(wait=True)

        for future in self.futures:
            future.result()

        self.futures.clear()
