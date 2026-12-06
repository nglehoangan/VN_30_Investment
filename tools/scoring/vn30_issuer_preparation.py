"""Prepare a retained BANK evidence packet without invoking an economic worker."""
import json
from hashlib import sha256

from control import ROOT, Rollout, atomic, digest, pinned
from tools.scoring.vn30_research_worker import MODES, methodology_pins, resolve_worker
from tools.scoring.vn30_score import SECTORS as SECTOR_REFERENCE

VERSION = 'vn30-bank-issuer-preparation-v1'


def issuer_inventory(symbol):
    """Keep presentation and historical receipts in their original roles."""
    paths = {
        'statements': f'data/manual-extracted-pdf/{symbol}.json',
        'notes': f'data/manual-extracted-pdf/notes/{symbol}.json',
        'combined': f'data/combine/{symbol}.json',
        'provider': f'data/manual-extracted-api/{symbol}.json',
        'rawPriceHistory': f'data/market-history/cafef/{symbol}.json',
        'annualItemDecisions': (
            'docs/fundamental-data-engine/scoring-dataset-acceptance/'
            f'2026-11-04/fy2025-item-acceptance-v1/issuers/{symbol}.json'
        ),
    }
    inventory = {}
    for role, relative in paths.items():
        path = ROOT / relative
        if not path.is_file():
            inventory[role] = {'path': relative, 'state': 'ABSENT_AT_STANDARD_PATH'}
            continue
        raw = path.read_bytes()
        document = json.loads(raw)
        identity_key = 'symbol' if role == 'rawPriceHistory' else 'ticker'
        if document.get(identity_key) != symbol:
            raise ValueError('RETAINED_ISSUER_IDENTITY_MISMATCH: ' + relative)
        entry = {'pin': {'path': relative, 'sha256': sha256(raw).hexdigest()},
                 'state': 'RETAINED_PENDING_SCOPE_CHECK', 'sourceStatus': document.get('status')}
        if role in ('statements', 'combined'):
            entry['reportPeriods'] = {report: list(body['periods'])
                                      for report, body in document['reports'].items()}
        if role == 'statements':
            entry['mappingCandidates'] = [
                {'report': report, 'period': period, 'variant': variant['id'],
                 'scopeCandidate': variant.get('reportingScope'), 'scopeStatus': variant.get('scopeStatus'),
                 'source': variant['source'],
                 'locator': f'/reports/{report}/periods/{period}/variants/{index}'}
                for report, body in document['reports'].items()
                for period, cells in body['periods'].items() if not period.startswith('UNRESOLVED')
                for index, variant in enumerate(cells['variants'])
            ]
        if role == 'annualItemDecisions':
            entry['scopedDecisions'] = []
            for item in document['items']:
                if item['ticker'] != symbol:
                    raise ValueError('RETAINED_ITEM_ISSUER_MISMATCH')
                ref = item.get('evidence')
                if ref and 'sha256' in ref:
                    pinned(ROOT, ref)
                entry['scopedDecisions'].append({
                    key: item.get(key) for key in ('id', 'status', 'acceptedForUse', 'issuerContextRecordIds',
                                                   'evidence', 'remaining')
                })
        if role == 'notes':
            entry['documents'] = [{'sourceHash': doc['sourceHash'], 'pdfPaths': doc['pdfPaths'],
                                   'pageCount': doc['pageCount'], 'identity': doc.get('identity')}
                                  for doc in document['documents']]
        inventory[role] = entry
    return inventory


def prepare_bank(context, policy):
    request = context['request']
    symbol = request['ticker']
    expected = {key: request[key] for key in ('ticker', 'securityId', 'sector')}
    reference = json.loads(pinned(ROOT, SECTOR_REFERENCE))
    sectors = reference['content']['sectors']
    if reference['status'] != 'ACCEPTED' or request.get('sector') != 'BANK' or expected not in sectors:
        raise ValueError('BANK_SECTOR_REFERENCE_MISMATCH')

    wr01 = policy['wr01']
    matrix = json.loads(pinned(ROOT, wr01['rubricMatrix']))['rubrics']
    catalog = json.loads(pinned(ROOT, wr01['researchCatalog']))['rubrics']
    if {row['rubric'] for row in matrix} != set(wr01['rubrics']) or set(catalog) != set(wr01['rubrics']):
        raise ValueError('BANK_PREPARATION_RUBRIC_SCOPE')
    inventory = issuer_inventory(symbol)
    rows = {}
    for rubric in matrix:
        key = rubric['rubric']
        native = catalog[key]
        for pin in native['sourceModules'] + native['lifecycleModules']:
            pinned(ROOT, pin)
        rows[key] = {
            'nativeOrder': native['nativeOrder'],
            'nativeModulePins': native['sourceModules'],
            'lifecycleModulePins': native['lifecycleModules'],
            'methodSources': rubric['sources'],
            'sectorDispatch': rubric['sectorDispatch'],
            'evidenceRequirements': rubric['mandatoryFacts'],
            'calculationRequirements': rubric['analystCalculations'],
            'materialCounterevidence': rubric['materialCounterevidence'],
            'approvedProxyCandidate': rubric['approvedProxy'],
            'boundedFallbackCandidate': rubric['boundedFallback'],
            'bankEvidenceContracts': ['docs/03 SCORING/SECTOR_NORMALIZATION.md',
                                      'docs/03 SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md'],
            'historicalRule': rubric['provisionalApplicability'],
            'historicalStatus': 'REQUIRES_EXACT_PRIOR_AND_APPLICABILITY_REVIEW',
            'bindingStatus': native['bindingStatus'],
            'status': 'EVIDENCE_AND_BINDING_REVIEW_REQUIRED',
            'approvedExternalTransitions': [],
        }

    worker = resolve_worker(MODES[0], request['sector'])
    return {
        'contract': VERSION,
        'context': context,
        'retainedInventory': inventory,
        'sectorReference': SECTOR_REFERENCE,
        'workerCandidate': {'registrationHash': digest(worker), 'mode': MODES[0],
                            'methodologyPins': methodology_pins()},
        'mappingReview': {'status': 'UNREGISTERED_CANDIDATE', 'inputRole': 'statements',
                          'requirements': ['caption and cell locator', 'period and revision',
                                           'consolidation and attribution', 'native unit and sign',
                                           'availability and source hash']},
        'rubrics': rows,
        'freezeReview': {'status': 'CANDIDATE_ONLY', 'qualifiedSources': {},
                         'unresolvedDependencies': list(rows)},
        'reviewAssignment': {'status': 'PENDING_DISTINCT_IDENTITIES', 'scope': list(rows),
                             'ticker': symbol, 'cutoff': request['referenceDate'],
                             'analyst': None, 'independentReviewer': None,
                             'maxLinkedRevisions': wr01['review']['maxLinkedRevisions']},
        'approvalSubjects': [],
        'workersInvoked': 0,
    }


def checkpoint_bank(context, policy, store, universe):
    rollout = Rollout(store, universe)
    with rollout.lock():
        packet = prepare_bank(context, policy)
        identity = digest(packet)
        path = rollout.store / context['request']['ticker'] / context['executionId'] / (identity + '.json')
        # Immutable compare verifies existing bytes and leaves a completed checkpoint untouched.
        atomic(path, packet, immutable=True)
    return {'checkpoint': str(path), 'checkpointHash': sha256(path.read_bytes()).hexdigest(),
            'executionId': context['executionId'], 'rubricsPrepared': len(packet['rubrics']),
            'approvalSubjects': packet['approvalSubjects'], 'workersInvoked': 0}
