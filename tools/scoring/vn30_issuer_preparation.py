"""Prepare a retained BANK evidence packet without invoking an economic worker."""
import json
from hashlib import sha256
from pathlib import Path
from re import fullmatch

from control import ROOT, Rollout, atomic, day, digest, pinned
from tools.maintenance.campaign_retention import durable_store
from tools.scoring.vn30_research_worker import MODES, methodology_pins, resolve_worker
from tools.scoring.vn30_score import SECTORS as SECTOR_REFERENCE

VERSION = 'vn30-bank-issuer-preparation-v1'
BANK_STATEMENT_CONCEPTS = {
    'TOTAL_ASSETS', 'TOTAL_EQUITY', 'NET_INCOME', 'BANK_GROSS_CUSTOMER_LOANS',
    'BANK_CUSTOMER_DEPOSITS', 'BANK_RESERVE_GENERAL', 'BANK_RESERVE_SPECIFIC',
}


def bank_catalog_candidates(cells, bindings):
    """Project explicit statement mappings into the existing BANK admission vocabulary."""
    if not set(bindings) <= BANK_STATEMENT_CONCEPTS:
        raise ValueError('BANK_MAPPING_CONCEPT_OUT_OF_SCOPE')
    if len(set(bindings.values())) != len(bindings):
        raise ValueError('BANK_MAPPING_DUPLICATE_OPERAND')
    candidates = []
    for concept, ref in sorted(bindings.items()):
        cell = cells[ref]
        start, _, end = cell['period'].partition('/')
        if (cell['unit'] != 'MILLION_VND' or cell['attribution'] != 'CONSOLIDATED' or
                bool(end) != (concept == 'NET_INCOME') or
                (concept.startswith('BANK_RESERVE_') and int(cell['value']) < 0)):
            raise ValueError('BANK_CATALOG_CANDIDATE_DIMENSIONS')
        candidates.append({
            'concept': concept, 'start': start, 'end': end or start, 'scope': 'CONSOLIDATED',
            'native': cell['value'], 'unit': cell['unit'], 'page': cell['pdfPage'],
            'locator': cell['caption'], 'mappingRef': ref,
        })
    return candidates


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


def prepare_bank(context, policy, *, inventory=None, preflight_identity=None):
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
    release = None
    if preflight_identity is not None:
        from tools.scoring.vn30_sg01_release import resolve
        if (any(request[k] != preflight_identity[k] for k in ('ticker', 'securityId', 'sector', 'universe', 'exchange'))
                or request['referenceDate'] != preflight_identity['cutoff']
                or request['purpose'] != 'RETROSPECTIVE_RESEARCH'):
            raise ValueError('SG01_RELEASE_SCOPE')
        catalog, release = resolve(preflight_identity, catalog)
    if inventory is None:
        inventory = issuer_inventory(symbol)
    rows = {}
    pin_checks = {}
    for rubric in matrix:
        key = rubric['rubric']
        native = catalog[key]
        drift = []
        for pin in native['sourceModules'] + native['lifecycleModules']:
            reference = (pin['path'], pin['sha256'])
            if reference not in pin_checks:
                try:
                    pinned(ROOT, pin)
                    pin_checks[reference] = None
                except ValueError as error:
                    if str(error) not in ('UNIVERSE_SOURCE_HASH_MISMATCH', 'SOURCE_PATH_ESCAPE_OR_MISSING'):
                        raise
                    path = (ROOT / pin['path']).resolve()
                    observed = sha256(path.read_bytes()).hexdigest() if path.is_relative_to(ROOT) and path.is_file() else None
                    pin_checks[reference] = {'pin': pin, 'observedSha256': observed, 'reason': str(error)}
            if pin_checks[reference]:
                drift.append(pin)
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
            'status': 'EXECUTABLE_PIN_DRIFT' if drift else 'EVIDENCE_AND_BINDING_REVIEW_REQUIRED',
            'unresolvedExecutablePins': drift,
            'approvedExternalTransitions': [],
        }

    from tools.scoring.wp5_bank_host import METHOD as wp5_method, MODULE as wp5_module

    worker = resolve_worker(MODES[0], request['sector'])
    return {
        **({'executableRelease': release} if release else {}),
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
        'nativePinBlockers': [row for row in pin_checks.values() if row],
        'bankValuationRoute': {
            'methodology': wp5_method, 'module': wp5_module,
            'state': 'EXACT_HOST_AND_ISSUER_SCOPE_REQUIRED', 'legacyFallbackAllowed': False,
        },
        'freezeReview': {'status': 'CANDIDATE_ONLY', 'qualifiedSources': {},
                         'unresolvedDependencies': list(rows)},
        'reviewAssignment': {'status': 'PENDING_DISTINCT_IDENTITIES', 'scope': list(rows),
                             'ticker': symbol, 'cutoff': request['referenceDate'],
                             'analyst': None, 'independentReviewer': None,
                             'maxLinkedRevisions': wr01['review']['maxLinkedRevisions']},
        'approvalSubjects': [],
        'workersInvoked': 0,
    }


def bind_retained_mapping(context, policy, mapping_path, campaign):
    """Resume a BANK preparation with reviewed-cell candidates, without promoting facts."""
    path = Path(mapping_path).resolve()
    if not path.is_relative_to(campaign) or not durable_store(ROOT, campaign):
        raise ValueError('BANK_MAPPING_REQUIRES_ISOLATED_CAMPAIGN')
    raw = path.read_bytes()
    mapping = json.loads(raw)
    predecessor = mapping['checkpoint']
    packet = json.loads(pinned(ROOT, predecessor))
    if (mapping['context'] != context or packet['context'] != context or
            packet['contract'] != VERSION or mapping['status'] != 'REVIEW_CANDIDATE_ONLY' or
            not (ROOT / predecessor['path']).resolve().is_relative_to(campaign)):
        raise ValueError('BANK_MAPPING_PREDECESSOR_SCOPE')
    if packet.get('nativePinBlockers'):
        raise ValueError('SG01_NATIVE_CATALOG_PIN_DRIFT')
    rubric_ids = set(policy['wr01']['rubrics'])
    if set(mapping['rubrics']) != rubric_ids or set(packet['rubrics']) != rubric_ids:
        raise ValueError('BANK_MAPPING_RUBRIC_SCOPE')

    cutoff = context['request']['referenceDate']
    source = mapping['financialSource']
    if not pinned(ROOT, source['pin']).startswith(b'%PDF-'):
        raise ValueError('BANK_MAPPING_PDF_REQUIRED')
    for pin in (mapping['priceSource']['pin'], mapping['priceSource']['unitPolicy']):
        pinned(ROOT, pin)
    cells = mapping['financialMapping']
    for cell in cells.values():
        dates = [day(value) for value in cell['period'].split('/')]
        if (len(dates) not in (1, 2) or dates != sorted(dates) or
                dates[-1] > day(source['disclosureDate']) or day(source['disclosureDate']) > cutoff or
                type(cell['pdfPage']) is not int or cell['pdfPage'] <= 0 or not cell['caption'] or
                not fullmatch(r'-?[0-9]+', cell['value']) or
                cell['unit'] not in {'MILLION_VND', 'VND_PER_SHARE', 'SHARES'}):
            raise ValueError('BANK_MAPPING_CELL_DIMENSIONS')

    for key, row in packet['rubrics'].items():
        incoming = mapping['rubrics'][key]
        refs = incoming['mappingCandidates']
        if (len(refs) != len(set(refs)) or not set(refs) <= set(cells) or
                incoming['nativeOrder'] != row['nativeOrder'] or
                incoming['nativeModulePins'] != row['nativeModulePins']):
            raise ValueError('BANK_MAPPING_METHOD_OR_DEPENDENCY_DRIFT')
        for pin in row['nativeModulePins'] + row['lifecycleModulePins']:
            pinned(ROOT, pin)
        row['statementCandidates'] = refs
        row['marketCandidate'] = incoming['marketCandidate'] is True
    worker = resolve_worker(MODES[0], context['request']['sector'])
    if packet['workerCandidate'] != {'registrationHash': digest(worker), 'mode': MODES[0],
                                    'methodologyPins': methodology_pins()}:
        raise ValueError('BANK_MAPPING_WORKER_DRIFT')

    packet['mappingReview'].update(
        status='SOURCE_AND_DIMENSIONS_CHECKED_CANDIDATE',
        input={'path': str(path.relative_to(ROOT)), 'sha256': sha256(raw).hexdigest()},
        predecessor=predecessor, statementCellCount=len(cells),
    )
    packet['mappingReview']['bankCatalogCandidate'] = {
        'status': 'UNREGISTERED_CANDIDATE',
        'facts': bank_catalog_candidates(cells, mapping.get('bankStatementBindings', {})),
    }
    packet['freezeReview'].update(
        status='DEPENDENCIES_MAPPED_QUALIFICATION_PENDING',
        statementSource=source['pin'], marketSource=mapping['priceSource']['pin'],
        isolatedStoreScopeVerified=True,
    )
    return packet


def checkpoint_bank(context, policy, store, universe, retained_mapping=None):
    rollout = Rollout(store, universe)
    with rollout.lock():
        packet = (prepare_bank(context, policy) if retained_mapping is None else
                  bind_retained_mapping(context, policy, retained_mapping, rollout.store))
        identity = digest(packet)
        path = rollout.store / context['request']['ticker'] / context['executionId'] / (identity + '.json')
        # Immutable compare verifies existing bytes and leaves a completed checkpoint untouched.
        atomic(path, packet, immutable=True)
    return {'checkpoint': str(path), 'checkpointHash': sha256(path.read_bytes()).hexdigest(),
            'executionId': context['executionId'], 'rubricsPrepared': len(packet['rubrics']),
            'approvalSubjects': packet['approvalSubjects'], 'workersInvoked': 0}
