"""Exercise goal scheduling and the retained MBB resume without assessing MBB."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.scoring import vn30_lifecycle
from tools.scoring.vn30_goal import Blocker, Operation, blocked, complete, drive
from control import Rollout


class GoalTests(unittest.TestCase):
    def test_independent_path_and_idempotent_resume(self):
        calls = []

        def work(_):
            calls.append("independent")
            return complete()

        graph = {
            "review": Operation((), lambda _: blocked(Blocker.REVIEW, "REVIEW_PENDING")),
            "independent": Operation((), work),
            "target": Operation(("review", "independent")),
        }
        with TemporaryDirectory() as temp:
            store = Rollout(Path(temp) / "store", None)
            first = drive(store, {"ticker": "MBB"}, graph, "target")
            again = drive(store, {"ticker": "MBB"}, graph, "target")
            self.assertEqual(first["completedStages"], ["independent"])
            self.assertEqual(again["waiting"], {"target": ["review"]})
            self.assertEqual(again["reusedReceipts"], 2)
            self.assertEqual(calls, ["independent"])
            receipt_path = next(store.store.glob("goals/*/*.json"))
            receipt = json.loads(receipt_path.read_text())
            receipt["result"]["status"] = "TAMPERED"
            receipt_path.write_text(json.dumps(receipt))
            with self.assertRaisesRegex(ValueError, "GOAL_RECEIPT_INTEGRITY"):
                drive(store, {"ticker": "MBB"}, graph, "target")

    def test_mbb_stops_at_existing_review_and_formal_deferral(self):
        with TemporaryDirectory() as temp, patch("tools.scoring.vn30_goal.research.run") as run:
            command = ("--mode", "goal", "--ticker", "MBB", "--cutoff", "2026-11-30",
                       "--target-stage", "close", "--store", str(Path(temp) / "goal"))
            reports = []
            for _ in range(2):
                output = StringIO()
                with redirect_stdout(output):
                    self.assertEqual(vn30_lifecycle.main(command), 1)
                reports.append(json.loads(output.getvalue()))
            first, resumed = reports
            self.assertEqual(first["blockers"], resumed["blockers"])
            self.assertGreater(resumed["reusedReceipts"], 0)
            review = first["blockers"]["challenge"]
            self.assertEqual(review["code"], "MBB_SUCCESSOR_REVIEWER_DISPOSITION_PENDING")
            self.assertEqual(review["consumedCorrections"], 1)
            self.assertEqual(review["reviewer"], "ChatGPT CIO")
            self.assertEqual(first["blockers"]["dataset_admission"]["code"], "MBB_FORMAL_CAPITAL_DEFERRAL")
            self.assertEqual(first["waiting"]["execution_authority"], ["challenge"])
            run.assert_not_called()
