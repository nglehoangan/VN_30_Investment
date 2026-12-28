"""Isolated controller tests and read-only historical observations."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tools.scoring import vn30_lifecycle as lifecycle
from tools.scoring import vn30_goal_sources as sources
from tools.scoring.vn30_goal import Operation, drive, complete, blocked, Blocker
from control import Rollout


class GoalSources(TestCase):
    def setUp(self):
        self.cutoff = '2026-11-30'
        self.universe = lifecycle.resolve_universe('vn30-20260803-lifecycle-20261130', self.cutoff)

    def identity(self, ticker):
        member = self.universe.eligible(ticker, self.cutoff)
        return dict(ticker=ticker, sector='BANK', cutoff=self.cutoff, exchange=member['exchange'],
                    securityId=member['securityId'], universe=self.universe.pin)

    def test_archived_sources(self):
        for symbol in ('ACB', 'TCB', 'MBB', 'VCB'):
            with self.subTest(symbol=symbol), TemporaryDirectory() as temp:
                identity = self.identity(symbol)
                inventory = sources.retained(identity)
                report = sources.financial(identity, self.universe, Path(temp).resolve())
                self.assertGreater(report['facts'], 0)
                self.assertEqual(sources.sha256_file(report['evidence']), report['sha256'])
                notes = sources.ROOT / f'data/manual-extracted-pdf/notes/{symbol}.json'
                mapping = sources.reconcile(identity, {'notes': json.loads(notes.read_bytes())}, inventory)
                self.assertTrue(any(item['notes'] for item in mapping['discovery']))
                self.assertFalse(mapping['admitted'])
                self.assertFalse(inventory['economicInsufficiencyEstablished'])
                for doc in inventory['documents']:
                    self.assertIn('/' + symbol + '/', doc['pin']['path'])
                if symbol in ('ACB', 'VCB'):
                    self.assertTrue(any(row['error'] for row in inventory['calendars']))
                if symbol == 'TCB':
                    self.assertTrue(inventory['documents'])
                if symbol == 'MBB':
                    review = sources.share_review(identity, self.universe)
                    self.assertEqual(review['outcome']['reason'], 'UNRESOLVED_SHARE_COUNT_EVENT_OR_EFFECTIVE_DATE')
                    self.assertFalse(review['admitted'])
                    with patch.object(sources, 'collector', side_effect=AssertionError):
                        attempts = sources.collect(identity, self.universe, Path(temp).resolve(),
                                                   inventory, '2026-08-01', ('price', 'dividend'))
                    self.assertEqual(attempts['dividend']['result'], 'RETAINED_CALENDAR_ONLY')
                    self.assertEqual(attempts['price']['result'], 'RETAINED_CUTOFF_ONLY')

    def test_price_receipt_has_to_match(self):
        identity = self.identity('VCB')
        raw = json.loads((sources.ROOT / 'data/market-history/cafef/VCB.json').read_bytes())
        pointer = sources.cutoff_pointer(raw, identity)
        self.assertTrue(pointer['pointer'].endswith('/GiaDongCua'))
        index = int(pointer['receipt'].split('/')[-1])
        raw['requests'][index]['rawResponse'] += ' '
        self.assertIsNone(sources.cutoff_pointer(raw, identity))

    def test_collection_is_independent_and_resumable(self):
        identity = self.identity('VCB')
        with TemporaryDirectory() as temp, patch.object(sources, 'collector') as factory:
            module = factory.return_value
            module.collect.side_effect = ValueError('EMPTY_RESPONSE')
            module.collect_treasury.return_value = dict(symbol='VCB', status='PAGINATED', pages=[{'page': 1}],
                                                        transferTypeID=5, start='2026-09-30', end=self.cutoff)
            args = (identity, self.universe, Path(temp).resolve(), {'calendars': []},
                    '2026-09-30', ('dividend', 'treasury'))
            first = sources.collect(*args)
            self.assertEqual(first['dividend']['dependency'], 'EMPTY_RESPONSE')
            self.assertEqual(first['treasury']['result'], 'COLLECTED')
            self.assertFalse(first['treasury']['admitted'])
            self.assertEqual(sources.collect(*args)['treasury']['result'], 'REUSED')
            module.collect_treasury.assert_called_once()
            Path(first['treasury']['evidence']).write_bytes(b'{}')
            self.assertEqual(sources.collect(*args)['treasury']['dependency'], 'COLLECTION_CHECKPOINT_CHANGED')

    def test_requirements(self):
        index = sources.registry.load()
        with patch.object(sources.registry, 'load', return_value=index):
            for sector in index['sectors']:
                rows = sources.requirements(sector)
                report = sources.review({'requirements': complete(rubrics=rows),
                                         'execution_authority': blocked(Blocker.AUTHORITY, 'NO_GRANT')})
                self.assertEqual(len(report['rubrics']), 23)
                self.assertTrue(all(r['dependency'] == 'NO_GRANT' and not r['economicInsufficiencyEstablished']
                                    for r in report['rubrics'].values()))
                self.assertEqual(len(rows), 23)
                self.assertTrue(all(r['methods'] and r['mandatoryFacts'] for r in rows.values()))

    def test_independent_receipts_do_not_collide(self):
        graph = {'authority': Operation((), lambda _: blocked(Blocker.AUTHORITY, 'NO_GRANT')),
                 'target': Operation(('authority',)), 'inventory': Operation((), lambda _: complete(), True),
                 'market': Operation((), lambda _: complete(), True)}
        with TemporaryDirectory() as temp:
            store = Rollout(Path(temp).resolve(), None)
            report = drive(store, self.identity('VCB'), graph, 'target', independent=('market', 'inventory'))
            self.assertEqual(report['completedStages'], ['market', 'inventory'])
            self.assertEqual(report['waiting']['target'], ['authority'])
