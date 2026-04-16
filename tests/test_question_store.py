from __future__ import annotations

import unittest

from mysql_practice.question_store import QuestionStore


class QuestionStoreTests(unittest.TestCase):
    def test_questions_cover_required_categories(self):
        store = QuestionStore()
        categories = set(store.categories())
        self.assertTrue(
            {
                "SELECT",
                "WHERE",
                "ORDER BY",
                "GROUP BY",
                "JOIN",
                "複数JOIN",
                "副問い合わせ",
                "CASE",
                "集計",
            }.issubset(categories)
        )


if __name__ == "__main__":
    unittest.main()
