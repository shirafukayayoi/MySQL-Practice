from __future__ import annotations

import json
import re
from dataclasses import dataclass
from decimal import Decimal
from typing import Any


SELECT_ONLY_PATTERN = re.compile(r"^\s*select\b", re.IGNORECASE | re.DOTALL)
FORBIDDEN_PATTERN = re.compile(
    r"\b(insert|update|delete|drop|alter|truncate|create|replace|grant|revoke)\b",
    re.IGNORECASE,
)


class UnsafeQueryError(ValueError):
    """Raised when a query includes write operations."""


@dataclass
class GradeResult:
    is_correct: bool
    message: str
    expected_rows: list[list[Any]]
    actual_rows: list[list[Any]]


def validate_user_sql(sql: str) -> None:
    if not SELECT_ONLY_PATTERN.search(sql):
        raise UnsafeQueryError("SELECT文のみ実行できます。")
    if FORBIDDEN_PATTERN.search(sql):
        raise UnsafeQueryError("更新系SQLは練習モードでは禁止しています。")


def _normalize_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return str(value.normalize())
    return value


def normalize_rows(rows: list[tuple[Any, ...] | list[Any]]) -> list[list[Any]]:
    normalized_rows: list[list[Any]] = []
    for row in rows:
        values = [_normalize_value(value) for value in row]
        normalized_rows.append(
            sorted(
                values,
                key=lambda item: json.dumps(item, ensure_ascii=False, sort_keys=True, default=str),
            )
        )
    normalized_rows.sort(key=lambda item: json.dumps(item, ensure_ascii=False, sort_keys=True, default=str))
    return normalized_rows


class QueryGrader:
    def __init__(self, db_manager: Any) -> None:
        self.db_manager = db_manager

    def grade(self, user_sql: str, answer_sql: str) -> GradeResult:
        validate_user_sql(user_sql)
        expected_rows = self.db_manager.execute_query(answer_sql)
        actual_rows = self.db_manager.execute_query(user_sql)

        normalized_expected = normalize_rows(expected_rows)
        normalized_actual = normalize_rows(actual_rows)

        is_correct = normalized_expected == normalized_actual
        message = "正解です。" if is_correct else "結果が一致しませんでした。"

        return GradeResult(
            is_correct=is_correct,
            message=message,
            expected_rows=normalized_expected,
            actual_rows=normalized_actual,
        )
