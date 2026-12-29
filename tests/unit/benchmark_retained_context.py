"""Offline paired context benchmark. Requires optional tiktoken only for counting."""
import json
import sys
import subprocess
import tempfile
import statistics
import time
from pathlib import Path

from tools.maintenance import retained_context as c


def measure(function):
    times=[]
    for _ in range(9):
        start=time.perf_counter_ns()
        data=function()
        times.append(time.perf_counter_ns()-start)
    return data,round(statistics.median(times)/1e6,3)


def verify(k,files,doc):
    assert not any(doc['permissions'].values()) and doc['retainedOnly']
    r=doc['result']
    if k=='VCB':
        receipt,subject,work=map(json.loads,files.values())
        assert r['receipt']==receipt and r['limits']==subject['limits']
        assert sum(a['points'] for a in r['rows'].values())==42
        for a in subject['rows']:
            for f in ('points','status','weight','origin'):
                assert a.get(f)==r['rows'][a['id']].get(f)
        for a in work['effective']:
            assert all(a.get(f)==v for f,v in r['historical'][a['id']].items())
        assert sum(v['updateStatus']=='MATERIAL_REVIEW_PENDING' for v in r['historical'].values())==2
    elif k=='MBB':
        replay=json.loads(files[c.REPLAY])
        assert len(r['rows'])==23 and r['observedPoints']==41 and not r['productionAuthorized']
        assert sum(a['points'] for a in r['rows'].values())==41
        assert any(a['points']==0 for a in r['rows'].values())
        for key,row in replay['rows'].items():
            assert row['actualOutputHash']==row['expectedOutputHash']
            assert all(row[f]==r['rows'][key][f] for f in ('points','status'))
    else:
        x=json.loads(next(iter(files.values())))
        assert r['yearChanges']==x['providerComparison']['conditionalYoYPercent']
        assert all(r['rows'][key]=={'status':a['status']} for key,a in x['annual'].items())


def run(out):
    import tiktoken
    enc=tiktoken.get_encoding('o200k_base')
    def size(data,ms,calls):
        return dict(bytes=len(data),tokens=len(enc.encode_ordinary(data.decode())),medianMs=ms,
                    modeledReads=calls)
    results={}
    def call(cmd):
        start=time.perf_counter_ns()
        data=subprocess.check_output(cmd)
        return data,(time.perf_counter_ns()-start)/1e6
    def live(ctx,files,pins,k,sector):
        # Actual local CLI processes. A single combined cat is also measured.
        combined,elapsed=call(['cat',*files])
        separate=[call(['cat',p]) for p in files]
        assert b''.join(b for b,_ in separate)==combined
        with tempfile.TemporaryDirectory() as tmp:
            cmd=[sys.executable,'-B','-c',
                 "import sys;from tools.maintenance import retained_context as c;from pathlib import Path;"
                 "ctx,f,p=c.sources(sys.argv[1],'2026-11-30',sys.argv[2],c.VERSION);"
                 "doc=c.packet(ctx,f,p,'review','analyst');"
                 "print(c.canonical_json(c.emit(doc,ctx['executionId'],Path(sys.argv[3]))))",k,sector,tmp]
            fresh,ms=call(cmd)
            verify(k,files,json.loads(fresh))
            same,reuse=call(cmd)
            assert 'reusedProjection' in json.loads(same)
            # Change only the evidence blob in a disposable supplemental fixture.
            change={**pins,'supplement':c.digest_json({'value':1})}
            old=c.packet(ctx,files,change,'review','analyst')
            c.emit(old,ctx['executionId'],Path(tmp))
            change['supplement']=c.digest_json({'value':2})
            successor=c.packet(ctx,files,change,'review','analyst')
            assert old['key']!=successor['key'] and old['result']==successor['result']
            start=time.perf_counter_ns()
            miss=c.emit(successor,ctx['executionId'],Path(tmp))
            assert 'reusedProjection' not in miss
            changedBytes=c.canonical_json(miss).encode()
            def stat(data,duration,count):
                return dict(tokens=len(enc.encode_ordinary(data.decode())),bytes=len(data),ms=round(duration,3),processes=count)
            return dict(batch=stat(combined,elapsed,1),separate=stat(combined,sum(m for _,m in separate),len(files)),
                        fresh=stat(fresh,ms,1),repeat=stat(same,reuse,1),changedMissBytes=len(changedBytes))

    for k,sector in [('VCB','BANK'),('MBB','BANK'),('HPG','MATERIALS')]:
        ctx,files,pins=c.sources(k,'2026-11-30',sector,c.VERSION)
        raw,ms=measure(lambda:b'\n'.join(files.values()))
        compact,elapsed=measure(lambda:c.canonical_json(c.packet(ctx,files,pins,'review','analyst')).encode())
        doc=json.loads(compact)
        verify(k,files,doc)
        assert doc['inputs']==pins and 'overflow' not in doc['result']
        assert c.packet(ctx,files,pins,'review','reviewer')['key']!=doc['key']
        repeat=c.packet(ctx,files,pins,'review','analyst')
        assert repeat==doc
        changed=c.packet(ctx,files,{**pins,'isolatedEvidence':c.digest_json({'revision':2})},'review','analyst')
        assert changed['key']!=doc['key']
        results[k]=dict(before=size(raw,ms,len(files)),after=size(compact,elapsed,1),inputs=pins,
                        unchangedKey=True,changedDependencyMiss=True,cli=live(ctx,files,pins,k,sector))
    path=c.ROOT/'docs/maintenance/vcb-20261130/root-production/QUEUE_RESULTS.json'
    queue=json.loads(path.read_bytes())
    raw,ms=measure(lambda:c.canonical_json([{'ticker':r['ticker'],'blockers':r['blockers']} for r in queue['results']]).encode())
    compact,elapsed=measure(lambda:c.canonical_json(c.shared_blockers(queue)).encode())
    grouped=json.loads(compact)
    for row in queue['results']:
        assert row['blockers']=={g['operation']:g['code'] for g in grouped['groups'] if row['ticker'] in g['tickers']}
    queue['results'][0]['sha256']='changed-isolated-fixture'
    assert c.shared_blockers(queue)['source']!=grouped['source']
    results['shared']=dict(before=size(raw,ms,1),after=size(compact,elapsed,1),groups=len(grouped['groups']))
    c.atomic_json(out/'shared-blockers.json',grouped)
    c.atomic_json(out/'benchmark.json',dict(encoding=enc.name,tiktoken=tiktoken.__version__,results=results))
    for key,row in results.items():print(key,row['before'],row['after'])


if __name__=='__main__':run(Path(sys.argv[1]))
