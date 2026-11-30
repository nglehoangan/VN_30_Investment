"""Company-only qualification and preservation of the immutable FPT baseline."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from tools.scoring import vn30_company_assessment as ca


class CompanyAssessment(unittest.TestCase):
    def setUp(self):
        self.packet = ca.candidate('FPT', '2026-11-13', 'vn30-20260803-reviewed-20261115')
        self.proposal = ca.executable_proposal(self.packet)

    def test_actual_retained_candidate(self):
        self.assertEqual(self.packet['reconciledResearchPoints'], 47)
        self.assertIsNone(self.packet['companyAssessmentScore'])
        self.assertNotIn('totalScore', self.packet)
        self.assertEqual(self.packet['coverage']['provisional'], {'count': 7, 'weight': 28, 'points': 16})
        self.assertEqual(self.packet['riskAssessment']['formalResidualRisk'], 'NOT_RATED')
        self.assertEqual(self.packet['riskAssessment']['analystResidualRisk'], 'ELEVATED_WEAK')
        self.assertEqual(self.packet['investmentActionability'], 'BLOCKED')

    def test_scope_and_lifecycle_rejections(self):
        for ticker, cutoff in [('VNM', '2026-11-13'), ('ACB', '2026-11-13'),
                               ('TCB', '2026-11-13'), ('FPT', '2026-11-14')]:
            with self.assertRaisesRegex(ValueError, 'COMPANY_PILOT_SCOPE'):
                ca.candidate(ticker, cutoff, 'vn30-20260803-reviewed-20261115')
        row = deepcopy(next(row for row in self.packet['rubrics'] if row['status'] == 'PROVISIONAL'))
        for override in [{'expiryOrReview': '2026-11-12'}, {'directCurrentPoints': 0}]:
            with self.assertRaisesRegex(ValueError, 'COMPANY_PROVISIONAL_LIFECYCLE'):
                ca.check_lifecycle({**row, **override}, '2026-11-13')

    def fixture(self, packet):
        review = {'contract': 'company-assessment-formal-review-v1', 'identity': packet['identity'],
                  'methodologyId': packet['methodologyId'], 'candidateHash': ca.digest(packet),
                  'reviewMode': 'INDEPENDENT_FORMAL', 'reviewerReference': 'TEST ONLY',
                  'rubrics': {row['id']: {'disposition': 'ACCEPTED_WITH_LIMITATIONS', 'rationale': 'Test',
                                         'verifiedChecks': sorted(ca.REVIEW_CHECKS),
                                         'qualifiedEvidence': ['evidence'], 'assessmentHash': ca.digest(row)}
                              for row in packet['rubrics']}}
        proposal = ca.executable_proposal(packet)
        payload = {'proposal': ca.digest(proposal), 'candidate': ca.digest(packet), 'review': ca.digest(review),
                   'purpose': ca.PURPOSE, 'identity': packet['identity']}
        statement = f'Approve exact company assessment scoring authority {ca.digest(payload)} for {ca.PURPOSE}'
        authority = {'contract': 'company-assessment-exact-authority-v1', 'ownerAuthority': 'PROJECT_OWNER',
                     'payload': payload, 'statement': statement, 'ownerSource': 'source'}
        docs = {'review': json.dumps(review).encode(), 'authority': json.dumps(authority).encode(),
                'source': statement.encode(), 'evidence': b'fixture'}
        return docs, proposal

    def test_company_qualification_independent_of_investment_risk_status(self):
        for status in ('CLEAR', 'PENDING', 'ACTIVE'):
            with self.subTest(status=status):
                packet = {**self.packet, 'riskAssessment': {**self.packet['riskAssessment'], 'hardVeto': status}}
                docs, proposal = self.fixture(packet)
                with patch.object(ca, 'pinned', side_effect=lambda _, pin: docs[pin]):
                    card = ca.qualify(packet, 'review', 'authority', proposal)
                self.assertEqual(card['companyAssessmentScore'], 47)
                self.assertEqual(card['riskAssessment']['hardVeto'], status)
                self.assertEqual(card['rankingEligibility'], 'INELIGIBLE')
                self.assertEqual(card['investmentActionability'], 'BLOCKED')
                self.assertNotIn('totalScore', card)

    def test_formal_review_evidence_and_authority_are_mandatory(self):
        with self.assertRaisesRegex(ValueError, 'COMPANY_INDEPENDENT_FORMAL_REVIEW_REQUIRED'):
            ca.qualify(self.packet, None, None, self.proposal)
        docs, proposal = self.fixture(self.packet)
        with patch.object(ca, 'pinned', side_effect=lambda _, pin: docs[pin]):
            with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_EXECUTABLE_OWNER_AUTHORIZATION_REQUIRED'):
                ca.qualify(self.packet, 'review', None, proposal)
            for field, value in [('methodologyId', 'wrong'), ('identity', {'ticker': 'VNM', 'cutoff': '2026-11-13'})]:
                with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_PILOT_IDENTITY'):
                    ca.qualify({**self.packet, field: value}, 'review', 'authority', proposal)
            review = json.loads(docs['review'])
            review['rubrics']['CA-DIL']['qualifiedEvidence'] = []
            docs['review'] = json.dumps(review).encode()
            with self.assertRaisesRegex(ValueError, 'COMPANY_RUBRIC_REVIEW_NOT_ACCEPTED'):
                ca.qualify(self.packet, 'review', 'authority', proposal)
