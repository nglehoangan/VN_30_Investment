import sys
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/vn30-rollout-orchestrator/scripts"))
from platform_lock import exclusive_nonblocking


class PlatformLockTests(unittest.TestCase):
    def test_lock_and_release(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".lease.lock"
            with path.open("a+b") as first:
                with exclusive_nonblocking(first):
                    with path.open("a+b") as second:
                        with self.assertRaisesRegex(BlockingIOError, "NATIVE_LOCK_BUSY"):
                            with exclusive_nonblocking(second):
                                pass
            with path.open("a+b") as again:
                with exclusive_nonblocking(again):
                    pass
