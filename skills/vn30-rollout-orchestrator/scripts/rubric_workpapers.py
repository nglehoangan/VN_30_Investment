"""Source-bound annual proposals for the five-step skill. Never issue FR receipts."""
import json
from hashlib import sha256
from pathlib import Path

from tools.scoring import vn30_lifecycle as life, vn30_wr01_native as native
from tools.scoring.annual_reassessment import RUBRIC_DEPENDENCIES, reporting_clock
from tools.scoring.vn30_lifecycle import ROOT, BASE, digest, require, record
from tools.scoring.vn30_research_worker import WR01
from tools.scoring.vn30_goal_sources import requirements
from annual_workpapers import CAMPAIGN, pin, read, validate_event

OUT = CAMPAIGN / 'integration'
REGISTRY = WR01 / 'RESEARCH_EXECUTION_AUTHORIZATIONS.json'


def bindings():
    rows = {r['rubric']: r for r in life.vn30_rubric_registry.load()['rubrics']}
    require(rows.keys() == native.MODULES.keys() == RUBRIC_DEPENDENCIES.keys(), 'RUBRIC_MAPPING')
    for key, row in rows.items():
        name, entry = native.MODULES[key]
        path = ROOT / f'src/domain/current-scoring/{name}.ts'
        family = key.split('-')[0]
        if family in native.GROUPS:
            row.update(proposalSelector=pin(path.with_name(name+'-campaign.ts')),
                       proposalEntry={'VAL':'proposeAnalystValuation','RG':'proposeRiskGovernance',
                                      'CA':'proposeCapitalAllocation'}[family])
        row.update(selector=pin(path), entry=entry, dependencies=RUBRIC_DEPENDENCIES[key],
                   history='FinancialNativeAdapter.prior/verified/applicable',
                   grouped=key.split('-')[0] in native.GROUPS)
    return rows


def checked(path, parent=None):
    obj = read(path)
    require(path.stem == digest(obj) and obj['step'] == path.parent.name and
            (parent is None or obj['parent'] == parent), 'CHECKPOINT_DRIFT')
    return obj


def annual_context(identity):
    folder = life.home(identity)
    t = identity['ticker']
    prior = read(CAMPAIGN/'dependencies.json')[t]
    require(prior['identity'] == identity and not (folder/'OWNER_ACCEPTANCE').exists()
            and not (folder/'inputs.json').exists(), 'USE_NATIVE_LIFECYCLE')
    source = ROOT/prior['source']
    require(source.parent == folder/life.STEPS[0], 'CHECKPOINT_SCOPE')
    checked(source, digest(identity))
    previous, = [p for p in (folder/life.STEPS[1]).glob('*.json')
                 if pin(ROOT/'skills/vn30-rollout-orchestrator/scripts/annual_workpapers.py')
                 in read(p)['payload'].get('pins', [])]
    base = checked(previous, source.stem)['payload']
    require(base['identity'] == identity and all(pin(ROOT/x['path']) == x for x in base['pins']),
            'BASELINE_DRIFT')
    events = [base['baseline']] if base['baseline'] else []
    extra = CAMPAIGN/'annual-extension'/(t+'.json')
    if extra.exists():
        events.extend(read(extra)['verifiedPostingEvents'])
    for event in events:
        validate_event(identity, event)
        require(event['kind']=='ANNUAL' and event['audited'] is True
                and event['periodEnd']=='2025-12-31', 'ANNUAL_SCOPE')
    require(len({x['sha256'] for x in events}) <= 1, 'REVISION_REVIEW_REQUIRED')
    return previous, base, events[0] if events else None


def retained_reviews(folder, previous, event):
    saved = {}
    for path in (folder/life.STEPS[3]).glob('*.json'):
        review = checked(path)
        body = review['payload']
        if body.get('validation') != previous.stem:
            continue
        score = checked(folder/life.STEPS[2]/(review['parent']+'.json'), previous.stem)['payload']
        require(score['identity']==read(previous)['payload']['identity'] and
                body['validation']==previous.stem and body['researchDisplayEligible'] is False
                and body['publicationAuthorized'] is False and body['reviewer'] != score['analyst']
                and all(pin(ROOT/x['path'])==x for x in score['pins']), 'SAVED_REVIEW_DRIFT')
        require(event and score['baseline']==event and body['identity']==score['identity']
                and body['decision']=='ACCEPT_WITH_LIMITATIONS' and not body['cutoffCarry'],
                'REVIEW_SCOPE')
        k = body['rubric']
        result = score['results'][k]
        require(k not in saved and body['rowHash']==digest(result), 'REVIEW_BINDING')
        saved[k] = dict(points=result['points'], review=pin(path), scoring=review['parent'])
    return saved


def prepare(identity, event, rubric, paper, pages):
    """Bind a single analyst input to actual retained text in the reviewed PDF."""
    require(not rubric.startswith('VAL-') and rubric!='RG-UNC', 'NATIVE_S4_BINDING_REQUIRED')
    require(paper['identity']==identity and paper['rubric']==rubric
            and paper['author']=='Codex' and paper['contract']=='vn30-wr01-native-input-v1',
            'PAPER_IDENTITY')
    require(pages and all(type(n) is int and n>0 for n in pages), 'PAGE_REQUIRED')
    refs = {event['sha256']+'#page='+str(n):dict(locator=event['source']+'#page='+str(n))
            for n in pages}
    def inspect(value):
        if isinstance(value, dict):
            for key, val in value.items():
                if key=='refs':
                    require(isinstance(val,list) and all(r in refs for r in val),'PAGE_REFERENCE')
                inspect(val)
        elif isinstance(value, list):
            for item in value:
                inspect(item)
    inspect(paper['assessment'])
    return dict(identity=identity, dependencies={rubric:list(refs)}, sources=refs)


def invoke(key, freeze, ref, lease, verify):
    receipt = native.execute(freeze, 'Codex', {key:ref}, lease=lease, recheck=verify,
                             proposal_only=True, prospective_lifecycle=native.financial_lifecycle_pins())[key]
    result = receipt.get('output')
    if result is not None:
        require(result['status']=='PROPOSED_ONLY' and result['rubricId']==key
                and not result.get('publicationAuthorized') and not result.get('productionEligible'),
                'PROPOSAL_SCOPE')
    return receipt


def resume(ticker, cutoff, version, *, source_key):
    identity, raw, universe = life.scope(ticker, cutoff, version)
    require(raw['purpose']=='RETROSPECTIVE_RESEARCH', 'RESEARCH_ONLY')
    life.require_release()
    folder = life.home(identity)
    previous, base, event = annual_context(identity)
    require(read(previous)['parent']==source_key,'SOURCE_CHECKPOINT_DRIFT')
    source=folder/life.STEPS[0]/(source_key+'.json')
    def verify_source():
        current = life.retained(dict(identity,exchange=universe.eligible(ticker,cutoff)['exchange']))
        require(checked(source,digest(identity))['payload']==current,'SOURCE_CHECKPOINT_DRIFT')
    saved = retained_reviews(folder, previous, event)
    methods = bindings()
    routes = requirements(identity['sector'])
    at = reporting_clock(event) if event else None
    dated = dict(identity,cutoff=at)
    dependencies = [pin(previous),pin(REGISTRY),pin(Path(__file__).resolve()),pin(Path(native.__file__)),
                    pin(Path(native.__file__).with_suffix('.mjs'))]
    dependencies.extend([pin(source),pin(ROOT/'data/manual-download/manifest.json'),
                         pin(ROOT/'skills/vn30-rollout-orchestrator/scripts/annual_workpapers.py')])
    dependencies.extend(row['proposalSelector'] for row in methods.values() if row['grouped'])
    dependencies.extend(row['review'] for row in saved.values())
    catalog=json.loads(native.pinned(ROOT,native.SG01_CONTRACT))['wr01']['researchCatalog']
    dependencies.append(catalog)
    closure = {p['path'] for row in json.loads(native.pinned(ROOT,catalog))['rubrics'].values()
               for p in row['sourceModules']+row['lifecycleModules']}
    dependencies.extend(pin(ROOT/path) for path in sorted(closure))
    extra = CAMPAIGN/'annual-extension'/(ticker+'.json')
    if extra.exists():
        dependencies.append(pin(extra))
    predecessors = {}
    for ref in read(REGISTRY).get('financialPredecessorAcceptances',[]):
        prior = json.loads(native.pinned(ROOT,ref))
        if prior['identity']=={k:identity[k] for k in ('ticker','sector','securityId')}:
            predecessors.setdefault(prior['rubric'],[]).append(ref)
    work = OUT/ticker
    index = work/'evidence.json'
    evidence = {}
    if event:
        dependencies.append(pin(ROOT/event['source']))
    if event and index.exists():
        evidence = read(index)
        require(evidence['identity']==dated and evidence['event']==digest(event), 'EVIDENCE_SCOPE')
        dependencies.append(pin(index))
        notes = ROOT/f'data/manual-extracted-pdf/notes/{ticker}.json'
        dependencies.append(pin(notes))
        docs = read(notes)
        require(docs['ticker']==ticker,'NOTES_SCOPE')
        doc, = [d for d in docs['documents'] if d['sourceHash']==event['sha256']]
    rows, jobs = {}, {}
    for key, method in methods.items():
        require(identity['sector'] in method['workerSectorCoverage'], 'SECTOR')
        row = rows[key] = dict(required=method['mandatoryFacts'], calculation=method['analystCalculations'],
                               fallback=method['boundedFallback'], proxy=method['approvedProxy'],
                               selector=method['entry'], precedence=routes[key]['catalog']['nativeOrder'], history=predecessors.get(key,[]),
                               disposition='OPEN', points=None)
        if key in saved:
            row.update(disposition='REUSED_REVIEWED_ANNUAL', **saved[key])
        elif not event:
            row['gap']='AUDITED_FY25_IDENTITY_REVISION_PUBLICATION'
        elif key.startswith('VAL-') or key=='RG-UNC':
            row.update(disposition='BLOCKED',gap='NATIVE_S4_BINDING_REQUIRED')
        elif key not in evidence.get('inputs',{}):
            row['gap']=evidence.get('gaps',{}).get(key,base['rows'][key]['required'])
            if row['history']:
                row['disposition']='NATIVE_HISTORICAL_APPLICABILITY_REQUIRED'
        else:
            try:
                item=evidence['inputs'][key]
                path=work/(key+'.json')
                require(item['input']==pin(path), 'INPUT_DRIFT')
                pages=[]
                for number, expected in item['pages'].items():
                    page=doc['pages'][int(number)-1]
                    require(page['page']==int(number) and page['text'].strip()
                            and sha256(page['text'].encode()).hexdigest()==expected,'PAGE_DRIFT')
                    pages.append(int(number))
                freeze=prepare(dated,event,key,read(path),pages)
                jobs[key]=(freeze,item['input'])
                dependencies.append(item['input'])
                row.update(disposition='ELIGIBLE_PROPOSAL',input=item['input'],pages=item['pages'])
            except (ValueError, KeyError, IndexError, TypeError, OSError) as error:
                row.update(disposition='BLOCKED',gap=str(error))
    def verify():
        require(all(pin(ROOT/x['path'])==x for x in dependencies), 'SOURCE_DRIFT')
    common=dict(identity=identity,scope='ANNUAL_PROPOSALS_ONLY',baseline=event,availableBy=at,
                previousValidation=previous.stem,registry=digest(methods),dependencies=dependencies,
                formal=False,publicationAuthorized=False,cutoffEffectiveScore=None,
                laterEvents=base['timeline'],unverifiedEvents=base['rejected'],
                limitations=['UNREVIEWED_OCR','FR_INVENTORY_INCOMPLETE','NO_AUTOMATIC_INHERITANCE'])
    verify()
    rollout=life.Rollout(BASE, universe)
    with rollout.lock():
        verify_source()
        verify()
        key=record(folder,life.STEPS[1],previous.stem,dict(**common,rows=rows))
        if not jobs:
            return dict(validation=key,scoring=None)
        receipts={}
        for path in (folder/life.STEPS[2]).glob('*.json'):
            if read(path)['parent']!=key:
                continue
            payload=checked(path,key)['payload']
            require(all(payload[field]==value for field,value in common.items()),'CACHE_SCOPE')
            for k,r in payload['receipts'].items():
                if r['status']=='BLOCKED':
                    continue
                result=r['output']
                require(k in jobs and r['source']==jobs[k][1] and result['rubricId']==k
                        and result['status']=='PROPOSED_ONLY' and r['entry']==methods[k]['entry']
                        and native.digest_json(result)==r['outputHash']
                        and r['runnerHash']==native.sha256_file(Path(native.__file__).with_suffix('.mjs'))
                        and all(pin(ROOT/x['path'])==x for x in r['modulePins'])
                        and receipts.get(k,r)==r,'CACHE_RECEIPT')
                receipts[k]=r
        for k,(freeze,ref) in jobs.items():
            if k in receipts:
                continue
            try:
                receipts[k]=invoke(k,freeze,ref,rollout.lock_fd,verify)
            except (KeyError,ValueError,OSError,TypeError) as error:
                receipts[k]=dict(status='BLOCKED',reason=str(error))
        verify()
        verify_source()
        score=record(folder,life.STEPS[2],key,dict(**common,receipts=receipts,reused=saved))
        return dict(validation=key,scoring=score)
