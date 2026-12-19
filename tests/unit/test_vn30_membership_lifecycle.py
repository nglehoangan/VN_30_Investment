"""Exercise the shared selector against the real HOSE successor and a pending-event case."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
from control import REGISTRY, read  # noqa: E402
from membership_lifecycle import resolve_universe  # noqa: E402


class TestMembershipLifecycle(unittest.TestCase):
    def test_one_record_across_all_constituents_and_dates(self):
        start = resolve_universe('effective', '2026-11-16')
        end = resolve_universe('effective', '2026-11-30')
        self.assertEqual(start.pin, end.pin)
        self.assertEqual(len(end.members), 30)
        for symbol in end.members:
            self.assertEqual(start.eligible(symbol, '2026-11-16'), end.eligible(symbol, '2026-11-30'))
        self.assertEqual(end.eligible('ACB', '2026-11-30')['securityId'],
                         '658fafbe-65b3-4176-999f-d4d32e1bd838')
        self.assertIsNone(end.intervals['ACB']['effectiveTo'])

    def test_historical_pin_and_unqualified_future(self):
        historical = resolve_universe('effective', '2026-11-13')
        self.assertEqual(historical.pin['registryEntryHash'],
                         '03b4681f42c9fb860c7e1d1f4e9d47b8fe18445539884b538eb774b7b6278c88')
        with self.assertRaisesRegex(ValueError, 'REFERENCE_DATE_COVERAGE_UNVERIFIED'):
            resolve_universe('effective', '2027-02-15')

    def test_pending_material_event_and_effective_removal(self):
        registry = read(ROOT / REGISTRY)
        registry['lifecycle']['events'].append(dict(kind='REMOVAL', status='PENDING', effectiveDate='2026-11-26'))
        with patch('membership_lifecycle.read', return_value=registry):
            self.assertEqual(resolve_universe('effective', '2026-11-25').eligible('ACB', '2026-11-25')['ticker'], 'ACB')
            with self.assertRaisesRegex(ValueError, 'VN30_EFFECTIVE_CONSTITUENT_EVENT_PENDING'):
                resolve_universe('effective', '2026-11-26')
        universe = resolve_universe('effective', '2026-11-26')
        universe.intervals['ACB']['effectiveTo'] = '2026-11-26'
        self.assertEqual(universe.eligible('ACB', '2026-11-25')['ticker'], 'ACB')
        with self.assertRaisesRegex(ValueError, 'TICKER_OUTSIDE_EFFECTIVE_INTERVAL'):
            universe.eligible('ACB', '2026-11-26')
