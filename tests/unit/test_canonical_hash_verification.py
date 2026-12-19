import hashlib
import unittest

from tools.maintenance.common import verify_canonical_text


class CanonicalHashVerificationTests(unittest.TestCase):
    def test_lf_normalized_text_is_accepted_for_exact_git_blob(self):
        raw = b"approved line\r\nsecond line\r\n"
        expected = hashlib.sha256(b"approved line\nsecond line\n").hexdigest()
        self.assertEqual(verify_canonical_text(raw, "approved.json", expected,
                                               canonical_contract="GIT_TEXT_BLOB"), "LF_NORMALIZED")

    def test_actual_text_modification_is_rejected(self):
        raw = b"approved line\r\nchanged line\r\n"
        expected = hashlib.sha256(b"approved line\nsecond line\n").hexdigest()
        with self.assertRaisesRegex(ValueError, "CANONICAL_HASH"):
            verify_canonical_text(raw, "approved.json", expected,
                                   canonical_contract="GIT_TEXT_BLOB")

    def test_extension_alone_does_not_authorize_normalization(self):
        raw = b"approved line\r\nsecond line\r\n"
        expected = hashlib.sha256(b"approved line\nsecond line\n").hexdigest()
        with self.assertRaisesRegex(ValueError, "CANONICAL_HASH"):
            verify_canonical_text(raw, "approved.json", expected)

    def test_binary_exact_only_is_not_lf_normalized(self):
        raw = b"\x00\xff\x00"
        expected = hashlib.sha256(raw).hexdigest()
        self.assertEqual(verify_canonical_text(raw, "sealed.bin", expected), "EXACT")
        with self.assertRaisesRegex(ValueError, "CANONICAL_HASH"):
            verify_canonical_text(b"\x00\xff\x01", "sealed.bin", expected)
