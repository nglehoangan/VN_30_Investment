"""Rebuild only the retained VCB WR01 intake. No approval, scoring or registration."""
import json
from pathlib import Path

from tools.scoring import vn30_lifecycle, vn30_research_worker as worker
from tools.maintenance.common import canonical_json, sha256_file
from control import ROOT, Universe, prepare, pinned, read

HOME = ROOT / 'outputs/vn30-rollout/acceptance/vcb-2026-11-30'
OUT = ROOT / 'docs/maintenance/uto-v1'
# Keep the original replay subject separate from the approved successor.
HISTORICAL_SUBJECT = ROOT / 'docs/maintenance/VCB_SG01_PREFLIGHT_20261130.json'
HISTORICAL_APPROVED = 'f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8'
SUBJECT = ROOT / 'outputs/vn30-rollout/acceptance/annual-baseline-first/final-release/VCB_SG01_CANDIDATE.json'
APPROVED = 'f398fe85637f2245b7cbbe93dd7a07acb09a91e10d45acb2fc2aacc2c8301cd7'


def pin(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha256_file(path)}


def save(name, obj):
    path = OUT / name
    raw = canonical_json(obj).encode()
    if not path.exists():
        with path.open('xb') as f:
            f.write(raw)
    if raw != path.read_bytes():
        raise ValueError('SUCCESSOR_REQUIRED')
    return pin(path)


def build():
    if sha256_file(HISTORICAL_SUBJECT) != HISTORICAL_APPROVED:
        raise ValueError('SG01_BASELINE_CHANGED')
    target = read(HISTORICAL_SUBJECT)['identity']
    u = Universe(target['universe']['version'])
    ctx = prepare(dict(ticker='VCB', referenceDate=target['cutoff'], sector='BANK',
                       skill='equity-s1-s5-assessment', purpose='RETROSPECTIVE_RESEARCH'), u)
    prior = read(HOME / 'VCB_FREEZE_CANDIDATE_20261221.json')
    for item in prior['inputs']:
        pinned(ROOT, item)
    mapping = json.loads(pinned(ROOT, prior['mapping']))
    old = read(HOME / 'VCB_WR01_FREEZE.json')
    identity = old['identity']
    if (identity != dict(ticker='VCB', cutoff='2026-11-30', sector='BANK', universe=u.pin,
                         mode=worker.MODES[0], methodology=worker.METHOD)
            or ctx['request']['securityId'] != target['securityId']
            or mapping['context']['request']['securityId'] != target['securityId']):
        raise ValueError('VCB_IDENTITY_CHANGED')
    sources = {}
    deps = {k: list(v) for k,v in prior['dependencies'].items()}
    def add(key, src, locator, end, available, scope, unit, qualification):
        sources[key] = dict(ticker='VCB', cutoff=target['cutoff'], pin=src, locator=locator,
                            periodEnd=end, availableBy=available, scope=scope, unit=unit,
                            qualification=qualification)
    for key, cell in mapping['financialMapping'].items():
        add(key, prior['mapping'], '/financialMapping/'+key, cell['period'].split('/')[-1],
            mapping['financialSource']['disclosureDate'], cell['attribution'], cell['unit'],
            'INDEPENDENTLY_CHECKED_Q3_MAPPING_ONLY')
    sector = ROOT / 'docs/fundamental-data-engine/acb-final-23-rubric-research/2026-11-30/ACB_INDUSTRY_EXTERNAL_EVIDENCE.json'
    for name in ('imf','worldBank'):
        row = read(sector)['sources'][name]
        add(name, pin(sector), '/sources/'+name, row['periodEnd'], row['publicBy'],
            'VIETNAM_BANKING_SYSTEM', 'TEXT_AND_RATIOS', 'SYSTEM_CONTEXT_ONLY_NO_PEER_TRANSFER')
    deps['IC-IND'] = ['imf','worldBank']
    notes = ROOT / 'data/manual-extracted-pdf/notes/VCB.json'
    annual = read(notes)['documents'][3]
    basis = read(HOME / 'VCB_FR_PLAN_RECEIPT.json')['baseline']
    if annual['sourceHash'] != basis['pdfSha256'] or basis['scope'] != 'CONSOLIDATED':
        raise ValueError('ANNUAL_DOCUMENT_MISMATCH')
    for page, marker in [(7,'Ý kiến của Kiểm toán viên'),(67,'Giao dịch và số dư với các bên liên quan'),
                         (68,'Bên liên quan')]:
        item = annual['pages'][page-1]
        if item['page'] != page or marker not in item['text']:
            raise ValueError('GOVERNANCE_LOCATOR_CHANGED')
        add('fy25p'+str(page),pin(notes),f'/documents/3/pages/{page-1}/text',basis['periodEnd'],
            basis['publishedOn'],basis['scope'],'TEXT','OCR_DISCLOSURE_LOCATOR_ONLY')
    deps['RG-GOV'] = ['fy25p7','fy25p67','fy25p68','shares','nci']
    freeze = dict(old, sources=sources, dependencies=deps, utilization=(
        'VCB retrospective research only. No admission. IC-IND uses sector context only, no issuer share inference. '
        'RG-GOV uses FY2025 audit and related-party locators, no OCR amount or governance band. '
        'Q3 restatements and intervening governance changes require substantive review.'))
    matrix = {r['rubric']: r for r in read(worker.DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']}
    if len(matrix) != 23 or set(matrix) != set(deps) or not all(deps.values()):
        raise ValueError('WR01_INCOMPLETE')
    fp = save('VCB_WR01_FREEZE_V2.json',freeze)
    worker.load_freeze(dict(identity=identity,freeze=fp),ctx,matrix)
    original = read(HOME / 'VCB_STANDING_WR01_SUBJECT.json')
    fr = HOME / 'VCB_FR_NATIVE_EXECUTION_RECEIPT.json'
    if read(fr)['identity'] != identity:
        raise ValueError('FR_SCOPE')
    # Bind a portable copy only after reproducing the exact original Windows bytes.
    from hashlib import sha256
    from tools.scoring.annual_reassessment import inspect_financial_execution
    def checked(item):
        raw = (ROOT / item['path']).read_bytes()
        if sha256(raw).hexdigest() != item['sha256']:
            if b'\r' in raw or sha256(raw.replace(b'\n',b'\r\n')).hexdigest() != item['sha256']:
                raise ValueError('FR_SOURCE_DRIFT')
        return json.loads(raw)
    receipt = checked(original['financialReporting'])
    receipt['index'] = save('VCB_FR_INDEX.json', checked(receipt['index']))
    if receipt['nativeBundle'] != receipt['trace']['nativeBundle']:
        raise ValueError('FR_BUNDLE_CONFLICT')
    bundle = save('VCB_FR_BUNDLE.json', checked(receipt['nativeBundle']))
    receipt['nativeBundle'] = receipt['trace']['nativeBundle'] = bundle
    receipt_pin = save('VCB_FR_PORTABLE.json',receipt)
    inspect_financial_execution(identity,receipt_pin)
    candidate = dict(original,freeze=fp,financialReporting=receipt_pin)
    return save('wr01-VCB-2026-11-30.subject.json', candidate)


if __name__ == '__main__':
    print(canonical_json(build()))
