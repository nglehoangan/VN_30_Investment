#!/usr/bin/env python3
"""Verify the November ACB factual successor intent without changing admission state."""
import hashlib
import json
from decimal import Decimal
from pathlib import Path

from vn30_bank_company_readiness import DOCS, fact_binding
from vn30_company_assessment import PURPOSE, ROOT, source_pin
from control import digest, pinned


OUT = DOCS / 'acb-formal-blocker-resolution/2026-11-30'
PRIOR = DOCS / 'acb-formal-publication-readiness/2026-11-30'
SOURCES = DOCS / 'acb-public-information-resolution/2026-11-30'
LEGACY_REQ = DOCS / (
    'acb-scoring-readiness/2026-11-19/dataset-binding/BANK_REQUIREMENTS_CANDIDATE.json'
)


def read(path: Path):
    return json.loads(pinned(ROOT, source_pin(path)))


def prepare():
    prior = read(PRIOR / 'ACB_FORMAL_DATASET_BINDING.json')
    identity = prior['identity']
    binding = fact_binding(identity)
    if digest(prior) != digest(binding):
        raise ValueError('BANK_PRIOR_CANDIDATE_DRIFT')
    shares = binding['shares']
    anchor = shares['anchor']
    review = read(ROOT / anchor['lineage']['review']['path'])
    evidence = review['shares']['anchorEvidence']
    pdf = {'path': evidence['pdfPath'], 'sha256': evidence['pdfSha256']}
    pinned(ROOT, pdf)
    treasury = source_pin(SOURCES / 'treasury-receipt.json')
    if json.loads(pinned(ROOT, treasury))['coverageComplete'] is not False:
        raise ValueError('BANK_TREASURY_LIMITATION_DRIFT')
    cutoff = identity['cutoff']
    share_scope = {
        'contract': 'acb-bank-share-action-acceptance-proposal-v1',
        'identity': identity,
        'purpose': PURPOSE,
        'unit': 'SHARES',
        'value': anchor['value'],
        'scope': 'ISSUER_COMMON_ISSUED_AND_OUTSTANDING',
        'reportingDate': review['shares']['anchor'],
        'anchor': {'source': pdf, 'physicalPage': evidence['physicalPage']},
        'priorReview': anchor['lineage']['review'],
        'reviewWindow': shares['window'],
        'corroboration': shares['sources'],
        'treasuryCapture': treasury,
        'limitation': 'NO_EFFECTIVE_SHARE_CHANGE_IDENTIFIED_IN_REVIEWED_EVIDENCE',
        'treasuryCoverage': 'COVERAGE_INCOMPLETE',
        'vsdcObservation': {'date': '2026-11-27', 'basis': 'REGISTERED_SHARES_ONLY'},
        'prohibitedInterpretations': [
            'COMPLETE_TREASURY_COVERAGE', 'CERTIFIED_NO_EVENT',
            'NEW_OUTSTANDING_SHARE_OBSERVATION', 'HISTORICAL_PIT', 'SCORING_OR_PUBLICATION_AUTHORITY',
        ],
    }
    req = {**read(LEGACY_REQ), 'cutoff': cutoff}
    expected = {(f['itemId'], f['scope'], f['period']['start'], f['period']['end'], f['unit'])
                for f in binding['facts']}
    actual = {(f['itemId'], f['scope'], f['start'], f['end'], f['unit']) for f in req['financial']}
    if actual != expected or len(req['financial']) != len(binding['facts']):
        raise ValueError('BANK_REQUIREMENTS_COVERAGE_DRIFT')
    price = read(OUT / 'ACB_CAFEF_OBSERVATION_RECEIPT.json')
    capture = json.loads(pinned(ROOT, price['rawCapture']))
    match = [row for row in capture['prices'] if row['date'] == cutoff]
    if len(match) != 1:
        raise ValueError('BANK_MARKET_DATE_SCOPE')
    row = match[0]
    request = price['request']
    raw_request = next(q for q in capture['requests'] if q['sha256'] == row['responseSha256']
                       and q['receivedAt'] == row['receivedAt'] and q['url'] == row['sourceUrl'])
    raw_response = raw_request['rawResponse']
    if (capture['symbol'] != identity['ticker'] or capture['exchange'] != identity['exchange']
            or {k: v for k, v in raw_request.items() if k != 'rawResponse'} != request
            or request['httpStatus'] != 200
            or hashlib.sha256(raw_response.encode()).hexdigest() != request['sha256']
            or json.loads(raw_response)['Data']['Data'] != [row['raw']]
            or Decimal(str(row['raw']['GiaDongCua'])) * 1000 != Decimal(price['valueVndPerShare'])
            or price['marketBoundaryResult'] != 'ROW_SCHEMA_CHANGE_SUSPEND'):
        raise ValueError('BANK_MARKET_RECEIPT_SCOPE')
    plan = {
        'contract': 'acb-bank-incremental-successor-plan-v1',
        'identity': identity,
        'purpose': PURPOSE,
        'predecessor': binding['predecessor'],
        'reuseFactsByExactIdAndHash': binding['facts'],
        'requirements': req,
        'marketEvidence': source_pin(OUT / 'ACB_CAFEF_OBSERVATION_RECEIPT.json'),
        'shareActionAcceptanceHash': digest(share_scope),
        'code': [source_pin(ROOT / 'app/server/acb-bank-admission-v2.ts'),
                 source_pin(ROOT / 'tools/scoring/acb_november_admission_plan.py')],
        'pendingExecutionInputs': {
            'acceptedMarketLink': None,
            'shareActionOwnerReceipt': None,
            'companyPurposeAdmissionRegistration': None,
        },
        'officialDataset': None,
        'grantsScoring': False,
        'grantsPublication': False,
        'grantsHistoricalPIT': False,
    }
    authority = read(PRIOR / 'ACB_COMPANY_ASSESSMENT_AUTHORITY_CANDIDATE.json')
    candidate = authority['candidate']
    release = {
        'contract': 'acb-company-assessment-release-binding-template-v1',
        'scope': identity,
        'purpose': PURPOSE,
        'datasetPlanHash': digest(plan),
        'reviewSources': candidate['reviewSources'],
        'compatibilityHash': candidate['compatibilityHash'],
        'researchCandidateHash': digest(candidate),
        'rubricLedgerHash': digest(candidate['rubrics']),
        'publicInformationRoutes': ['PA01', 'PA02', 'PA03', 'PA04', 'PA05'],
        'reviewRequest': authority['reviewRequest'],
        'bankAdapter': plan['code'][0],
        'requiredResolvedFields': {
            'admittedDatasetId': None, 'admittedDatasetHash': None,
            'finalReviewRequestHash': None, 'trustedReviewHash': None,
            'productionExecutableApprovalHash': None, 'releaseApprovalHash': None,
        },
        'registration': 'PROPOSED_ONLY',
    }
    return {'shareAction': share_scope, 'shareActionDigest': digest(share_scope),
            'datasetPlan': plan, 'datasetPlanDigest': digest(plan),
            'releaseBinding': release, 'releaseBindingDigest': digest(release)}


if __name__ == '__main__':
    print(json.dumps(prepare(), indent=2, ensure_ascii=False))
