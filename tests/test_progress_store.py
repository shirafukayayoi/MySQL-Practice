from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from mysql_practice.progress_store import ProgressStore
from mysql_practice.question_store import Question


class ProgressStoreTests(unittest.TestCase):
    def test_record_attempt_persists_progress(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "progress.json"
            store = ProgressStore(progress_path=path)
            store.record_attempt("Q01", solved=True)

            reloaded = ProgressStore(progress_path=path)
            progress = reloaded.get("Q01")
            self.assertEqual(progress.attempts, 1)
            self.assertTrue(progress.solved)
            self.assertIsNotNone(progress.first_solved_at)

    def test_summary_by_category_counts_solved_items(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "progress.json"
            store = ProgressStore(progress_path=path)
            store.record_attempt("Q01", solved=True)
            summary = store.summary_by_category(
                [
                    Question("Q01", "SELECT", "t1", "p", "e", "h", "sql"),
                    Question("Q02", "SELECT", "t2", "p", "e", "h", "sql"),
                    Question("Q03", "JOIN", "t3", "p", "e", "h", "sql"),
                ]
            )
            self.assertEqual(summary["SELECT"]["solved"], 1)
            self.assertEqual(summary["SELECT"]["total"], 2)
            self.assertEqual(summary["JOIN"]["solved"], 0)


if __name__ == "__main__":
    unittest.main()
