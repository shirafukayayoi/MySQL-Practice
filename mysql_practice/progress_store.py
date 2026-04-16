from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .config import get_progress_path
from .question_store import Question


@dataclass
class QuestionProgress:
    attempts: int = 0
    solved: bool = False
    first_solved_at: str | None = None
    last_result: str | None = None


@dataclass
class ProgressSnapshot:
    questions: dict[str, QuestionProgress] = field(default_factory=dict)


class ProgressStore:
    def __init__(self, progress_path: Path | None = None) -> None:
        self.progress_path = progress_path or get_progress_path()
        self.snapshot = self._load()

    def _load(self) -> ProgressSnapshot:
        if not self.progress_path.exists():
            return ProgressSnapshot()

        raw = json.loads(self.progress_path.read_text(encoding="utf-8"))
        questions = {
            question_id: QuestionProgress(**item)
            for question_id, item in raw.get("questions", {}).items()
        }
        return ProgressSnapshot(questions=questions)

    def save(self) -> None:
        data = {
            "questions": {
                question_id: progress.__dict__
                for question_id, progress in self.snapshot.questions.items()
            }
        }
        self.progress_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def get(self, question_id: str) -> QuestionProgress:
        return self.snapshot.questions.setdefault(question_id, QuestionProgress())

    def record_attempt(self, question_id: str, solved: bool) -> None:
        progress = self.get(question_id)
        progress.attempts += 1
        progress.last_result = "correct" if solved else "incorrect"
        if solved and not progress.solved:
            progress.solved = True
            progress.first_solved_at = datetime.now(timezone.utc).isoformat()
        self.save()

    def summary_by_category(self, questions: list[Question]) -> dict[str, dict[str, int]]:
        summary: dict[str, dict[str, int]] = {}
        for question in questions:
            category = question.category
            stats = summary.setdefault(category, {"total": 0, "solved": 0})
            stats["total"] += 1
            if self.get(question.question_id).solved:
                stats["solved"] += 1
        return summary
