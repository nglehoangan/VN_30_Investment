"""Single-ticker maintenance worker. Evidence candidates only, never a scoring adapter."""
import argparse
import datetime as dt
import importlib.util
import json
import re
from decimal import Decimal
from pathlib import Path
from control import ROOT, Universe, Rollout, Worker, prepare, require_input_identity, digest
from subprocess import SubprocessError

SKILL = 'vn30-market-price-corporate-actions'
PDF = 'read-pdf-json-first'
EVENT = 'fetch-vietstock-dividend-pdfs'


def module(skill, filename):
    spec = importlib.util.spec_from_file_location(Path(filename).stem, ROOT/'skills'/skill/filename)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


pdf = module(PDF, 'reconcile.py')
transport = module(EVENT, 'scripts/fetch.py')
carry = module(SKILL, 'scripts/share_count_carry_forward.py')


def snapshots(root, symbol, cutoff):
    observations, errors = [], []
    for path in sorted((root/'data/market-source/tcbs').glob('*/5.11-'+symbol+'.raw.json')):
        day = path.parent.name[:10]
        if day > cutoff:
            continue
        try:
            dt.date.fromisoformat(day)
            raw = pdf.retained(path)
            row, = json.loads(raw)['content']
            info = row['securitiesInfo']
            if row['symbol'] != symbol or info['symbol'] != symbol or info['codeId'] != row['codeId']:
                raise ValueError('TCBS_SCOPE')
            qty = info['listingQtty']
            if type(qty) is not int or qty <= 0 or not row['isinCode']:
                raise ValueError('TCBS_LISTING')
            observations.append(dict(path=str(path.relative_to(root)),sha256=pdf.sha(raw),
                                     isin=row['isinCode'],venue=row['tradePlace'],code=row['codeId'],
                                     issuer=row['issuerId'],captureDirectoryDate=day,listed=qty))
        except (ValueError, KeyError, TypeError, OSError) as e:
            errors.append([str(path.relative_to(root)),type(e).__name__])
    return dict(observations=observations, errors=errors,
                conflicts=len({(x['isin'],x['venue'],x['code'],x['issuer']) for x in observations})>1,
                outstandingVerified=False)


TOPICS = re.compile('cổ phiếu quỹ|lãi cơ bản|bình quân gia|cổ phiếu phổ thông|cổ tức|'
                    'chưa phân phối|không kiểm soát|vốn chủ sở hữu|vón chủ|'
                    'mua sắm|thanh lý|chuyển giao|góp vốn|xây dựng cơ bản|'
                    'dự phòng rủi ro|lợi nhuận thuần của cổ đông|tài sản có rủi ro|vốn tự có', re.I)


def cells(packet, cutoff):
    """Keep variant-specific locators. No automatic concept inference from matching amounts."""
    rows = []
    for report, group in packet['reports'].items():
        for year, period in group['periods'].items():
            if not re.fullmatch(r'\d{4}', year) or year+'-12-31' > cutoff:
                continue
            for vi, variant in enumerate(period['variants']):
                source = variant['source']
                for gi, g in enumerate(variant['groups']):
                    for ri, r in enumerate(g['rows']):
                        if not TOPICS.search(r.get('label') or ''):
                            continue
                        rows.append(dict(period=year,scope=variant.get('reportingScope'),
                            pointer=f"/reports/{report}/periods/{year}/variants/{vi}/groups/{gi}/rows/{ri}",
                            revision=variant.get('id'),hash=source.get('payloadHash'),
                            **{k:r.get(k) for k in ('label','value','status','unit','scale','sourcePage','reviewStatus')}))
    return rows


def replay(context, packet):
    """Reproduce retained sensitivities only. Never select a revision or inherit a score."""
    if packet['subjectTicker'] != context['request']['ticker'] or packet['cutoff'] != context['request']['referenceDate']:
        raise ValueError('DIAGNOSTIC_SCOPE')
    if packet['securityId'] != context['request']['securityId'] or packet['universe'] != context['request']['universe']['version']:
        raise ValueError('DIAGNOSTIC_IDENTITY')
    p, r = packet['PSV'], packet['REINV']
    shares = Decimal(str(p['denominator']))
    if not shares.is_finite() or shares <= 0:
        raise ValueError('DENOMINATOR')
    out = dict(denominator=str(shares), sensitivityOnly=True)
    for name in ('EPS','parentBVPS'):
        values = [str(round(Decimal(str(x))*1000000/shares,2)) for x in p[name]['millionVND']]
        if list(map(Decimal,values)) != [Decimal(str(x)) for x in p[name]['VNDPerShare']]:
            raise ValueError('REPLAY_MISMATCH')
        out[name] = values
    for key in ('preProvisionMillions','provisionsMillions','parentProfitMillions','retainedMillions'):
        out[key+'Delta'] = r[key][-1]-r[key][0]
    return out


def collect(context, universe, checkpoint, root=ROOT, *, event_store=None):
    req = context['request']
    symbol, end, params = req['ticker'], req['referenceDate'], req['parameters']
    start = params['start']
    receipts = []
    def emit(name, status, **details):
        row = dict(subjectTicker=symbol, capability=name, status=status, **details)
        receipts.append(row)
        checkpoint(name,row)

    def attempt(name, fn):
        try:
            return fn()
        except (OSError, ValueError, KeyError, TypeError, IndexError, ArithmeticError, RuntimeError, SubprocessError) as exc:
            emit(name,'INVOKED_BUT_INCOMPLETE',error=type(exc).__name__,reason=str(exc)[:160])
            return None

    def packet(path):
        raw = pdf.retained(root/path)
        return require_input_identity(context,json.loads(raw)), pdf.sha(raw)

    ok, gap = 'INVOKED_SUCCESSFULLY','INVOKED_BUT_INCOMPLETE'
    for skill in (PDF, EVENT):
        sub = prepare(dict(ticker=symbol,referenceDate=end,skill=skill,purpose=req['purpose'],
                           parameters=params),universe)
        emit(skill+' guard',ok,executionId=sub['executionId'])
    notes, extras = [], []
    def note_index():
        doc,h = packet(f'data/manual-extracted-pdf/notes/{symbol}.json')
        notes.extend(doc['documents'])
        refs = []
        for item in notes:
            hits = [p['page'] for p in item['pages'] if TOPICS.search(p.get('text') or '')]
            refs.append(dict(hash=item['sourceHash'],identity=item.get('identity'),candidatePages=hits))
        emit('notes',ok if refs else gap,sha256=h,documents=refs,reviewed=False)
    attempt('notes',note_index)
    for file in sorted((root/'data/manual-extracted-pdf/supplements').glob('*/'+symbol+'/*.json')):
        def supplement():
            doc,h=packet(file)
            s=doc['source']
            if s['sha256']!=file.stem or s['ticker']!=symbol:
                raise ValueError('SUPPLEMENT_SCOPE')
            if s['periodEnd'] <= end:
                extras.append(s)
                emit('supplement',ok if not doc.get('errors') else gap,sha256=h,source=s['sha256'],
                     period=s['periodEnd'],pages=[p['page'] for p in doc['notes'] if TOPICS.search(p.get('text') or '')])
        attempt('supplement',supplement)
    if not extras:
        emit('supplements','NOT_INVOKED_INELIGIBLE',reason='No usable retained supplement')
    def documents():
        raw=pdf.retained(root/'docs/fundamental-data-engine/issuer-document-routes.json')
        entry,=[x for x in json.loads(raw)['issuers'] if x['ticker']==symbol]
        rows=pdf.reconcile(root,symbol,entry['documents'],notes,extras,transport,
                           params['online'] and bool(notes))
        emit('documents',ok if rows and all(x['verified']==x['paths'] for x in rows) else gap,
             routesHash=pdf.sha(raw),landing=entry['discoveryUrl'],documents=rows)
    attempt('documents',documents)
    annual = {}
    for folder in ('manual-extracted-pdf','manual-extracted-api'):
        def financial():
            doc,h=packet('data/'+folder+'/'+symbol+'.json')
            rows=cells(doc,end)
            annual[folder] = rows
            unresolved = []
            if folder == 'manual-extracted-api':
                refs = {(v['source']['rawPayloadLocation'], v['source']['payloadHash'])
                        for report in doc['reports'].values() for period in report['periods'].values()
                        for v in period['variants']}
                for path, expected in sorted(refs):
                    f = root/path
                    if not f.resolve().is_relative_to(root/'data/manual-extracted-api/raw/cafef'):
                        raise ValueError('RAW_CAPTURE_SCOPE')
                    try:
                        if pdf.sha(pdf.retained(f)) != expected:
                            unresolved.append([path,'MISMATCH'])
                    except OSError:
                        unresolved.append([path,'UNAVAILABLE'])
            emit(folder,ok if rows and not unresolved else gap,sha256=h,rows=rows,
                 rawIssues=unresolved,reviewed=False)
        attempt(folder,financial)
    variants = {}
    for provider, rows in annual.items():
        for row in rows:
            if re.search('lãi cơ bản', row['label'], re.I):
                variants.setdefault(row['period'],[]).append(
                    [provider,row['scope'],row['value'],row['unit'],row['pointer']])
    differences = [k for k,values in variants.items() if len({v[2] for v in values})>1]
    emit('EPS revision review',gap if differences or not variants else ok,
         candidates=variants,differentValues=differences,automaticSelection=False)
    t=attempt('TCBS-5.11',lambda:snapshots(root,symbol,end))
    if t is not None:
        emit('TCBS-5.11',ok if t['observations'] and not t['errors'] and not t['conflicts'] else gap,**t)
    # Native goals already schedule corporate_actions. Never call the provider twice.
    if event_store is not None:
        from tools.scoring import vn30_goal_sources as sources
        identity = dict(ticker=symbol, cutoff=end, securityId=req['securityId'],
                        exchange=req['exchange'], universe=req['universe'])
        def acquire():
            inventory = sources.retained(identity) if params['online'] else {'calendars': []}
            return sources.collect(identity, universe, event_store, inventory,
                                   start if params['online'] else None, ('dividend','treasury'))
        routes = attempt('corporate_actions', acquire)
        for route, row in (routes or {}).items():
            emit(route,row['capabilityStatus'],attempt=row)
    for candidate in sorted((root/'data/manual-extracted-pdf').glob(symbol+'-*-maintenance-*.json')):
        def page_review():
            raw=pdf.retained(candidate)
            artifact=json.loads(raw)
            req0=artifact['context']['request']
            if any(req0[k]!=req[k] for k in ('ticker','securityId','referenceDate','universe')):
                raise ValueError('PAGE_CONTEXT_MISMATCH')
            page=require_input_identity(context,artifact['review'])
            path=root/page['path']
            if not path.resolve().is_relative_to(root/'data/manual-download'/symbol) or pdf.sha(pdf.retained(path))!=page['sha256']:
                raise ValueError('PAGE_REVISION_MISMATCH')
            emit('page candidate',ok,path=str(candidate.relative_to(root)),sha256=pdf.sha(raw),
                 source=page['sha256'],page=page['page'],reviewed=False)
        attempt('page candidate',page_review)
    history=root/'docs/maintenance'/f"{symbol.lower()}-{end.replace('-','')}"/'research'
    diagnostics=sorted(history.glob('exec-*/five-final/FINAL_THREE_DIAGNOSTIC.json'))
    if not diagnostics:
        emit('historical reconciliation','NOT_INVOKED_INELIGIBLE',reason='No matching diagnostic')
    for f in diagnostics:
        def diagnostic():
            data=pdf.retained(f)
            diag=json.loads(data)
            for source,pin in diag['pins'].items():
                path=(root/source).resolve()
                if not path.is_relative_to(root) or pdf.sha(pdf.retained(path))!=pin:
                    raise ValueError('HISTORICAL_INPUT_CHANGED')
            market=f.parent.parent/'MARKET.json'
            if diag['pins'].get(str(market.relative_to(root))) != pdf.sha(pdf.retained(market)):
                raise ValueError('MARKET_PIN')
            m=json.loads(pdf.retained(market))
            require_input_identity(context,m['review'])
            if m['review']['through'] != end:
                raise ValueError('MARKET_REVIEW_CUTOFF')
            require_input_identity(context,m['anchor'])
            selection=carry.assess_share_count(m['anchor'],end,m['review'])
            conflicts=[x['path'] for x in (t or {}).get('observations',[])
                       if start<=x['captureDirectoryDate']<=end and str(x['listed'])!=m['anchor']['shares']]
            emit('historical reconciliation',gap if conflicts or selection.get('shares') is None or not t or t['conflicts'] or t['errors'] or not t['observations'] else ok,sha256=pdf.sha(data),
                 historicalReference=selection,listingDifferences=conflicts,calculation=replay(context,diag),
                 currentAdoption=False)
        attempt('historical reconciliation',diagnostic)
    emit('economic linkage','PUBLIC_EVIDENCE_INSUFFICIENT',reason='No automatic event completeness, cycle or project attribution')
    emit('formal promotion','AUTHORIZATION_BLOCKED',reason='Maintenance scope')
    return dict(ticker=symbol,executionId=context['executionId'],status='COMPLETED',evidence=receipts)


def run(symbol, cutoff, start, version, store, online=False, revision='1'):
    if dt.date.fromisoformat(start)>dt.date.fromisoformat(cutoff):
        raise ValueError('INVALID_WINDOW')
    universe=Universe(version)
    raw=dict(ticker=symbol,referenceDate=cutoff,skill=SKILL,purpose='RETROSPECTIVE_RESEARCH',
             parameters=dict(start=start,online=online,maintenanceRevision=revision,
                             implementation=digest([pdf.sha(Path(p).read_bytes()) for p in
                             (__file__,pdf.__file__,transport.__file__,carry.__file__)] )))
    q=Rollout(store,universe)
    queue=q.plan([raw])
    result=q.run_next(queue,Worker(SKILL,lambda c,k:collect(c,universe,k,event_store=q.store)))
    return dict(queue=queue,result=result or q.status(queue)['jobs'][0])


if __name__=='__main__':
    p=argparse.ArgumentParser(allow_abbrev=False)
    for flag in ('ticker','cutoff','start','universe-version','store'):
        p.add_argument('--'+flag,required=True,action='append')
    p.add_argument('--online',action='store_true')
    p.add_argument('--revision',default='1')
    a=p.parse_args()
    if any(len(x)!=1 for x in vars(a).values() if isinstance(x,list)):
        p.error('Repeated scope')
    result=run(a.ticker[0],a.cutoff[0],a.start[0],a.universe_version[0],a.store[0],a.online,a.revision)
    print(json.dumps(dict(queue=result['queue'],status=result['result'].get('status'),
                          blockers=result['result'].get('blockers'))))
    if result['result'].get('status') != 'COMPLETED':
        raise SystemExit(1)
