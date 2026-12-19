"""Build the scoped BANK execution proposal from verified live admission and CA01."""
import json
from pathlib import Path

from tools.scoring import vn30_company_assessment as ca
from tools.scoring import vn30_company_assessment_release as release

DIRECTORY = ca.ROOT / 'docs/fundamental-data-engine/acb-autonomous-production/2026-11-30'


def prepare(live_prepare):
    packet = live_prepare['candidate']
    assert live_prepare['status'] == 'CA01_REVIEW_CANDIDATE'
    assert packet['purpose'] == ca.PURPOSE and packet['identity']['ticker'] == 'ACB'
    assert packet['identity']['sector'] == 'BANK' and packet['identity']['cutoff'] == '2026-11-30'
    review_path = DIRECTORY / 'ACB_CA01_REVIEW_CANDIDATE.json'
    proposal = json.loads(review_path.read_bytes())
    review = proposal['review']
    at = release.verify_review(packet, review, proposal['binding'])
    owner = ca.source_pin(DIRECTORY / 'ACB_CA01_OWNER_APPROVAL.json')
    release.verify_owner(owner, 'company-assessment-self-review-owner-v1',
                         release.review_policy_statement(packet, review), at)
    ca.validate_coverage(packet['rubrics'], packet['coverage'], 40)
    code = [ca.source_pin(ca.ROOT / path) for path in (
        'tools/scoring/acb_ca02_prepare.py', 'tools/scoring/acb_live_company_prepare.py',
        'tools/scoring/vn30_company_assessment_prepare.py', 'tools/scoring/vn30_company_assessment.py',
        'tools/scoring/vn30_company_assessment_release.py',
        'src/infrastructure/source-admission/company-bank-incremental.ts')]
    payload = {
        'contract': 'company-assessment-bank-executable-proposal-v1',
        'purpose': ca.PURPOSE, 'identity': packet['identity'],
        'database': str(ca.ROOT / 'data/vn30.sqlite'),
        'dataset': packet['admittedDatasetBinding'],
        'candidateHash': ca.digest(packet), 'reviewHash': ca.digest(review), 'reviewPolicy': owner,
        'reviewCandidate': ca.source_pin(review_path),
        'methodology': packet['reviewSources'], 'methodologyId': packet['methodologyId'],
        'methodologyVersion': packet['methodologyVersion'], 'code': code,
        'investmentActionability': 'BLOCKED', 'rankingEligibility': 'INELIGIBLE',
    }
    return {'status': 'PROPOSED_PENDING_BANK_RELEASE_EXECUTABLE_REGISTRATION', 'payload': payload,
            'payloadHash': ca.digest(payload), 'formalScoringAuthorized': False,
            'blocker': 'COMPANY_BANK_SERVER_RELEASE_REGISTRATION_REQUIRED'}


if __name__ == '__main__':
    import sys
    print(json.dumps(prepare(json.loads(Path(sys.argv[1]).read_bytes())), ensure_ascii=False, indent=2))
