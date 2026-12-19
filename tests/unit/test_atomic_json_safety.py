import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.maintenance.common import atomic_json


class AtomicJsonSafetyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.target = self.directory / "artifact.json"

    def test_initial_publish_and_identical_retry(self):
        atomic_json(self.target, {"status": "COMPLETED"}, immutable=True)
        before = self.target.read_bytes()
        atomic_json(self.target, {"status": "COMPLETED"}, immutable=True)
        self.assertEqual(self.target.read_bytes(), before)

    def test_immutable_conflict_preserves_previous(self):
        atomic_json(self.target, {"status": "OLD"}, immutable=True)
        before = self.target.read_bytes()
        with self.assertRaisesRegex(ValueError, "IMMUTABLE"):
            atomic_json(self.target, {"status": "NEW"}, immutable=True)
        self.assertEqual(self.target.read_bytes(), before)

    def test_failed_replacement_preserves_previous(self):
        atomic_json(self.target, {"status": "OLD"}, immutable=True)
        before = self.target.read_bytes()
        with patch("tools.maintenance.common.os.replace",
                   side_effect=PermissionError("sharing violation")):
            with self.assertRaisesRegex(ValueError, "ATOMIC_PUBLICATION_RETRY_EXHAUSTED"):
                atomic_json(self.target, {"status": "NEW"})
        self.assertEqual(self.target.read_bytes(), before)

    def test_interrupted_partial_temp_is_never_published(self):
        atomic_json(self.target, {"status": "OLD"})
        before = self.target.read_bytes()
        def interrupted_replace(source, destination):
            raise PermissionError("simulated interrupted replace")
        with patch("tools.maintenance.common.os.replace", side_effect=interrupted_replace):
            with self.assertRaisesRegex(ValueError, "ATOMIC_PUBLICATION_RETRY_EXHAUSTED"):
                atomic_json(self.target, {"status": "NEW"})
        self.assertEqual(self.target.read_bytes(), before)

    def test_partial_replace_reconciles_exact_target(self):
        def partial_replace(source, destination):
            Path(destination).write_bytes(Path(source).read_bytes())
            raise PermissionError("late replace notification")
        with patch("tools.maintenance.common.os.replace", side_effect=partial_replace):
            atomic_json(self.target, {"status": "NEW"})
        self.assertEqual(json.loads(self.target.read_text(encoding="utf-8"))["status"], "NEW")

    def test_failed_filesystem_replace_preserves_previous(self):
        atomic_json(self.target, {"status": "OLD"})
        before = self.target.read_bytes()
        with patch("tools.maintenance.common.os.replace",
                   side_effect=OSError("filesystem unavailable")):
            with self.assertRaisesRegex(ValueError, "ATOMIC_PUBLICATION_RETRY_EXHAUSTED"):
                atomic_json(self.target, {"status": "NEW"})
        self.assertEqual(self.target.read_bytes(), before)

    def test_no_temp_files_remain_after_success_or_failed_replace(self):
        with patch("tools.maintenance.common.os.replace",
                   side_effect=PermissionError("sharing violation")):
            with self.assertRaises(ValueError):
                atomic_json(self.target, {"status": "NEW"})
        self.assertFalse(list(self.directory.glob(".atomic-*.tmp")))

    def test_minimal_windows_same_directory_replace(self):
        if os.name != "nt":
            self.skipTest("Windows-only atomic replace reproduction")
        target = self.directory / "minimal.json"
        fd, temp_name = __import__("tempfile").mkstemp(dir=self.directory, prefix=".minimal-", suffix=".tmp")
        temp = Path(temp_name)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write('{"ok":true}\n')
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, target)
        self.assertEqual(target.read_text(encoding="utf-8"), '{"ok":true}\n')

    def test_nested_goal_receipt_replace(self):
        target = self.directory / "goals" / "identity" / "receipt.json"
        target.parent.mkdir(parents=True)
        atomic_json(target, {"status": "BLOCKED"}, immutable=False)
        self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["status"], "BLOCKED")
