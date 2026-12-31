import unittest
from tools.scoring import vn30_lifecycle as life
import annual_workpapers as work


class AnnualWorkpapers(unittest.TestCase):
    def test_zero_and_independent_failure(self):
        rows = work.dispositions({}, None, {'FH-BS':'DIRECT','GQ-HIST':'APPROVED_FALLBACK'})
        def bad():
            raise ValueError('ASSET_QUALITY_REQUIRED')
        def zero():
            return dict(rubricId='GQ-HIST', points=0, publicationAuthorized=False, productionEligible=False)
        results = work.evaluate(rows, {'FH-BS': bad, 'GQ-HIST': zero})
        self.assertEqual(len(rows), 23)
        self.assertEqual(rows['FH-LIQ']['disposition'], 'MISSING_EXACT_EVIDENCE')
        self.assertEqual(results['FH-BS']['blocker'], 'ASSET_QUALITY_REQUIRED')
        self.assertEqual(results['GQ-HIST']['points'], 0)

    def test_unverified_identity_or_late_report(self):
        event = work.read(work.RETAINED/'disclosures/MCH.reviewed.json')['verifiedPostingEvents'][0]
        identity = dict(ticker='MCH', cutoff='2026-11-30')
        for change in [dict(identity=None), dict(availableBy='2026-12-01'), dict(qualified=False),
                       dict(scope='PARENT'), dict(sha256='0'*64)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                work.validate_event(identity, dict(event, **change))

    def test_research_cannot_emit_authority(self):
        rows = work.dispositions({}, None, {'GQ-HIST':'APPROVED_FALLBACK'})
        result = work.evaluate(rows, {'GQ-HIST':lambda:dict(rubricId='GQ-HIST',points=4,
                                                          publicationAuthorized=True)})
        self.assertIsNone(result['GQ-HIST']['points'])
        self.assertEqual(result['GQ-HIST']['blocker'], 'RESEARCH_ONLY')

    def test_no_anchor(self):
        rows = work.dispositions({}, 'NO_ANNUAL', {})
        self.assertEqual(len(rows), 23)
        self.assertEqual(work.evaluate(rows, {}), {})
        self.assertTrue(all(row['annualGap']=='NO_ANNUAL' for row in rows.values()))
