import os
from pathlib import Path
import tempfile
import unittest

from tools.scoring.h3 import q2_audit as audit


class Integrity(unittest.TestCase):
    def test_substitution(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp).resolve()
            source = directory/"candidate"
            source.write_bytes(b"original")
            held = audit.snapshot(source)
            with self.assertRaisesRegex(ValueError, "UNPROTECTED"):
                audit.snapshot(source, protected=True)
            alias = directory/"alias"
            alias.symlink_to(source)
            with self.assertRaisesRegex(ValueError, "PATH_SUBSTITUTION"):
                audit.snapshot(alias)
            source.write_bytes(b"modified")
            self.assertNotEqual(audit.digest(held), audit.digest(audit.snapshot(source)))
            os.link(source, directory/"link")
            with self.assertRaisesRegex(ValueError, "FILE_SUBSTITUTION"):
                audit.snapshot(source)
