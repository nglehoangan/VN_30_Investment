"""Retrospective analyst workpapers in the existing validation and scoring stages.
Never an FR execution receipt, signed display input, accepted predecessor or cutoff score.
"""
import json
import subprocess
from datetime import date
from hashlib import sha256
from pathlib import Path

from tools.scoring import vn30_lifecycle as life
from tools.scoring.annual_reassessment import RUBRIC_DEPENDENCIES, reporting_clock
from tools.scoring.vn30_lifecycle import require, digest, ROOT, BASE

RETAINED = ROOT / 'docs/maintenance/vcb-20261130/root-production'
CAMPAIGN = BASE / 'acceptance/research-24-20261230'
PAPERS = CAMPAIGN / 'annual'
GROWTH = 'GQ-HIST'


def read(path):
    return json.loads(path.read_bytes())


def pin(path):
    return dict(path=str(path.relative_to(ROOT)), sha256=sha256(path.read_bytes()).hexdigest())


def validate_event(identity, event):
    t = identity['ticker']
    meta = event['identity']
    require(isinstance(meta, dict), 'REPORT_IDENTITY_PERIOD_UNIT_UNVERIFIED')
    h = event['sha256']
    require(event['qualified'] is True and meta['ticker'] == t and meta['SHA256'] == h
            and event['id'] == t+'-'+h and meta['documentId'] == 'manual-sha256:'+h
            and event['scope'] == meta['reportingScope'] == 'CONSOLIDATED'
            and meta['documentType'] == 'FINANCIAL_STATEMENTS'
            and meta['currency'] == 'VND' and meta['unitBasis'], 'SOURCE_SCOPE')
    require(meta['reportingPeriod']['end'] == event['periodEnd']
            and date.fromisoformat(event['periodEnd']) <= date.fromisoformat(event['publishedOn'])
            <= date.fromisoformat(event['availableBy']) <= date.fromisoformat(identity['cutoff'])
            and event['postingLeads'] and event['publicationPage'] > 0, 'PUBLICATION_CLOCK')
    path = (ROOT/event['source']).resolve()
    require(path.is_relative_to(ROOT/'data/manual-download'/t) and pin(path)['sha256'] == h, 'PDF_HASH')
    requests = read(ROOT/'data/manual-download/manifest.json')['requests']
    for receipt in event['receipts']:
        n = int(receipt['pointer'].split('/')[-1])
        require(n >= 0 and receipt['pointer'] == f'/requests/{n}', 'RECEIPT_POINTER')
        row = requests[n]
        if (row['ticker'] == t and row['sha256'] == h and row['httpStatus'] == 200
                and row['url'] == receipt['url'] and row['url'].startswith('https://static2.vietstock.vn/')
                and row['retrievedAt'] == receipt['receivedAt']):
            return
    raise ValueError('RECEIPT_REQUIRED')


def growth_input(identity, event):
    t = identity['ticker']
    require(event['audited'] is True and event['kind'] == 'ANNUAL'
            and event['periodEnd'] == '2025-12-31', 'AUDITED_FY25_REQUIRED')
    if t == 'BID':
        path = BASE/'acceptance/resume-20261229/BID/result.json'
        prior = read(path)
        require(prior['e'] == event, 'PRIOR_EVENT_CHANGED')
        return dict(analyst=prior['a']), [9,10,12,42,53,56,58], pin(path)
    path = PAPERS/(t+'.json')
    paper = read(path)
    require(paper['ticker'] == t and paper['sha256'] == event['sha256']
            and paper['published'] == event['publishedOn']
            and paper['units'] == event['identity']['unitBasis'], 'PAPER_SCOPE')
    notes = read(ROOT/f'data/manual-extracted-pdf/notes/{t}.json')
    docs = [x for x in notes['documents'] if x['sourceHash'] == event['sha256']]
    require(notes['ticker'] == t and len(docs) == 1, 'NOTES_SCOPE')
    texts = []
    for page, expected in paper['pages'].items():
        row = docs[0]['pages'][int(page)-1]
        require(row['page'] == int(page) and sha256(row['text'].encode()).hexdigest() == expected,
                'PAGE_CHANGED')
        texts.append(row['text'])
    for pair in (paper['parent'], paper['eps']):
        require(len(pair) == 2 and all(x.isdecimal() and 0 < int(x) < 2**53 for x in pair),
                'PAIR_REQUIRED')
        a,b = [format(int(x), ',').replace(',', '.') for x in pair]
        require(any(a in text and b in text[text.index(a)+len(a):] for text in texts), 'PAIR_ORDER')
    return paper, list(map(int, paper['pages'])), pin(path)


def dispositions(annual, gap, eligible):
    rows = {}
    for rubric in RUBRIC_DEPENDENCIES:
        retained = annual.get(rubric, {})
        rows[rubric] = dict(disposition='MISSING_EXACT_EVIDENCE',
                            required=retained.get('required') or list(RUBRIC_DEPENDENCIES[rubric]),
                            fallback=retained.get('fallback'), evidence=retained.get('evidence'),
                            annualGap=gap, historical='NO_VERIFIED_ACCEPTED_PREDECESSOR')
    for rubric, method in eligible.items():
        require(method in ('DIRECT','APPROVED_FALLBACK','HISTORICAL_APPLICABILITY'), 'METHOD')
        rows[rubric].update(disposition='ELIGIBLE_'+method, annualGap=None)
    return rows


def evaluate(rows, operations):
    results = {}
    for rubric, row in rows.items():
        if not row['disposition'].startswith('ELIGIBLE_'):
            continue
        try:
            outcome = operations[rubric]()
            require(outcome['rubricId'] == rubric and outcome['publicationAuthorized'] is False
                    and outcome['productionEligible'] is False, 'RESEARCH_ONLY')
            results[rubric] = outcome
        except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
            results[rubric] = dict(points=None, blocker=str(exc))
    return results


def resume(ticker, cutoff, universe):
    identity, raw, _ = life.scope(ticker, cutoff, universe)
    require((cutoff, universe) == ('2026-11-30','vn30-20260803-lifecycle-20261130')
            and raw['purpose'] == 'RETROSPECTIVE_RESEARCH', 'RESEARCH_SCOPE')
    life.require_release()
    folder = life.home(identity)
    prior = read(CAMPAIGN/'dependencies.json')[ticker]
    require(prior['identity'] == identity and not (folder/'inputs.json').exists()
            and not (folder/'OWNER_ACCEPTANCE').exists(), 'USE_NATIVE_LIFECYCLE')
    source = ROOT/prior['source']
    checkpoint = read(source)
    require(source.parent == folder/life.STEPS[0] and checkpoint['step'] == life.STEPS[0]
            and digest(checkpoint) == source.stem and checkpoint['parent'] == digest(identity),
            'SOURCE_CHECKPOINT')
    annual = read(ROOT/prior['annualResearch'])
    require(all(annual[k] == identity[k] for k in ('ticker','sector','cutoff')), 'ANNUAL_SCOPE')
    reviewed = RETAINED/'disclosures'/(ticker+'.reviewed.json')
    events, rejected, eligible, operations = [], [], {}, {}
    pins = [pin(ROOT/prior[k]) for k in ('annualResearch','index')] + [pin(Path(__file__).resolve())]
    if reviewed.exists():
        doc = read(reviewed)
        pins.append(pin(reviewed))
        require(all(doc['subject'][k] == raw[k] for k in ('ticker','sector','referenceDate')), 'INDEX_SCOPE')
        for event in doc['verifiedPostingEvents']:
            try:
                validate_event(identity, event)
                events.append(event)
            except (ValueError, KeyError, OSError, TypeError, IndexError) as exc:
                rejected.append(dict(id=event.get('id'), reason=str(exc),
                                     period=event.get('periodEnd'), posted=event.get('publishedOn'),
                                     affected=[k for k,v in RUBRIC_DEPENDENCIES.items()
                                               if set(v).intersection(event.get('dependencies', []))]))
    events.sort(key=reporting_clock)
    anchors = [e for e in events if e['kind']=='ANNUAL' and e.get('audited') is True]
    anchor = max(anchors, key=lambda e:(e['periodEnd'], reporting_clock(e)), default=None)
    gap = None if anchor else 'AUDITED_CONSOLIDATED_FY25_PUBLICATION_AND_REVISION_REQUIRED'
    rows = dispositions(annual['annual'], gap, {})
    if anchor:
        try:
            paper, pages, ref = growth_input(identity, anchor)
            script = PAPERS/'growth.mjs'
            pins += [ref, pin(script), pin(ROOT/'src/domain/current-scoring/gq-research.ts'),
                     pin(ROOT/'docs/03 SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json')]
            data = dict(event=anchor,paper=paper,pages=pages,sector=identity['sector'])
            def growth():
                return json.loads(subprocess.check_output(['node','--import','tsx',str(script)],
                                  input=json.dumps(data).encode(),cwd=ROOT,timeout=45))
            operations[GROWTH] = growth
            eligible[GROWTH] = 'APPROVED_FALLBACK'
            rows = dispositions(annual['annual'], gap, eligible)
        except (ValueError, KeyError, OSError, TypeError, IndexError) as exc:
            rows[GROWTH]['annualGap'] = str(exc)
    timeline = [dict(event=e, affected=[k for k,v in RUBRIC_DEPENDENCIES.items()
                if set(v).intersection(e['dependencies'])], status='OPEN_UPDATE_EVIDENCE_REQUIRED')
                for e in events if not anchor or reporting_clock(e)>reporting_clock(anchor)]
    base = dict(identity=identity, scope='RESEARCH_ONLY', formal=False, publicationAuthorized=False,
                cutoffEffectiveScore=None, inventoryComplete=False, baseline=anchor,
                originalDate=reporting_clock(anchor) if anchor else None,
                limitations=['UNREVIEWED_OCR','FR_INVENTORY_INCOMPLETE','NO_CUTOFF_CARRY'],
                timeline=timeline, rejected=rejected, pins=pins)
    key = life.record(folder,life.STEPS[1],source.stem,dict(**base,rows=rows))
    if not operations:
        return key, None, {}
    for path in (folder/life.STEPS[2]).glob('*.json'):
        obj = read(path)
        if obj['parent']==key and digest(obj)==path.stem and obj['payload'].get('scope')=='RESEARCH_ONLY':
            return key, path.stem, obj['payload']['results']
    results = evaluate(rows, operations)
    require(all(pin(ROOT/x['path'])==x for x in pins), 'WORKPAPER_CHANGED')
    score = life.record(folder,life.STEPS[2],key,dict(**base,results=results,analyst='Codex'))
    return key, score, results
