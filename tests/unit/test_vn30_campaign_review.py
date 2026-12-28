"""Signed consolidated disposition and rubric-local revision on isolated fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import subprocess
import unittest

from tools.maintenance.common import atomic_json, canonical_json, digest_json, sha256_file
from tools.scoring import vn30_research_readiness
from tools.scoring import vn30_campaign_review as campaign
from tools.scoring import vn30_research_worker as worker


class CampaignReviewTests(unittest.TestCase):
    def test_consolidated_review_and_targeted_correction(self):
        with TemporaryDirectory(dir=worker.ROOT / 'outputs/vn30-rollout/acceptance') as directory:
            store = Path(directory)
            private, public = store / 'private.pem', store / 'public.pem'
            subprocess.run(['openssl', 'genrsa', '-out', str(private), '2048'], capture_output=True, check=True)
            subprocess.run(['openssl', 'rsa', '-in', str(private), '-pubout', '-out', str(public)],
                           capture_output=True, check=True)
            key = {'path': str(public.relative_to(worker.ROOT)), 'sha256': sha256_file(public)}
            pin = {'path': 'fixture', 'sha256': '1' * 64}
            grant = {'identity': {'ticker': 'MBB'}, 'analyst': 'Test Analyst', 'reviewer': 'Test Reviewer'}
            matrix = {r['rubric']: r for r in worker.read(worker.DIRECTORY /
                      'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']}

            def proposal(rubric, input_hash, points=0):
                raw = {'rubricId': rubric, 'points': points, 'band': 'Fixture', 'route': 'CANONICAL'}
                result = {'contract': 'vn30-wr01-native-proposal-v2', 'authorization': pin, 'identity': grant['identity'],
                          'status': 'PROPOSED_ONLY', 'rubric': rubric, 'evidence': {'fixture': {}},
                          'retained': {}, 'submissionHash': input_hash,
                          'receipt': {'status': 'NATIVE_PROPOSED_NUMERIC', 'output': raw, 'outputHash': digest_json(raw)}}
                atomic_json(store / ('proposal-' + digest_json(result) + '.json'), result, True)
                return result

            def sign(rows):
                body = {'contract': 'vn30-wr01-campaign-review-v2', 'authorization': pin['sha256'],
                        'identity': grant['identity'], 'author': grant['reviewer'], 'rows': rows}
                sig = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', str(private)],
                                     input=canonical_json(body).encode(), capture_output=True, check=True).stdout.hex()
                return {'payload': body, 'sha256': digest_json(body), 'signature': sig}

            def disposition(row, status=campaign.ACCEPTED):
                return {'proposalHash': digest_json(row), 'disposition': status,
                        'checks': {k: {'statement': 'Fixture review dimension', 'refs': ['fixture']}
                                   for k in worker.CHECKS},
                        'blockers': [] if status == campaign.ACCEPTED else ['Fixture requires recalculation']}

            old = {rubric: proposal(rubric, 'fixture-initial') for rubric in matrix}
            revised = next(iter(matrix))
            reviews = {rubric: disposition(row, 'REVISION_REQUIRED' if rubric == revised else campaign.ACCEPTED)
                       for rubric, row in old.items()}
            args = SimpleNamespace(store=store, reviewer=None, result_readback=False)
            cfg = {'reviewerKeys': {pin['sha256']: key}}
            original_read = campaign.read

            def read(path):
                return cfg if path.name == 'RESEARCH_EXECUTION_AUTHORIZATIONS.json' else original_read(path)

            with patch.object(campaign, 'read', side_effect=read), patch.object(worker, 'prepare', return_value={}):
                run = lambda: campaign.run(args, None, {}, pin, grant)
                initial = run()
                self.assertEqual(len(initial['rows']), 23)
                self.assertEqual(initial['acceptedWeight'], 0)
                args.reviewer = store / 'input-review.json'
                envelope = sign(reviews)
                atomic_json(args.reviewer, envelope | {'signature': '00'})
                with self.assertRaisesRegex(ValueError, 'INVALID_OWNER_PROVENANCE'):
                    run()
                atomic_json(args.reviewer, envelope)
                challenged = run()
                self.assertEqual(challenged['acceptedWeight'], 100 - matrix[revised]['maximum'])
                self.assertEqual(challenged['status'], 'PARTIAL_PROPOSALS_ONLY')
                args.reviewer = None
                inbox = {'rubric': revised, 'fixture': 'corrected'}
                atomic_json(store / ('submission-' + revised + '.json'), inbox)

                def corrected(*_args):
                    return proposal(revised, digest_json(inbox), 1)

                with patch.object(worker, 'execute_campaign', side_effect=corrected) as execute:
                    correction = run()
                    self.assertEqual(execute.call_count, 1)
                self.assertEqual(correction['acceptedWeight'], challenged['acceptedWeight'])
                self.assertIsNone(correction['rows'][revised]['review'])
                proposals = campaign.proposal_inventory(store, pin, grant, matrix)
                new = proposals[correction['rows'][revised]['proposalHash']]
                args.reviewer = store / 'input-review.json'
                atomic_json(args.reviewer, sign({revised: disposition(new)}))
                accepted = run()
                self.assertEqual(accepted['status'], 'ACCEPTED_RESEARCH_ONLY')
                self.assertEqual(accepted['fullResearchScore'], 1)
                self.assertTrue(all(accepted['rows'][rubric] == correction['rows'][rubric]
                                    for rubric in matrix if rubric != revised))
                self.assertFalse(accepted['productionAuthorized'])
                self.assertFalse(accepted['publicationAuthorized'])

    def test_genuine_nr_requires_economic_exhaustion(self):
        rubric = 'GQ-INC'
        output = {'rubricId': rubric, 'points': None,
                  'routes': {'PX02': {'points': None, 'gaps': ['MATERIAL_COMPARABILITY_GAP']},
                             'B': {'points': None, 'gaps': ['NORMALIZED_ALIGNED_INCREMENTAL_CAPITAL_UNAVAILABLE']},
                             'A': {'points': None, 'gaps': ['DEPLOYMENT_ATTRIBUTION_UNRESOLVED']}}}
        proposal = {'rubric': rubric, 'receipt': {'status': 'NATIVE_UNQUALIFIED', 'output': output,
                    'outputHash': digest_json(output)}, 'evidence': {'fixture': {}}}
        row = {'blockers': ['Economic ambiguity'], 'economicNR': {'code': 'MATERIAL_COMPARABILITY_GAP',
               'whyNoBand': 'Unresolved attribution can change the assessed band',
               'routes': {key: {'statement': 'Economic route exhausted in fixture', 'refs': ['fixture']}
                          for key in output['routes']}}}
        with self.assertRaisesRegex(ValueError, 'CAMPAIGN_GENUINE_NR_ECONOMIC_BASIS'):
            campaign.validate_economic_nr(row, proposal)
        proposal['receipt'].update(inputHash='a'*64, runnerHash='b'*64, entry='scoreGrowth')
        proposal['evidence']['fixture'] = {'qualification': 'QUALIFIED_PUBLIC_RESEARCH',
                                         'locator': '/value', 'pin': {'sha256': 'c'*64}}
        proposal['retained'] = {'fixture': {'sha256': 'c'*64}, 'analystInput': {'sha256': 'd'*64}}
        campaign.validate_economic_nr(row, proposal)
        for invalid in (None, {}, {'points': None, 'gaps': ['READINESS_ONLY']},
                        {'points': None, 'evaluated': False, 'gaps': ['COMPARABILITY_GAP']}):
            from copy import deepcopy
            bad = deepcopy(proposal)
            bad['receipt']['output']['routes']['A'] = invalid
            bad['receipt']['outputHash'] = digest_json(bad['receipt']['output'])
            with self.assertRaises(ValueError):
                campaign.validate_economic_nr(row, bad)
        row['economicNR']['routes'].pop('A')
        with self.assertRaisesRegex(ValueError, 'CAMPAIGN_GENUINE_NR_ECONOMIC_BASIS'):
            campaign.validate_economic_nr(row, proposal)
        row['economicNR']['routes']['A'] = {'statement': 'Incomplete work', 'refs': ['fixture']}
        output['routes']['A']['gaps'] = ['NO_PROFILE_ANALYST_PROPOSAL']
        proposal['receipt']['outputHash'] = digest_json(output)
        with self.assertRaisesRegex(ValueError, 'CAMPAIGN_GENUINE_NR_ROUTE_UNRESOLVED'):
            campaign.validate_economic_nr(row, proposal)

    def test_signed_historical_carry_has_exclusive_expiry(self):
        with TemporaryDirectory(dir=worker.ROOT / 'outputs/vn30-rollout/acceptance') as directory:
            store = Path(directory)
            private, public = store / 'private.pem', store / 'public.pem'
            subprocess.run(['openssl', 'genrsa', '-out', str(private), '2048'], capture_output=True, check=True)
            subprocess.run(['openssl', 'rsa', '-in', str(private), '-pubout', '-out', str(public)],
                           capture_output=True, check=True)

            def pin(path):
                return {'path': str(path.relative_to(worker.ROOT)), 'sha256': sha256_file(path)}

            old_identity = {'ticker': 'MBB', 'sector': 'BANK', 'methodology': worker.METHOD, 'cutoff': '2026-06-30'}
            old_grant = {'contract': worker.CAMPAIGN, 'status': 'OWNER_AUTHORIZED',
                         'identity': old_identity, 'methodologyPins': {}, 'analyst': 'Analyst', 'reviewer': 'Reviewer'}
            grant_file = store / 'grant.json'
            atomic_json(grant_file, old_grant)
            auth = pin(grant_file)
            output = {'rubricId': 'BQ-MOAT', 'points': 2, 'band': 'Fixture'}
            prior = {'contract': 'vn30-wr01-native-proposal-v2', 'identity': old_identity, 'authorization': auth,
                     'rubric': 'BQ-MOAT', 'receipt': {'status': 'NATIVE_PROPOSED_NUMERIC', 'output': output,
                     'outputHash': digest_json(output)}, 'evidence': {
                         'annual': {'periodEnd': '2025-12-31', 'availableBy': '2026-03-30'}}}
            prior_file = store / 'proposal.json'
            atomic_json(prior_file, prior)
            body = {'contract': 'vn30-wr01-campaign-review-v2', 'authorization': auth['sha256'],
                    'identity': old_identity, 'author': 'Reviewer',
                    'rows': {'BQ-MOAT': {'proposalHash': digest_json(prior), 'disposition': campaign.ACCEPTED,
                             'blockers': [], 'checks': {k: {'statement': 'Fixture', 'refs': ['annual']}
                                                          for k in worker.CHECKS}}}}
            signature = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', str(private)],
                                       input=canonical_json(body).encode(), capture_output=True, check=True).stdout.hex()
            review = store / 'review.json'
            atomic_json(review, {'payload': body, 'sha256': digest_json(body), 'signature': signature})
            current_grant = old_grant | {'identity': old_identity | {'cutoff': '2026-11-30'}}
            current = {'rubric': 'BQ-MOAT', 'evidence': {'update': {}}}
            applicability = {'reviewedAt': '2026-11-30', 'applicable': True, 'materialInvalidation': False,
                             'basis': {'statement': 'Fixture no intervening invalidation', 'refs': ['update']},
                             'nextReviewTrigger': 'Next annual disclosure', 'expiresOn': '2027-03-31'}
            sources = [{'ref': 'annual', 'role': 'DECISIVE', 'periodic': True, 'periodEnd': '2025-12-31',
                        'publicationDate': '2026-03-30', 'nextPublicationBases': {'ISSUER_SCHEDULE': {
                            'date': '2027-03-31', 'authority': 'Fixture calendar', 'calculation': 'Issuer schedule',
                            'limitations': 'Fixture', 'confidence': 'Fixture'}}}]
            row = {'blockers': [], 'historical': {'priorProposal': pin(prior_file), 'priorReview': pin(review),
                                                  'applicability': applicability, 'decisiveEvidence': sources}}
            with patch.object(campaign, 'read', return_value={
                    'grants': [auth], 'reviewerKeys': {auth['sha256']: pin(public)}}):
                self.assertEqual(campaign.validate_historical(row, current, current_grant)['originCutoff'], '2026-06-30')
                applicability['materialInvalidation'] = True
                with self.assertRaisesRegex(ValueError, 'DATED_APPLICABILITY_REQUIRED'):
                    campaign.validate_historical(row, current, current_grant)
                applicability['materialInvalidation'] = False
                applicability['expiresOn'] = '2026-11-30'
                with self.assertRaisesRegex(ValueError, 'PROVISIONAL_EXPIRY_OR_TRIGGER_REQUIRED'):
                    campaign.validate_historical(row, current, current_grant)
