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
