"""Exercise goal scheduling and the retained MBB resume without assessing MBB."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.scoring import vn30_lifecycle
from tools.scoring.vn30_goal import Blocker, Operation, blocked, complete, drive, migrate_legacy_goal_folder, published_snapshot
from control import Rollout, digest


class GoalTests(unittest.TestCase):
    def test_annual_baseline_first_lifecycle_stage_enforcement(self):
        stages = vn30_lifecycle.STAGES
        self.assertIn("annual_baseline", stages)
        self.assertIn("incremental_assessment", stages)
        self.assertLess(stages.index("annual_baseline"), stages.index("assess"))
        self.assertLess(stages.index("incremental_assessment"), stages.index("effective_scores"))

    def test_annual_and_incremental_are_executable_goal_prerequisites(self):
        calls = []

        graph = {
            "annual_baseline": Operation((), lambda _: complete(rubricCount=23)),
            "incremental_assessment": Operation(("annual_baseline",), lambda deps:
                                                complete(annualBaseline=deps["annual_baseline"])) ,
            "assess": Operation(("incremental_assessment",), lambda deps:
                                complete(annualBaseline=deps["incremental_assessment"]["annualBaseline"])),
            "effective_scores": Operation(("assess",), lambda deps:
                                          complete(assessed=deps["assess"]["annualBaseline"])),
        }
        with TemporaryDirectory() as temp:
            store = Rollout(Path(temp) / "store", None)
            first = drive(store, {"ticker": "VCB", "cutoff": "2026-11-30"},
                          graph, "effective_scores")
            self.assertEqual(first["status"], "TARGET_REACHED")
            self.assertEqual(first["completedStages"],
                             ["annual_baseline", "incremental_assessment", "assess", "effective_scores"])

            graph["annual_baseline"] = Operation((), lambda _: blocked(
                Blocker.ECONOMIC, "FR_AUDITED_ANNUAL_REQUIRED"))
            with TemporaryDirectory() as blocked_temp:
                blocked_store = Rollout(Path(blocked_temp) / "store", None)
                blocked_result = drive(blocked_store,
                                       {"ticker": "VCB", "cutoff": "2026-11-29"},
                                       graph, "effective_scores")
            self.assertEqual(blocked_result["status"], "BLOCKED_WITH_EXACT_DEPENDENCIES")
            self.assertEqual(blocked_result["waiting"]["incremental_assessment"],
                             ["annual_baseline"])
    def test_normal_runtime_entrypoint_requires_fixture_or_production_authority(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/vn30-rollout-orchestrator/scripts"))
        import runtime
        output = StringIO()
        with redirect_stderr(output):
            exit_code = runtime.main(["execute-runtime", "--function", "formal_scoring"])
        report = json.loads(output.getvalue())
        self.assertEqual(exit_code, 1)
        self.assertEqual(report["status"], "BLOCKED_BY_DATA")
        self.assertEqual(report["workersInvoked"], 0)
    def test_normal_lifecycle_delegation_auto_without_operator_fails_closed(self):
        command = ("--mode", "goal", "--ticker", "MBB", "--cutoff", "2026-11-30",
                   "--target-stage", "close", "--delegation", "auto")
        with (TemporaryDirectory() as temp,
              patch.dict("os.environ", {}, clear=False),
              patch("tools.scoring.vn30_goal.published_snapshot", return_value=None),
              patch("tools.scoring.vn30_goal.mbb_resume", return_value=complete(
                  reviewer="ChatGPT CIO", consumedCorrections=1)),
              patch("tools.scoring.vn30_goal.research.run")):
            command = (*command, "--store", str(Path(temp) / "goal"))
            output = StringIO()
            with redirect_stdout(output):
                exit_code = vn30_lifecycle.main(command)
            report = json.loads(output.getvalue())
            self.assertEqual(exit_code, 1)
            self.assertIn(report["status"], ("BLOCKED_WITH_EXACT_DEPENDENCIES", "BLOCKED"))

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
            goal_folder = next(store.store.glob("goals/*"))
            self.assertLessEqual(len(goal_folder.name), 16)
            receipt_path = next(store.store.glob("goals/*/*.json"))
            self.assertLessEqual(len(receipt_path.name), 30)
            receipt = json.loads(receipt_path.read_text())
            receipt["result"]["status"] = "TAMPERED"
            receipt_path.write_text(json.dumps(receipt))
            with self.assertRaisesRegex(ValueError, "GOAL_RECEIPT_INTEGRITY"):
                drive(store, {"ticker": "MBB"}, graph, "target")

    def test_migrates_legacy_long_goal_folder_name(self):
        identity = {"ticker": "VCB", "cutoff": "2026-11-30"}
        with TemporaryDirectory() as temp:
            store = Path(temp) / "store"
            legacy = store / "goals" / digest(identity)
            legacy.mkdir(parents=True)
            receipt = legacy / "initialize.json"
            receipt.write_text(json.dumps({"inputs": {}, "result": {"status": "COMPLETED"}, "resultHash": digest({"status": "COMPLETED"})}))

            migrate_legacy_goal_folder(store, identity)

            short = store / "goals" / digest(identity)[:16]
            self.assertTrue((short / "initialize.json").is_file())
            self.assertFalse(legacy.exists())

    def test_migrates_legacy_long_goal_receipt_names(self):
        graph = {"target": Operation((), lambda _: complete())}
        with TemporaryDirectory() as temp:
            store = Rollout(Path(temp) / "store", None)
            home = store.store / "goals" / digest({"ticker": "VCB"})[:16]
            home.mkdir(parents=True)
            inputs = {"identity": {"ticker": "VCB"}, "operation": "target", "dependencies": {}}
            result = {"status": "COMPLETED"}
            receipt = {"inputs": inputs, "result": result, "resultHash": digest(result)}
            legacy = home / ("x" * 64 + ".json")
            legacy.write_text(json.dumps(receipt))

            drive(store, {"ticker": "VCB"}, graph, "target")

            short = home / (digest(inputs)[:16] + ".json")
            self.assertTrue(short.is_file())
            self.assertFalse(legacy.exists())
            self.assertLessEqual(len(short.name), 30)

    def test_mbb_stops_at_existing_review_and_formal_deferral(self):
        with (TemporaryDirectory() as temp,
              patch("tools.scoring.vn30_goal.published_snapshot", return_value=None),
              patch("tools.scoring.vn30_goal.mbb_resume", return_value=complete(
                  reviewer="ChatGPT CIO", consumedCorrections=1)),
              patch("tools.scoring.vn30_goal.research.run") as run):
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

    def test_closed_publication_replay_is_read_only_and_rejects_wrong_scope(self):
        identity = {"ticker": "VCB", "cutoff": "2026-11-30", "exchange": "HOSE",
                    "sector": "BANK", "securityId": "fixture-security", "universe": {"version": "fixture"}}
        entry = {"registration": {"identity": identity.copy(), "websiteOrigin": "http://127.0.0.1:3000"},
                 "approvalId": "fixture"}
        publication = {"card": {"id": "fixture", "companyAssessmentScore": 0}, "publicationHash": "fixture"}
        with (patch("tools.scoring.vn30_snapshot_release.configured_entry", return_value=entry),
              patch("tools.scoring.vn30_snapshot_release.execute", return_value=publication) as execute,
              patch("tools.scoring.vn30_snapshot_release.verify_website", return_value="VERIFIED")):
            self.assertEqual(published_snapshot(identity, Path("/fixture.sqlite"))["effectivePoints"], 0)
            execute.assert_called_once_with(entry, Path("/fixture.sqlite"), write=False)
            self.assertIsNone(published_snapshot({**identity, "cutoff": "2026-11-29"}, Path("/fixture.sqlite")))
            with self.assertRaisesRegex(ValueError, "GOAL_PUBLISHED_SNAPSHOT_IDENTITY"):
                published_snapshot({**identity, "sector": "INDUSTRIAL"}, Path("/fixture.sqlite"))
