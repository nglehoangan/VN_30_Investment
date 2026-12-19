"""Retained pilot and adverse/clear synthetic validation controls."""
from copy import deepcopy
from pathlib import Path
import unittest

from tools.scoring import vn30_m1_reasoned_risk as m


class ReasonedRisk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = m.ROOT / 'docs/fundamental-data-engine/fpt-m1-reasoned-risk-assessment/v1.0'
        cls.analyst = m.read(folder / 'FPT_M1_ANALYST_ASSESSMENT.json')
        cls.freeze = m.read(folder / 'FPT_M1_RETAINED_DATA_FREEZE.json')
        cls.context = m.prepare(dict(ticker='FPT', sector='INDUSTRIAL', referenceDate='2026-11-13',
                                     skill='equity-s1-s5-assessment', purpose='RETROSPECTIVE_RESEARCH'),
                                m.Universe('vn30-20260803-reviewed-20261115'))

    def test_actual_pilot(self):
        result = m.validate(self.analyst, self.context)
        self.assertEqual(result['gateCandidates']['stage0']['status'], 'UNKNOWN')
        self.assertEqual(result['gateCandidates']['hardVeto']['status'], 'PENDING')
        self.assertEqual(result['gateCandidates']['residualRisk']['status'], 'ELEVATED_WEAK')
        self.assertFalse(result['formalAdoptionAuthorized'])
        self.assertEqual(result['reviewStatus'], 'INDEPENDENT_REVIEW_NOT_BOUND')

    def test_identity_policy_and_no_adoption(self):
        for override, reason in [({'ticker': 'ACB'}, 'M1_EXECUTION_IDENTITY'),
                                 ({'cutoff': '2026-11-14'}, 'M1_EXECUTION_IDENTITY'),
                                 ({'sector': 'BANK'}, 'M1_EXECUTION_IDENTITY')]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                m.validate({**self.analyst, 'identity': {**self.analyst['identity'], **override}}, self.context)
        for override, reason in [({'policy': {}}, 'M1_POLICY_IDENTITY'),
                                 ({'formalAdoptionAuthorized': True}, 'M1_AUTHORITY_OR_UNKNOWN_FIELD'),
                                 ({'proposed': {**self.analyst['proposed'], 'stage0': 'PASS WITH CONDITIONS'}},
                                  'M1_PROPOSED_GATES_INCONSISTENT')]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                m.validate({**self.analyst, **override}, self.context)

    def test_evidence_controls(self):
        cases = [
            ('cash', {'ticker': 'ACB'}, 'M1_EVIDENCE_ISSUER'),
            ('cash', {'scope': 'BANK'}, 'M1_EVIDENCE_SCOPE_OR_UNIT'),
            ('cash', {'availableBy': '2026-11-14'}, 'M1_SOURCE_DATE_INELIGIBLE'),
            ('cash', {'value': '1'}, 'M1_SOURCE_VALUE_MISMATCH'),
            ('static0.5', {'assumption': ''}, 'M1_UNSUPPORTED_ASSUMPTION'),
            ('static0.5', {'value': '1'}, 'M1_ARITHMETIC_MISMATCH'),
            ('obligations', {'value': '1'}, 'M1_ARITHMETIC_MISMATCH'),
            ('judgment-survivability', {'counterevidence': []}, 'M1_MATERIAL_COUNTEREVIDENCE_REQUIRED'),
        ]
        for key, override, reason in cases:
            evidence = deepcopy(self.freeze['evidence'])
            next(row for row in evidence if row['id'] == key).update(override)
            with self.subTest(key=key, reason=reason), self.assertRaisesRegex(ValueError, reason):
                m.evidence_records(evidence, self.analyst['identity'])

    def test_pending_active_and_affirmatively_supported_clear(self):
        evidence = m.evidence_records(self.freeze['evidence'], self.analyst['identity'])
        checks = deepcopy(self.analyst['checks'])
        self.assertEqual(m.outcomes(checks, evidence)[1], 'PENDING')
        surviving = checks['survivability']
        surviving['status'] = 'ACTIVE'
        surviving['issue']['classification'] = 'AFFIRMATIVE_VETO_EVIDENCE'
        self.assertEqual(m.outcomes(checks, evidence)[:2], ('FAIL — RISK VETO', 'ACTIVE'))
        surviving['status'] = 'CLEAR'
        surviving['issue'].update(classification='MATERIAL_BUT_BOUNDED', canChangeConclusion=False)
        surviving['affirmativeSources'] = ['severe1']
        with self.assertRaisesRegex(ValueError, 'M1_UNSUPPORTED_DEPOSIT_OR_FUNDING_ASSUMPTION'):
            m.outcomes(checks, evidence)
        # Synthetic observation, e.g. a reviewed drawable funding receipt.
        evidence['matchedFunding'] = {'type': 'E1', 'value': 100, 'statement': 'Synthetic exact matched funding receipt'}
        surviving['support'].append('matchedFunding')
        evidence[surviving['judgment']]['refs'] = surviving['support']
        surviving['affirmativeSources'] = ['matchedFunding']
        for key in ('financialHealth', 'evidenceSufficiency'):
            checks[key]['status'] = 'PASS'
        self.assertEqual(m.outcomes(checks, evidence)[:2], ('PASS WITH CONDITIONS', 'CLEAR'))
        checks['integrity']['issue']['canChangeConclusion'] = True
        with self.assertRaisesRegex(ValueError, 'M1_VETO_MATERIALITY_CONFLICT'):
            m.outcomes(checks, evidence)

    def test_review_cannot_self_attest_or_adopt(self):
        review = {'analystHash': m.digest(self.analyst), 'reviewer': self.analyst['analyst'],
                  'revision': 0, 'disposition': 'ACCEPTED_FOR_PILOT', 'requirements': sorted(m.CHECKS),
                  'findings': []}
        with self.assertRaisesRegex(ValueError, 'M1_DISTINCT_REVIEW_AND_HASH_REQUIRED'):
            m.validate(self.analyst, self.context, review)
        result = m.validate(self.analyst, self.context, {**review, 'reviewer': 'Synthetic reviewer'})
        self.assertFalse(result['formalAdoptionAuthorized'])
        with self.assertRaisesRegex(ValueError, 'M1_REVIEW_FINDINGS_REQUIRED'):
            m.validate(self.analyst, self.context, {**review, 'reviewer': 'Synthetic reviewer',
                                                  'disposition': 'REJECTED'})
