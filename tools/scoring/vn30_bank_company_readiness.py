"""Read-only BANK candidate preparation using the Company Assessment review schema."""
from contextlib import closing
from decimal import Decimal
import json
import sqlite3
from urllib.parse import parse_qs, urlparse

from vn30_company_assessment import ROOT, PURPOSE, check_lifecycle, review_request, source_pin
from vn30_research_readiness import require, validate_coverage
from control import digest, pinned
from vn30_score import DB

DOCS = ROOT / 'docs/fundamental-data-engine'
BASELINE = DOCS / 'acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json'
DATASET = DOCS / 'acb-full-reassessment/2026-11-30/ACB_SUCCESSOR_DATASET_MANIFEST.json'
CANONICAL = DOCS / 'vn30-research-consolidation/fa01-fa05-v1.0/VN30_23_RUBRIC_ASSESSMENT_MATRIX.json'
METHODOLOGY = 'current-company-assessment-bank-approved-ledger-candidate-v1.0'
# These route versions come from the corresponding approved category records.
ROUTE_VERSIONS = {
    'BQ-MOAT': 'BQ-MOAT Evidence Sufficiency v1.0 / approved historical carry',
    'FH-BS': 'WP2 BANK Direct',
    'RG-GOV': 'WP6 Risk & Governance v1.0',
    'RG-UNC': 'WP6 Risk & Governance v1.0',
    'CA-PSV': 'WP7 Capital Allocation v1.0',
}


def read(pin):
    return json.loads(pinned(ROOT, pin))


def fact_binding(identity):
    manifest_pin = source_pin(DATASET)
    manifest = read(manifest_pin)
    membership = manifest['membership']
    require(membership['universe'] == identity['universe'] and membership['exchange'] == identity['exchange'] and
            manifest['securityId'] == identity['securityId'] and manifest['ticker'] == identity['ticker'] and
            manifest['sector'] == identity['sector'] and manifest['cutoff'] == identity['cutoff'], 'BANK_CANDIDATE_IDENTITY')
    facts = manifest['retainedFacts']
    with closing(sqlite3.connect(DB.as_uri() + '?mode=ro&immutable=1', uri=True)) as db:
        prior = manifest['predecessor']
        stored = db.execute('SELECT body_hash FROM current_financial_dataset WHERE id=?', (prior['datasetId'],)).fetchone()
        require(stored == (prior['sqliteBodySha256'],), 'BANK_PREDECESSOR_DATASET_HASH')
        for fact in facts:
            pinned(ROOT, fact['raw'])
            stored = db.execute('SELECT body_hash, body FROM current_financial_fact WHERE id=?', (fact['id'],)).fetchone()
            require(stored is not None and stored[0] == fact['hash'], 'BANK_PREDECESSOR_FACT_HASH')
            body = json.loads(stored[1])
            require(all(body[key] == fact[key] for key in ('itemId','value','scope','period')) and
                    body['evidence']['classification'] == 'FACT' and body['evidence']['unit'] == fact['unit'], 'BANK_PREDECESSOR_FACT_CONTENT')
    market = next(x for x in manifest['changes'] if x['item'] == 'RAW_CLOSE')
    records = read(market['raw'])
    query = parse_qs(urlparse(market['sourceUrl']).query)
    trade_date = '/'.join(reversed(identity['cutoff'].split('-')))
    require(records['Success'] is True and records['Data']['TotalCount'] == len(records['Data']['Data']) == 1 and
            query['ExchangeType'] == [identity['exchange']] and query['Symbol'] == [identity['ticker']] and
            market['observationDate'] == identity['cutoff'] and market['unit'] == 'VND_PER_SHARE' and
            market['pointer'] == '/Data/Data/0/GiaDongCua', 'BANK_RAW_CLOSE_LINEAGE')
    record = records['Data']['Data'][0]
    close = Decimal(str(record['GiaDongCua'])) * 1000
    require(record['Symbol'] == identity['ticker'] and record['Ngay'] == trade_date and close > 0 and
            close == Decimal(market['newValue']), 'BANK_RAW_CLOSE_TRANSFORM')
    require(market['originalReceivedDate'] >= identity['cutoff'], 'BANK_MARKET_RECEIPT_DATE')
    shares = next(x for x in manifest['changes'] if x['item'] == 'SHARES_AND_ACTIONS')
    pinned(ROOT, shares['anchor']['lineage']['review'])
    return {'contract':'company-bank-factual-dataset-binding-candidate-v1','identity':identity,
            'manifest':manifest_pin,'predecessor':manifest['predecessor'],'facts':facts,
            'market':{**market,'observationValidation':'PASSED_RETAINED_BYTES','transform':'GiaDongCua × 1000',
                      'value':str(close),'admission':'NOT_ADMITTED','historicalPITQualified':False},
            'shares':shares,'admittedDataset':None,'status':'UNADMITTED_SUCCESSOR_CANDIDATE',
            'blockingContracts':manifest['blockers']}


def lifecycle(row, cutoff):
    score = row['score']
    if score['validity'] != 'PROVISIONAL':
        return None, None
    origin = score.get('underlyingAssessmentCutoff') or score.get('financialPeriod')
    inherited = score.get('inheritance') or {}
    review_date = inherited.get('reviewThrough') or score['reviewCutoff']
    require(review_date == cutoff and (inherited or score['basis'] == 'LATEST_VALID_HISTORICAL_ASSESSMENT'),
            'BANK_APPROVED_HISTORICAL_CARRY')
    # Translate only the envelope. Keep original applicability, reason and expiry verbatim in lineage.
    return origin, {'reviewThrough':review_date,'status':inherited.get('status',score.get('updateStatus') or 'UPDATE_PENDING'),
                    'validUntil':inherited.get('validUntil'),'applicable':True,'events':inherited.get('events',[])}


def reconcile(identity, inventory):
    baseline_pin = source_pin(BASELINE)
    baseline = read(baseline_pin)
    approval = pinned(ROOT, baseline['ownerAcceptance']['source']).decode()
    require(baseline['status'] == 'APPROVED_RESEARCH_BASELINE' and baseline['economicResearchLifecycle'] == 'CLOSED' and
            'Approve the complete 23-rubric ACB research ledger' in approval and
            baseline['identity'] == {'ticker':identity['ticker'],'sector':identity['sector'],'economicCutoff':identity['cutoff']},
            'BANK_APPROVED_BASELINE_SCOPE')
    for key in ('validation','replay','methodologyRegistry','collector'):
        pinned(ROOT, baseline[key])
    for key in ('evidence','protectedApprovedBaselines','acceptedPredecessorCampaigns'):
        for item in baseline[key]:
            pinned(ROOT,item)
    for method in baseline['approvedMethodologies']:
        for item in method['approvalAndSources'] + method['executables']:
            pinned(ROOT,item)
    result = read(baseline['approvedResult'])
    matrix_pin = source_pin(CANONICAL)
    canonical = {row['rubric']: row for row in read(matrix_pin)['rubrics']}
    ledger = result['ledger']
    require(set(canonical) == {r['id'] for r in ledger}, 'BANK_CANONICAL_COVERAGE')
    binding = fact_binding(identity)
    rows, compatibility = [], []
    for item in ledger:
        key, score = item['id'], item['score']
        rubric = canonical[key]
        require(item['maximum'] == rubric['maximum'], 'BANK_CANONICAL_WEIGHT')
        origin, applicability = lifecycle(item, identity['cutoff'])
        qualification = score.get('routeQualification') or {}
        methodology = (score.get('method') or score.get('methodology') or qualification.get('methodologyVersion') or
                       qualification.get('methodology') or ROUTE_VERSIONS.get(key) or
                       (item.get('assessment') or {}).get('methodology'))
        if key == 'CA-DIST':
            methodology = 'WP7 Capital Allocation v1.0 / public-information-financial-analyst-v1.0 PA05'
        require(bool(methodology and item['route']), f'BANK_RESEARCH_ROUTE_IDENTITY:{key}')
        triggers = score.get('reassessmentTriggers') or (result['triggers'] if key == 'RG-RISK' else [
            'Retain original assessment applicability and reassessment criteria from source row'])
        row = {'id':key,'category':rubric['category'],'max':item['maximum'],'fy2025Points':item['historicalPoints'],
               'directCurrentPoints':item['directCurrentPoints'],'latestValidPoints':item['latestValidPoints'],
               'effectivePoints':score['points'],'status':score['validity'],'route':item['route'],
               'methodology':methodology,'confidence':{'total':item['confidence']},'applicability':applicability,
               'limitations':score.get('limitations'),'pendingEvidence':score.get('materialDependencies'),
               'historicalOrigin':origin,'reassessmentTriggers':triggers,
               'lineage':{'researchResult':baseline['approvedResult'],'researchRowHash':digest(item),
                          'categoryArtifacts':[baseline['approvedResult']]}}
        check_lifecycle(row, identity['cutoff'])
        rows.append(row)
        compatibility.append({**row,'classification':'AUTHORITY_REQUIRED',
                              'mechanicalSupport':'ADAPTER_VALIDATED_RESEARCH_TO_COMPANY_REVIEW_SCHEMA',
                              'existingFormalSupport':'FPT release is exact-scope; no BANK registration for this purpose',
                              'requiredBinding':'Exact BANK dataset, compatibility, reviewer and executable acceptance',
                              'researchLimitations':{'original':item,'treasury':result['treasury']['disposition'] if key=='CA-DIST' else None,
                                'acbi':baseline['ACBI'] if key=='RG-RISK' else None}})
    total = sum(row['effectivePoints'] for row in rows)
    coverage = {'effective':{'count':len(rows),'weight':sum(r['max'] for r in rows),'points':total},
                'confirmedCurrent':baseline['coverage']['CONFIRMED_CURRENT'],
                'provisional':baseline['coverage']['PROVISIONAL'],
                'genuineNR':{'count':0,'weight':0,'points':0},'completedAssessments':len(rows)}
    validate_coverage(rows,coverage,total)
    require(total == baseline['researchScore'] and total == result['totals']['points'], 'BANK_APPROVED_SCORE_MISMATCH')
    packet = {'contract':'company-assessment-candidate-v1','purpose':PURPOSE,'identity':identity,
              'methodologyId':METHODOLOGY,'methodologyVersion':'1.0.0',
              'scoringValidity':'PENDING_FORMAL_REVIEW_AND_AUTHORITY','companyAssessmentScore':None,
              'reconciledResearchPoints':total,'coverage':coverage,
              'categories':[{'id':key,'max':value['weight'],'points':value['points']}
                            for key,value in baseline['workPackages'].items()],'rubrics':rows,
              'riskAssessment':{'stage0':'PENDING','externalStage0':'PENDING','hardVeto':'PENDING',
                'financialSurvivability':'NOT_ASSESSED','formalResidualRisk':'NOT_RATED','formalLiquidity':'NOT_ASSESSED',
                'formalStress':'NOT_ASSESSED','m1':'PENDING','m1Review':'PENDING',
                'analystResidualRisk':'ELEVATED_CONTROLLED_RESEARCH_ONLY',
                'unresolved':'Formal BANK admission, ACB binding and scoped authority are pending.'},
              'rankingEligibility':'INELIGIBLE','investmentActionability':'BLOCKED','publicationEligibility':'PENDING',
              'reviewSources':{'baseline':baseline_pin,'canonicalRubrics':matrix_pin,'methodologyRegistry':baseline['methodologyRegistry']},
              'datasetCandidateHash':digest(binding),'compatibilityHash':digest(compatibility)}
    return {'check':'FORMAL_EQUIVALENT_LEDGER_RECONCILED','datasetBinding':binding,'datasetCandidateHash':digest(binding),
            'matrix':compatibility,'candidate':packet,'reviewRequest':review_request(packet),
            'authorityCandidate':{'status':'PROPOSED_ONLY','code':[
                source_pin(ROOT/'tools/scoring/vn30_bank_company_readiness.py'),
                source_pin(ROOT/'tools/scoring/vn30_company_assessment_prepare.py')],
                'candidateHash':digest(packet),'datasetCandidateHash':digest(binding),'admittedDatasetHash':None,
                'trustedReviewHash':None,'scopedExecutionPayloadHash':None,'publicationPayloadHash':None,
                'inventoryAtCutoff':inventory}}
