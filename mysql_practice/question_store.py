from __future__ import annotations

import json
from dataclasses import dataclass
from importlib.resources import files


@dataclass(frozen=True)
class Question:
    question_id: str
    category: str
    title: str
    prompt: str
    expected_result: str
    hint: str
    answer_sql: str


class QuestionStore:
    def __init__(self) -> None:
        self._questions = self._load_questions()

    def _load_questions(self) -> list[Question]:
        resource = files("mysql_practice.data").joinpath("questions.json")
        raw_questions = json.loads(resource.read_text(encoding="utf-8"))
        return [Question(**item) for item in raw_questions]

    def all_questions(self) -> list[Question]:
        return list(self._questions)

    def categories(self) -> list[str]:
        return sorted({question.category for question in self._questions})

    def get_by_id(self, question_id: str) -> Question | None:
        for question in self._questions:
            if question.question_id == question_id:
                return question
        return None

    def by_category(self, category: str) -> list[Question]:
        return [question for question in self._questions if question.category == category]
