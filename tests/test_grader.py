from __future__ import annotations

import unittest

from mysql_practice.grader import QueryGrader, UnsafeQueryError, normalize_rows, validate_user_sql


class StubDBManager:
    def __init__(self, results):
        self.results = results

    def execute_query(self, sql):
        return self.results[sql]


class GraderTests(unittest.TestCase):
    def test_validate_user_sql_rejects_non_select(self):
        with self.assertRaises(UnsafeQueryError):
            validate_user_sql("UPDATE employees SET salary = 0")

    def test_normalize_rows_ignores_row_and_column_order(self):
        rows = [(2, "B"), (1, "A")]
        reordered = [("A", 1), ("B", 2)]
        self.assertEqual(normalize_rows(rows), normalize_rows(reordered))

    def test_grade_uses_result_equality(self):
        db_manager = StubDBManager(
            {
                "SELECT employee_name, employee_id FROM employees": [(1, "Tanaka"), (2, "Sato")],
                "SELECT employee_id, employee_name FROM employees": [("Sato", 2), ("Tanaka", 1)],
            }
        )
        grader = QueryGrader(db_manager)
        result = grader.grade(
            "SELECT employee_id, employee_name FROM employees",
            "SELECT employee_name, employee_id FROM employees",
        )
        self.assertTrue(result.is_correct)


if __name__ == "__main__":
    unittest.main()
