from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import unittest
from unittest.mock import patch

from tools.scoring import vn30_lifecycle as lifecycle
from tools.scoring import vn30_rubric_registry as registry


class RubricExecutionIndexTests(unittest.TestCase):
    def test_canonical_weights_and_registered_sectors(self):
        index = registry.load()
        self.assertEqual(len(index["rubrics"]), 23)
        self.assertEqual(index["maximum"], 100)
        self.assertEqual(len(index["sectors"]), 11)
        for rubric in index["rubrics"]:
            self.assertEqual(set(rubric["workerSectorCoverage"]), set(index["sectors"]))
            self.assertEqual(rubric["canonical"]["max"], rubric["maximum"])

    def test_duplicate_weight_unknown_route_and_missing_reference(self):
        cases = (
            (registry.INDEX, lambda value: value["entries"][0]["rubrics"].append("BQ-EQ"),
             "DUPLICATE_OR_UNKNOWN_RUBRIC"),
            (registry.MATRIX, lambda value: value["rubrics"][0].update(maximum=9),
             "CANONICAL_RUBRIC_WEIGHT_MISMATCH"),
            (registry.MATRIX, lambda value: value["rubrics"][0]["sources"].append("UNAPPROVED"),
             "UNSUPPORTED_METHODOLOGY_REFERENCE"),
            (registry.INDEX, lambda value: value["entries"][0]["implementation"].append("missing.py"),
             "EXECUTION_REFERENCE_MISSING"),
            (registry.METHODS, lambda value: value["methods"][0].update(predecessor="CANONICAL_M3"),
             "INVALID_VERSION_PRECEDENCE"),
        )
        for target, change, expected in cases:
            original = registry.read
            modified = deepcopy(original(target))
            change(modified)
            with self.subTest(expected=expected), patch.object(
                    registry, "read", side_effect=lambda path: modified if path == target else original(path)):
                with self.assertRaisesRegex(ValueError, expected):
                    registry.load()
