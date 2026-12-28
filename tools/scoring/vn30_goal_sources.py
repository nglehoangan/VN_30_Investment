"""Candidate-only source resolution for the sequential goal controller."""
from datetime import date
import importlib.util
import json
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from control import ROOT, day, digest, pinned, prepare
from tools.maintenance.common import atomic_json, canonical_json, sha256_file
from tools.scoring import vn30_rubric_registry as registry


def requirements(sector):
    index = registry.load()
    if sector not in index['sectors']:
        raise ValueError('UNKNOWN_WORKER_SECTOR')
    from runtime import SG01_CONTRACT
    from tools.scoring.vn30_wr01_native import MODULES
    catalog = json.loads(pinned(ROOT, json.loads(pinned(ROOT, SG01_CONTRACT))['wr01']['researchCatalog']))['rubrics']
    fields = ('mandatoryFacts', 'sectorDispatch', 'analystCalculations', 'approvedProxy',
              'boundedFallback', 'provisionalApplicability', 'genuineNR', 'implementation', 'skill')
    return {row['rubric']: {
        **{key: row[key] for key in fields},
        'selector': MODULES.get(row['rubric']),
        'catalog': {k: catalog[row['rubric']][k] for k in
                    ('nativeOrder', 'bindingStatus', 'reason', 'admittedTransitions')},
        'worker': row['workerSectorCoverage'][sector],
        'methods': [{key: method[key] for key in ('id', 'precedence', 'status', 'scope',
                    'compatibleSectors', 'effectiveDate', 'authorityRestrictions')}
                    for method in row['methodologies']],
        'execution': 'NOT_EXECUTED_MAPPING_ONLY',
    } for row in index['rubrics']}


def financial(identity, universe, store):
    context = prepare(dict(ticker=identity['ticker'], referenceDate=identity['cutoff'],
                           sector=identity['sector'], skill='read-pdf-json-first',
                           purpose='RETROSPECTIVE_RESEARCH'), universe)
    if any(context['request'][k] != identity[k] for k in ('securityId', 'exchange', 'universe')):
        raise ValueError('FINANCIAL_SOURCE_IDENTITY')
    bridge = 'tools/scoring/vn30_goal_financial.ts'
    process = subprocess.run(['node', '--import', 'tsx', bridge], input=json.dumps(identity),
                             text=True, capture_output=True, cwd=ROOT)
    if process.returncode:
        raise ValueError('FINANCIAL_NORMALIZATION_FAILED: ' + process.stderr[:400])
    report = json.loads(process.stdout)
    if (report['ticker'], report['cutoff']) != (identity['ticker'], identity['cutoff']):
        raise ValueError('NORMALIZATION_SCOPE')
    packet = dict(context=context, normalization=report, bridgeHash=sha256_file(ROOT / bridge))
    checksum = sha256((canonical_json(packet) + '\n').encode()).hexdigest()
    path = store / 'financial' / (checksum + '.json')
    if path.resolve() != path:
        raise ValueError('FINANCIAL_STORE_ALIAS')
    atomic_json(path, packet, True)
    attempts = [dict(pointer=a['pointer'], endpoint=a['request']['endpoint'], mode=a['request']['TypeTime'],
                     result=a['result'], facts=len(a.get('facts', [])), events=len(a.get('events', [])))
                for a in report['attempts']]
    return dict(evidence=str(path), sha256=checksum, attempts=attempts,
                facts=sum(a['facts'] for a in attempts), qualification='REVIEW_CANDIDATES_ONLY')


def cutoff_pointer(raw, identity):
    symbol, cutoff = identity['ticker'], identity['cutoff']
    if (raw['provider'], raw['symbol'], raw['exchange']) != ('CAFEF', symbol, identity['exchange']):
        raise ValueError('CAFEF_IDENTITY')
    matches = [(i, row) for i, row in enumerate(raw['prices']) if row['date'] == cutoff]
    if len(matches) != 1 or raw['conflicts']:
        return None
    i, price = matches[0]
    row = price['raw']
    value = row.get('GiaDongCua')
    if (type(value) not in (int, float) or not value > 0 or row.get('Symbol') != symbol or
            row.get('Ngay') != date.fromisoformat(cutoff).strftime('%d/%m/%Y')):
        return None
    for j, request in enumerate(raw['requests']):
        if (request['sha256'] == price['responseSha256'] and request['url'] == price['sourceUrl']
                and request['httpStatus'] == 200 and request['parameters']['Symbol'] == symbol
                and request['parameters']['ExchangeType'] == identity['exchange']
                and sha256(request['rawResponse'].encode()).hexdigest() == request['sha256']):
            response = json.loads(request['rawResponse'].lstrip('\ufeff'))
            if response['Success'] is True and response['Data']['Data'].count(row) == 1:
                return dict(pointer=f'/prices/{i}/raw/GiaDongCua', receipt=f'/requests/{j}',
                            responseSha256=request['sha256'])
    return None


def retained(identity):
    symbol, cutoff = identity['ticker'], identity['cutoff']
    root = ROOT / 'data/manual-download' / symbol
    records = []
    for path in sorted(root.glob('events-*/manifest*.json')):
        raw = json.loads(path.read_bytes())
        if raw.get('symbol') != symbol or raw.get('provider') != 'VIETSTOCK':
            continue
        records.append(dict(path=str(path.relative_to(ROOT)), sha256=sha256_file(path),
                            start=raw.get('from'), end=raw.get('to'), error=raw.get('error'),
                            requests=len(raw.get('requests', [])), events=len(raw.get('events', []))))
    catalog = root / 'document-catalog.json'
    documents = []
    if catalog.is_file():
        for item in json.loads(catalog.read_bytes())['observations']:
            pin = {key: item[key] for key in ('path', 'sha256')}
            if item['ticker'] != symbol or not pin['path'].startswith(f'data/manual-download/{symbol}/'):
                raise ValueError('DOCUMENT_ISSUER_PATH')
            pinned(ROOT, pin)
            documents.append(dict(pin=pin, metadata=item['metadata'], receipt=item['receipt']))
    path = ROOT / 'data/market-history/cafef' / (symbol + '.json')
    price = None
    if path.is_file():
        raw = json.loads(path.read_bytes())
        pointer = cutoff_pointer(raw, identity)
        if pointer:
            price = dict(path=str(path.relative_to(ROOT)), sha256=sha256_file(path), **pointer)
    routes = ROOT / 'docs/fundamental-data-engine/issuer-document-routes.json'
    seeds = [r for r in json.loads(routes.read_bytes())['issuers'] if r['ticker'] == symbol]
    return dict(discovery=seeds, discoveryHash=sha256_file(routes), documents=documents, calendars=records, cutoffRawClose=price,
                qualification='CANDIDATES_ONLY', economicInsufficiencyEstablished=False)


def reconcile(identity, inventory, sources):
    """Join by exact source bytes. Matching OCR metadata never qualifies a value."""
    symbol = identity['ticker']
    notes = inventory.get('notes', {})
    indexed = {}
    for i, doc in enumerate(notes.get('documents', [])):
        meta = doc.get('identity') or {}
        if meta.get('ticker', symbol) != symbol or meta.get('SHA256', doc['sourceHash']) != doc['sourceHash']:
            raise ValueError('NOTE_SOURCE_IDENTITY')
        indexed.setdefault(doc['sourceHash'], []).append(dict(pointer=f'/documents/{i}', metadata=meta))
    supplements = []
    for path in sorted((ROOT / 'data/manual-extracted-pdf/supplements').glob(f'*/{symbol}/*.json')):
        payload = json.loads(path.read_bytes())
        if payload.get('ticker') != symbol:
            raise ValueError('SUPPLEMENT_SUBJECT_MISMATCH')
        source = payload['source']
        if source.get('ticker', symbol) != symbol or source['sha256'] != path.stem:
            raise ValueError('SUPPLEMENT_IDENTITY')
        supplements.append(dict(path=str(path.relative_to(ROOT)), sha256=sha256_file(path),
                                source=source, notes=indexed.get(path.stem, [])))
    joins = []
    for issuer in sources['discovery']:
        for doc in issuer['documents']:
            hashes = doc['observedBodyHashes']
            path = ROOT / doc['retainedPath']
            present = path.resolve().is_relative_to(ROOT) and path.is_file()
            observed = sha256_file(path) if present else None
            joins.append(dict(url=doc['url'], retainedPath=doc['retainedPath'], expected=hashes,
                              observed=observed, originalVerified=observed in hashes and present,
                              notes={h: indexed[h] for h in hashes if h in indexed}))
    return dict(notesPin=notes.get('pin'), supplements=supplements, discovery=joins,
                review='SCOPE_PERIOD_REVISION_UNIT_AND_VISUAL_REVIEW_REQUIRED', admitted=False)


def share_review(identity, universe):
    symbol, cutoff = identity['ticker'], identity['cutoff']
    home = ROOT / 'outputs/vn30-rollout/acceptance' / f'{symbol.lower()}-{cutoff}'
    path = home / f'{symbol}_S4_SHARE_REVIEW_INPUTS.json'
    if not path.is_file():
        return dict(result='NO_RETAINED_S4_INPUT_AT_STANDARD_PATH', path=str(path.relative_to(ROOT)))
    context = prepare(dict(ticker=symbol, referenceDate=cutoff, purpose='RETROSPECTIVE_RESEARCH',
                           skill='vn30-market-price-corporate-actions'), universe)
    if any(context['request'][k] != identity[k] for k in ('securityId', 'exchange', 'universe')):
        raise ValueError('S4_IDENTITY')
    raw = path.read_bytes()
    inputs = json.loads(raw)
    anchor, review = inputs['anchor'], inputs['review']
    if anchor['ticker'] != symbol or review['ticker'] != symbol or review['through'] != cutoff:
        raise ValueError('S4_REVIEW_SCOPE')
    module = collector('vn30-market-price-corporate-actions')
    result = module.assess_share_count(anchor, cutoff, review)
    return dict(result='RETAINED_REVIEW_REPLAY_ONLY', evidence=str(path.relative_to(ROOT)),
                sha256=sha256(raw).hexdigest(), outcome=result, admitted=False)


def collector(skill):
    filename = 'share_count_carry_forward.py' if skill == 'vn30-market-price-corporate-actions' else 'fetch.py'
    path = ROOT / 'skills' / skill / 'scripts' / filename
    spec = importlib.util.spec_from_file_location('goal_collector', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def collect(identity, universe, store, sources, start, routes):
    """A requested public research window never changes a WR01 freeze."""
    symbol, end = identity['ticker'], identity['cutoff']
    if start and day(start) > day(end):
        raise ValueError('ACQUISITION_WINDOW')
    results = {}
    for route in routes:
        skill = 'fetch-cafef-price-history' if route == 'price' else 'fetch-vietstock-dividend-pdfs'
        request = prepare(dict(ticker=symbol, referenceDate=end, skill=skill,
                               purpose='RETROSPECTIVE_RESEARCH'), universe)['request']
        if any(request[k] != identity[k] for k in ('securityId', 'exchange', 'universe')):
            raise ValueError('ACQUISITION_IDENTITY')
        row = results[route] = dict(skill=skill, start=start, end=end, admitted=False,
                                    contextHash=digest(request), coverageComplete=False)
        try:
            if route == 'price' and sources['cutoffRawClose']:
                row.update(result='RETAINED_CUTOFF_ONLY', evidence=sources['cutoffRawClose'])
                continue
            if not start:
                row.update(result='PUBLIC_COLLECTION_WINDOW_NOT_SUPPLIED')
                continue
            if route == 'dividend':
                for item in sources['calendars']:
                    if item['start'] == start and item['end'] == end and item['requests'] and not item['error']:
                        doc = json.loads(pinned(ROOT, {k: item[k] for k in ('path', 'sha256')}))
                        if doc.get('status') == 'FAILED' or doc.get('totalCount') != len(doc['events']):
                            continue
                        if any(f['status'] not in ('REUSED', 'DOWNLOADED') for f in doc['files']):
                            continue
                        for f in doc['files']:
                            pinned(ROOT, {k: f[k] for k in ('path', 'sha256')})
                        row.update(result='RETAINED_CALENDAR_ONLY', evidence=item)
                        break
                if 'result' in row:
                    continue
            key = digest([request, start, route, sha256_file(ROOT / 'skills' / skill / 'scripts/fetch.py')])
            folder = store / 'collection' / key
            if folder.resolve() != folder:
                raise ValueError('COLLECTION_PATH_ALIAS')
            existing = list(folder.glob('*.json'))
            if len(existing) > 1:
                raise ValueError('AMBIGUOUS_COLLECTION')
            if existing:
                path = existing[0]
                if path.is_symlink() or sha256_file(path) != path.stem:
                    raise ValueError('COLLECTION_CHECKPOINT_CHANGED')
                packet = json.loads(path.read_bytes())
            else:
                module = collector(skill)
                lower, upper = date.fromisoformat(start), date.fromisoformat(end)
                if route == 'price':
                    with TemporaryDirectory() as temp:
                        output = Path(temp) / 'price.json'
                        module.update(symbol, request['exchange'], 1, upper, output, start=lower, retain_requests=True)
                        packet = json.loads(output.read_bytes())
                elif route == 'treasury':
                    packet = module.collect_treasury(symbol, lower, upper)
                else:
                    packet, manifest = module.collect(symbol, lower, upper)
                    row.update(manifest=str(manifest), manifestHash=sha256_file(manifest))
                path = folder / (sha256((canonical_json(packet) + '\n').encode()).hexdigest() + '.json')
                atomic_json(path, packet, True)
            row.update(result='REUSED' if existing else 'COLLECTED', evidence=str(path), sha256=path.stem,
                       providerStatus=packet.get('status'), coverageComplete=False)
            if packet.get('symbol') != symbol or packet.get('status') == 'FAILED':
                raise ValueError(packet.get('error') or 'SOURCE_RESPONSE_INVALID')
            if route == 'price':
                pointer = cutoff_pointer(packet, identity)
                if not pointer:
                    raise ValueError('CUTOFF_RAW_CLOSE_UNRESOLVED')
                row.update(pointer)
            if route == 'treasury' and (packet['status'] != 'PAGINATED' or not packet['pages'] or
                                        packet['transferTypeID'] != 5 or packet['start'] != start or packet['end'] != end):
                raise ValueError('TREASURY_PAGINATION_UNRESOLVED')
            if route == 'dividend':
                if (not packet['requests'] or packet['from'] != start or packet['to'] != end or
                        packet['totalCount'] != len(packet['events'])):
                    raise ValueError('DIVIDEND_PAGINATION_UNRESOLVED')
                for f in packet['files']:
                    if f['status'] not in ('DOWNLOADED', 'REUSED'):
                        raise ValueError('DIVIDEND_ATTACHMENT_UNRESOLVED')
                    pinned(ROOT, {k: f[k] for k in ('path', 'sha256')})
        except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError) as error:
            row.update(result='SOURCE_UNRESOLVED', dependency=str(error))
    for row in results.values():
        row['capabilityStatus'] = {
            'SOURCE_UNRESOLVED':'INVOKED_BUT_INCOMPLETE',
            'PUBLIC_COLLECTION_WINDOW_NOT_SUPPLIED':'NOT_INVOKED_INELIGIBLE',
        }.get(row['result'], 'INVOKED_SUCCESSFULLY')
    return results


def capital_evidence(identity, universe, store, start):
    """Called under drive's existing lock. Store the full candidate separately from goal summaries."""
    import capital_inputs as capital
    context = prepare(dict(ticker=identity['ticker'], referenceDate=identity['cutoff'],
                           skill=capital.SKILL, purpose='RETROSPECTIVE_RESEARCH',
                           parameters=dict(start=start or identity['cutoff'],online=bool(start),
                                           implementation=sha256_file(Path(capital.__file__)))), universe)
    if any(context['request'][k] != identity[k] for k in ('securityId','universe','exchange')):
        raise ValueError('CAPITAL_EVIDENCE_SCOPE')
    if start and day(start)>day(identity['cutoff']):
        raise ValueError('ACQUISITION_WINDOW')
    result=capital.collect(context,universe,lambda *_: None)
    payload=dict(context=context,result=result)
    checksum=sha256((canonical_json(payload)+'\n').encode()).hexdigest()
    path=store/'capital-inputs'/(checksum+'.json')
    if path.resolve()!=path:
        raise ValueError('CAPITAL_INPUT_ALIAS')
    atomic_json(path,payload,True)
    if sha256_file(path)!=checksum:
        raise ValueError('CAPITAL_INPUT_READBACK')
    return dict(path=str(path),sha256=checksum,admitted=False,
                receipts=[dict(capability=x['capability'],status=x['status'],receipt=digest(x))
                          for x in result['evidence']])


def review(operations):
    """Describe observed work without inferring execution from a registered route."""
    execution = operations.get('effective_scores', {})
    handoff = execution.get('handoff') or {}
    dispatch = handoff.get('dispatch', {})
    native = dispatch.get('nativeResults', {})
    sources = {key: dict(result=row['status'], receipt=digest(row), dependency=row.get('code'))
               for key, row in operations.items() if key in (
                   'inventory', 'reconcile', 'capital_inputs', 'financial_candidates', 'market', 'corporate_actions', 'share_review')}
    reason = next((operations[key]['code'] for key in ('execution_authority', 'financial_execution', 'assess', 'effective_scores', 'normalize')
                   if operations.get(key, {}).get('status') == 'BLOCKED'), None)
    rows = {}
    for key, spec in operations['requirements'].get('rubrics', {}).items():
        receipt = native.get(key, {})
        output = receipt.get('output', {})
        dependency = receipt.get('reason') or reason
        if not dependency and not receipt:
            dependency = ('READ_BOUND_RESEARCH_RESULT' if execution.get('resultHash')
                          else 'NO_NATIVE_DISPATCH_IN_THIS_SCOPE')
        rows[key] = dict(selector=spec['selector'], catalogOrder=spec['catalog']['nativeOrder'],
                         nativeStatus=receipt.get('status', 'NO_LOCAL_RECEIPT'),
                         evidence=(handoff.get('evidence') or {}).get('dependencies', {}).get(key, []),
                         inputHash=receipt.get('inputHash'), outputHash=receipt.get('outputHash'),
                         routes=output.get('routes'), dependency=dependency,
                         economicInsufficiencyEstablished=False)
    return dict(sources=sources, rubrics=rows, researchResult=execution.get('resultHash'),
                approvalGranted=False)
