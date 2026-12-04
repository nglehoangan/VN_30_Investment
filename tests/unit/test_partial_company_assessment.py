"""Exact authority and partial release regression in a disposable SQLite copy."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import copy
import json
import sqlite3

from tools.scoring import partial_company_assessment as partial
from tools.scoring import vn30_company_assessment_release as release


class PartialCompanyAssessmentTests(TestCase):
    def test_prepare_reads_exact_research_and_keeps_null(self):
        packet, proposal = partial.prepare()
        self.assertEqual(partial.prepare(), (packet, proposal))
        self.assertIsNone(packet['companyAssessmentScore'])
        self.assertIsNone(packet['reconciledResearchPoints'])
        self.assertEqual(packet['missingRubrics'], ['RG-RISK'])
        self.assertEqual(packet['coverage']['effective'], {'count': 22, 'points': 43, 'weight': 96})
        self.assertEqual(proposal['candidateHash'], partial.digest(packet))

    def test_missing_live_registry_and_wrong_issuer(self):
        with patch.object(partial, 'REGISTRY', partial.ROOT / 'no-test-registry.json'):
            self.assertIsNone(partial.execute('read', 'TCB', 'unused'))
            for mode in ('materialize', 'publish'):
                with self.assertRaisesRegex(ValueError, 'COMPANY_SERVER_REGISTRATION_REQUIRED'):
                    partial.execute(mode, 'TCB', 'unused')
        with self.assertRaisesRegex(ValueError, 'COMPANY_PARTIAL_PILOT_SCOPE'):
            partial.execute('prepare', 'ACB', 'unused')

    def test_immutable_partial_release_with_isolated_exact_authorities(self):
        at = release.now().isoformat()
        with TemporaryDirectory(dir=partial.ROOT) as temporary:
            directory = Path(temporary)
            database = directory / 'isolated.sqlite'
            with closing(release.open_db(partial.ROOT / 'data/vn30.sqlite')) as source, \
                    closing(sqlite3.connect(database)) as target:
                source.backup(target)
            packet, proposal = partial.prepare(database)
            registry = directory / 'registry.json'

            def store(name, value):
                path = directory / name
                path.write_text(value if isinstance(value, str) else json.dumps(value))
                return partial.ca.source_pin(path)

            def owner(name, contract, statement, **record):
                return store(name, dict(record, contract=contract, ownerAuthority='PROJECT_OWNER',
                                        statement=statement, recordedAt=at,
                                        ownerSource=store(name + '.txt', statement)))

            proposal_hash = partial.digest(proposal)
            reviewer = {'contract': 'company-assessment-independent-reviewer-v1',
                        'role': 'INDEPENDENT_FORMAL_REVIEWER', 'scope': packet['identity'],
                        'reference': 'ISOLATED_REVIEWER_FIXTURE', 'recordedAt': at}
            review = {'contract': 'company-assessment-formal-review-v1', 'reviewMode': 'INDEPENDENT_FORMAL',
                      'identity': packet['identity'], 'candidateHash': partial.digest(packet),
                      'methodologyId': packet['methodologyId'], 'datasetHash': packet['admittedDataset']['hash'],
                      'reviewerReference': reviewer['reference'], 'analystReference': 'ISOLATED_ANALYST_FIXTURE',
                      'recordedAt': at, 'rubrics': {}}
            for row in packet['rubrics']:
                item = {'assessmentHash': partial.digest(row),
                        'disposition': 'ACCEPTED_GENUINE_NR' if row['status'] == 'N/R' else 'ACCEPTED_WITH_LIMITATIONS',
                        'verifiedChecks': sorted(partial.ca.REVIEW_CHECKS), 'rationale': 'Fixture validation',
                        'counterevidence': 'Fixture boundary', 'qualifiedEvidence': [packet['draftSource']]}
                if row['status'] == 'PROVISIONAL':
                    item['lifecycle'] = {'historicalOrigin': '2025-12-31', 'reassessmentTriggers': ['Fixture event'],
                        'applicability': {'reviewsThrough': packet['identity']['cutoff'], 'status': 'UPDATE_PENDING',
                                          'validUntil': packet['identity']['cutoff'], 'applicable': True}}
                review['rubrics'][row['id']] = item
            bad = copy.deepcopy(review)
            bad['rubrics']['RG-RISK']['disposition'] = 'ACCEPTED'
            with self.assertRaisesRegex(ValueError, 'COMPANY_RUBRIC_REVIEW_NOT_ACCEPTED'):
                partial.verify_independent_review(packet, bad, reviewer)
            bad = copy.deepcopy(review)
            bad['reviewerReference'] = bad['analystReference']
            with self.assertRaisesRegex(ValueError, 'COMPANY_PARTIAL_INDEPENDENT_REVIEW_REQUIRED'):
                partial.verify_independent_review(packet, bad, reviewer)
            bad = copy.deepcopy(packet)
            bad['companyAssessmentScore'] = bad['assessedPoints']
            with self.assertRaisesRegex(ValueError, 'COMPANY_PARTIAL_COVERAGE_REQUIRED'):
                partial.qualify_rows(bad, packet['rubrics'])

            entry = {'ticker': 'TCB', 'profile': partial.PROFILE, 'database': str(database),
                     'reviewer': store('reviewer.json', reviewer), 'review': store('review.json', review)}
            entry['registration'] = owner('registration.json', 'company-assessment-partial-registration-v1',
                f'Accept and register exact TCB partial Company Assessment executable profile {proposal_hash} for {partial.ca.PURPOSE}',
                proposalHash=proposal_hash, database=str(database))
            entry['reviewAcceptance'] = owner('acceptance.json', 'company-assessment-independent-review-owner-v1',
                f'Accept exact TCB partial Company Assessment independent review {partial.digest(review)} for {partial.ca.PURPOSE}',
                reviewer=entry['reviewer'], review=entry['review'])
            with patch.object(partial, 'REGISTRY', registry):
                store(registry.name, entry)
                self.assertIsNone(partial.execute('read', 'TCB', database))
                payload = partial.execute('check-scoring', 'TCB', database)
                with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_CA02_OWNER_APPROVAL_REQUIRED'):
                    partial.execute('materialize', 'TCB', database)
                entry['scoringAuthority'] = owner('scoring.json', 'company-assessment-executable-owner-v1',
                    payload['ownerStatement'], payloadHash=payload['payloadHash'])
                store(registry.name, entry)
                with self.assertRaisesRegex(ValueError, 'COMPANY_MATERIALIZED_RESULT_REQUIRED'):
                    partial.execute('check-release', 'TCB', database)
                with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_MATERIALIZATION_APPROVAL_REQUIRED'):
                    partial.execute('materialize', 'TCB', database)
                materialization = partial.execute('check-materialization', 'TCB', database)
                entry['materializationAuthority'] = owner('materialization.json',
                    'company-assessment-materialization-owner-v1', materialization['ownerStatement'],
                    subject=materialization['subject'])
                store(registry.name, entry)
                self.assertEqual(partial.execute('materialize', 'TCB', database),
                                 partial.execute('materialize', 'TCB', database))
                subject = partial.execute('check-release', 'TCB', database)
                with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED'):
                    partial.execute('publish', 'TCB', database)
                entry['qualifiedRelease'] = store('qualified.json', {'status': 'QUALIFIED', 'subject': subject['subject'],
                    'target': {'database': str(database)}, 'codeHash': subject['codeHash'],
                    'runtimeArtifacts': [packet['draftSource']]})
                statement = (f"Approve company assessment READ and PUBLISH {subject['subjectHash']} for {partial.ca.PURPOSE}; "
                             f"qualified release {entry['qualifiedRelease']['sha256']}")
                def publication_authority(permissions):
                    entry['publicationAuthority'] = owner('release.json', 'company-assessment-publication-owner-v1',
                        statement, subject=subject['subject'], permissions=permissions, database=str(database),
                        qualifiedRelease=entry['qualifiedRelease'])
                    store(registry.name, entry)
                for permissions in (['READ'], ['PUBLISH']):
                    publication_authority(permissions)
                    for mode in ('read', 'publish'):
                        with self.assertRaisesRegex(ValueError, 'COMPANY_PUBLICATION_SUBJECT_OR_PERMISSION'):
                            partial.execute(mode, 'TCB', database)
                publication_authority(['READ', 'PUBLISH'])
                self.assertIsNone(partial.execute('read', 'TCB', database))
                result = partial.execute('publish', 'TCB', database)
                self.assertEqual(result, partial.execute('publish', 'TCB', database))
                self.assertEqual(result, partial.execute('read', 'TCB', database))
                self.assertIsNone(result['card']['companyAssessmentScore'])
                nr = next(row for row in result['card']['rubrics'] if row['id'] == 'RG-RISK')
                self.assertIsNone(nr['effectivePoints'])
                self.assertIsNone(nr['directCurrentPoints'])
                with closing(release.open_db(database)) as readback:
                    self.assertEqual(readback.execute('pragma integrity_check').fetchall(), [('ok',)])
