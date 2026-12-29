"""Read-only projection for the single-ticker rollout skill. No model, dispatch or grant resolution."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from tools.maintenance.common import atomic_json, canonical_json, digest_json, require_ticker, sha256_file

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / 'skills/vn30-rollout-orchestrator'
sys.path.insert(0, str(SKILL / 'scripts'))
from control import Universe, prepare

FY = 'docs/maintenance/vcb-20261130/research/fy2025-effective/'
ANNUAL = 'docs/maintenance/vcb-20261130/root-production/annual-research/'
REPLAY = ('outputs/vn30-rollout/acceptance/mbb-2026-11-30/WP5_HISTORICAL_NORMALIZED_CANDIDATE/'
          'MBB_BLOCKER_AUDIT_NATIVE_REPLAY.json')
BUDGETS = {'annual': 4096, 'incremental': 4096, 'review': 8192, 'resume': 2048}
VERSION = 'vn30-20260803-lifecycle-20261130'


def check(test):
    if not test:
        raise ValueError('INCONSISTENT_RETAINED_SCOPE_OR_BYTES')


def sources(ticker, cutoff, sector, version):
    check(ticker == require_ticker(ticker))
    check(cutoff == '2026-11-30' and version == VERSION)
    context = prepare(dict(ticker=ticker, sector=sector, referenceDate=cutoff,
                           skill='equity-s1-s5-assessment', purpose='RETROSPECTIVE_RESEARCH'), Universe(version))
    if ticker == 'VCB':
        paths = [FY + n + '.json' for n in ('OWNER_RESEARCH_ACCEPTANCE', 'OWNER_RESEARCH_SUBJECT', 'WORKPAPER')]
    elif ticker == 'MBB':
        paths = [REPLAY]
    else:
        paths = [ANNUAL + ticker + '.json']
    files = {p:(ROOT / p).read_bytes() for p in paths}
    pins = {p:hashlib.sha256(b).hexdigest() for p,b in files.items()}
    if ticker in ('VCB','MBB'):
        check(sector=='BANK')
        if ticker=='VCB':
            receipt=json.loads(files[paths[0]])
            check(pins[paths[0]]=='4bef9189c2235afd1191b421dea1cb543785d1e50a1a4774120fbcdaeeb3bbc8'
                  and receipt['subjectSha256']==pins[paths[1]] and receipt['candidateSha256']==pins[paths[2]])
        else:
            check(pins[REPLAY]=='96a53302f4b302ca73321205eaf7f1182a1e0ee2551ae31817e519b9fe3db8ec')
    else:
        x=json.loads(files[paths[0]])
        check((x['ticker'],x['sector'],x['cutoff'],x['execution'])==
              (ticker,sector,cutoff,context['executionId']))
        check(x['source']=='data/manual-extracted-pdf/'+ticker+'.json' and
              x['providerComparison']['path']=='data/manual-extracted-api/'+ticker+'.json')
        for p,h in [(x['source'],x['hash']),(x['providerComparison']['path'],x['providerComparison']['sha256'])]:
            check(sha256_file(ROOT/p)==h)
            pins[p]=h
    return context,files,pins


def project(files, rubric=None):
    docs=[json.loads(b) for b in files.values()]
    if len(docs)==3:
        receipt,subject,work=docs
        rows={r['id']:r for r in subject['rows']}
        check(len(rows)==23 and sum(r['points'] for r in rows.values())==receipt['assessedPoints'])
        details={r['id']:r for r in work['effective']}
        history={k:{f:v.get(f) for f in ('latestEligibleCutoff','currentReassessmentPoints','updateStatus','basis')} for k,v in details.items()}
        result=dict(receipt=receipt,limits=subject['limits'],review=work['verdict'],historical=history)
    elif REPLAY in files:
        doc,=docs
        rows=doc['rows']
        check(len(rows)==doc['exactRows']==23 and all(r['expectedOutputHash']==r['actualOutputHash'] for r in rows.values()))
        details=rows
        result={k:v for k,v in doc.items() if k!='rows'}
    else:
        doc,=docs
        rows=doc['annual']
        details=rows
        result=dict(limitations=doc['limitations'],evidence=doc['source'],periods=sorted(doc['periods']),
                    yearChanges=doc['providerComparison']['conditionalYoYPercent'])
    if rubric:
        check(rubric in rows)
        result.update(row=rows[rubric],detail=details.get(rubric))
    else:
        result['rows']={k:{f:r[f] for f in ('points','status','origin','weight','basis','historical') if f in r}
                        for k,r in rows.items()}
    return result


def packet(context, files, pins, stage, role, rubric=None):
    timeline=None
    if stage in ('annual','incremental','resume') and FY+'WORKPAPER.json' in files:
        path=FY+'FR.json'
        evidence=(ROOT/path).read_bytes()
        h=hashlib.sha256(evidence).hexdigest()
        check(h==json.loads(files[FY+'WORKPAPER.json'])['FR'])
        pins={**pins,path:h}
        fr=json.loads(evidence)
        steps=fr['checkpoints']
        check(not fr['blocker'] and steps[0]['kind']=='BASELINE' and len(set(steps[0]['rubrics']))==23
              and steps[-1]['date']==context['request']['referenceDate']
              and all(a['date']<b['date'] for a,b in zip(steps,steps[1:])))
        timeline=[dict(date=s['date'],kind=s['kind'],rubrics=s['rubrics'])
                  for s in steps if not rubric or rubric in s['rubrics']]
    # Invalidate presentation on guard and selector changes as well as evidence drift.
    code={path:sha256_file(ROOT/path) for path in (
        'skills/vn30-rollout-orchestrator/scripts/control.py',
        'skills/vn30-rollout-orchestrator/scripts/runtime.py',
        'tools/scoring/annual_reassessment.py',
        'docs/03 SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md')}
    key=digest_json(dict(scope=context['operationKey'], pins=pins, code=code, stage=stage, role=role,
                         rubric=rubric, adapter=sha256_file(Path(__file__))))
    result=project(files,rubric)
    # No prior analyst conclusion is supplied to a blind reviewer.
    check(role in ('analyst','reviewer') and stage in BUDGETS)
    if role=='reviewer':
        result={'inspect':list(files),'rubric':rubric,'independentReviewRequired':True,
                'scope':'source verification only; request original evidence before assessment'}
        if len(files)==3:
            work=json.loads(list(files.values())[-1])
            result['evidencePointers']=['#/calc','#/mapping','#/index','#/FR']
            result['calculationFields']=list(work['calc'])
        elif REPLAY in files:
            result['compare']={k:v['expectedOutputHash'] for k,v in json.loads(files[REPLAY])['rows'].items()
                               if not rubric or rubric==k}
        else:
            original=json.loads(next(iter(files.values())))
            result['evidencePointers']=['#/periods','#/fy25Manifest','#/providerComparison/periods']
            result['basis']=original['limitations']
    if stage=='annual':
        result={'rubric':rubric,'annualOnly':True,'scope':'read original annual evidence; exclude cutoff conclusions',
                'firstRead':list(files),'required':'audited annual disclosure, actual publication, revision and units'}
        if len(files)==1 and REPLAY not in files:
            annual=json.loads(next(iter(files.values())))
            result['years']=sorted(y for y in annual['periods'] if len(y)==4 and y.isdigit())
            result['pointers']=['#/periods/'+year for year in result['years']]
        elif len(files)==3:
            result['pointers']=['WORKPAPER.json#/hist','WORKPAPER.json#/FR']
    if stage=='incremental':
        result=dict(retainedScheduleOnly=True,steps=timeline,
                    dependency=None if timeline else 'VERIFIED_ANNUAL_TRACE_REQUIRED')
    if stage=='annual' and timeline:
        result['baseline']=timeline[0]
    if stage=='resume':
        result={'reusable':'source projection only','refresh':['eligibility','expiry','revocation','material events','review'],
                'scope':'no automatic historical carry or authority reuse'}
        if role=='analyst':
            if FY+'WORKPAPER.json' in files:
                r=json.loads(files[FY+'OWNER_RESEARCH_ACCEPTANCE.json'])
                result.update({k:r[k] for k in ('status','assessedPoints','weightedCoveragePercent','inheritanceStatus')})
            elif REPLAY in files:
                replay=json.loads(files[REPLAY])
                result.update({k:replay[k] for k in ('mode','observedPoints','exactRows')})
            else:
                result['dependency']='VERIFY_ANNUAL_DISCLOSURES'
    doc=dict(key=key, stage=stage, role=role, scope=context['request'], permissions=context['permissions'],
             references=['docs/03 SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md',
                         'skills/vn30-rollout-orchestrator/references/single-ticker-contract.md'],
             nextRead={'review':'original pinned evidence and independent review contract',
                       'incremental':'check affected rows in order and revalidate historical eligibility',
                       'annual':'annual first; no cutoff-only assessment',
                       'resume':'live expiry, revocation and material changes via native resolver'}[stage],
             inputs=pins, retainedOnly=True, result=result)
    cap=BUDGETS[stage]
    if len(canonical_json(doc).encode())+1>cap:
        doc['result']=dict(overflow=True,selectOneRubric=True,fullReceiptPaths=list(files))
    check(len(canonical_json(doc).encode())+1<=cap)
    return doc


def shared_blockers(queue):
    # Deduplicate presentation only. No cross-ticker validity or negative cache.
    groups={}
    for row in queue['results']:
        for operation,code in row['blockers'].items():
            groups.setdefault((operation,code),[]).append(row['ticker'])
    return dict(source=digest_json(queue),dispatch=False,
                groups=[dict(operation=k[0],code=k[1],tickers=v) for k,v in sorted(groups.items())])


def emit(doc, execution_id, store):
    path=store/execution_id/(doc['key']+'.json')
    check(not store.is_symlink() and path.resolve()==store.resolve()/execution_id/(doc["key"]+".json"))
    if path.exists():
        check(not path.is_symlink() and path.read_bytes()==(canonical_json(doc)+'\n').encode())
        return dict(reusedProjection=path.name,executionId=execution_id,sha256=sha256_file(path),
                    authorityReused=False)
    atomic_json(path,doc,immutable=True)
    return doc


def field_projection(raw, reference, *, reviewer=False):
    """Summarize retained output. Never embed raw tool text, HTML, data URLs or images."""
    info = dict(reference=reference, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                authorityReused=False, kind='opaque')
    if raw.lstrip().startswith(b'{'):
        try:
            obj = json.loads(raw)
        except (UnicodeError, ValueError, RecursionError):
            return info
        info['kind']='object'
        if isinstance(obj,dict):
            for key in ('ticker','cutoff','status','executionId','code','reason','stage','productionAuthorized'):
                value=obj.get(key)
                if isinstance(value,bool) or (isinstance(value,str) and value.isascii()
                        and len(value)<=80 and value.replace('_','').replace('-','').isalnum()):
                    info[key]=value
            for key in ('operations','blockers','checkpoints','rows','completedStages'):
                if isinstance(obj.get(key),(list,dict)):
                    info[key+'Count']=len(obj[key])
            if not reviewer:
                for key in ('points','assessedPoints','weightedCoveragePercent'):
                    if key in obj and (obj[key] is None or type(obj[key]) is int and 0<=obj[key]<=100):
                        info[key]=obj[key]
    return info


def summary(context, role, path):
    """Only an existing, issuer-scoped, non-secret receipt can be referenced."""
    request=context['request']
    root=ROOT/'outputs/vn30-rollout/acceptance'/(request['ticker'].lower()+'-'+request['referenceDate'])
    check(path.is_absolute() is False and '..' not in path.parts)
    target=root/path
    check(target.resolve()==target and target.is_file() and target.suffix.lower() in
          ('.json','.log','.txt','.pdf','.png','.jpg','.html'))
    ref=target.relative_to(ROOT).as_posix()
    check(len(ref.encode())<=384)
    if target.suffix.lower()=='.json' and target.stat().st_size<=8*1024*1024:
        value=field_projection(target.read_bytes(),ref,reviewer=role=='reviewer')
    else:
        value=dict(reference=ref,sha256=sha256_file(target),bytes=target.stat().st_size,
                   kind='opaque',authorityReused=False)
    check(value.get('ticker',request['ticker'])==request['ticker'] and
          value.get('cutoff',request['referenceDate'])==request['referenceDate'])
    check(len(canonical_json(value).encode())+1<=2048)
    return value


def main(argv=None):
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--ticker',action='append',required=True)
    parser.add_argument('--cutoff',required=True)
    parser.add_argument('--sector',required=True)
    parser.add_argument('--universe-version',required=True)
    parser.add_argument('--stage',choices=BUDGETS,default='resume')
    parser.add_argument('--role',choices=['analyst','reviewer'],default='analyst')
    parser.add_argument('--rubric')
    parser.add_argument('--receipt',type=Path)
    args=parser.parse_args(argv)
    check(len(args.ticker)==1)
    ctx,files,pins=sources(args.ticker[0],args.cutoff,args.sector,args.universe_version)
    if args.receipt is not None:
        check(not args.rubric)
        print(canonical_json(summary(ctx,args.role,args.receipt)))
        return
    doc=packet(ctx,files,pins,args.stage,args.role,args.rubric)
    store=ROOT/'outputs/maintenance/retained-context'
    response=emit(doc,ctx['executionId'],store)
    # Only a narrow view is returned on the default agent path. Full immutable
    # input and permission records stay in the content-addressed manifest.
    if args.stage=='resume' and 'reusedProjection' not in response:
        path=store/ctx['executionId']/(doc['key']+'.json')
        response=dict(ticker=args.ticker[0],cutoff=args.cutoff,role=args.role,
                      reference=str(path.relative_to(ROOT)),sha256=sha256_file(path),
                      result=doc['result'],authorityReused=False)
    print(canonical_json(response))


if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,TypeError,OSError,IndexError,AttributeError,RecursionError) as error:
        print(canonical_json(dict(status='CONTEXT_UNAVAILABLE',kind=type(error).__name__,
                                  authorityReused=False,continueNativeChecks=True)))
        sys.exit(1)
