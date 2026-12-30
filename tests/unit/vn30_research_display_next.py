"""Bounded read-only HTTP acceptance against the running project."""
import json
import sys
from pathlib import Path
from http.client import HTTPConnection
from contextlib import closing

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.scoring import vn30_lifecycle as flow


def get(path):
    with closing(HTTPConnection('127.0.0.1',3000,timeout=120)) as conn:
        conn.request('GET',path)
        r=conn.getresponse()
        return r.status,r.getheader('Location'),r.read()


if __name__=='__main__':
    failed=[]
    for k in ('VNM','FPT','ACB','TCB','MBB','VCB'):
        path=flow.route(k)
        expected=flow.publication(k)
        api,_,body=get('/api'+path)
        page,_,html=get(path)
        ok=(api==404 and page==200 and b"No eligible publication" in html if not expected else
            api==page==200 and json.loads(body)==expected and k.encode() in html)
        if k=='VCB':
            ok=ok and all(x in html for x in [b'MATERIAL_REVIEW_PENDING',b'No confirmed score',
                b'S4 share-count',b'76 FR',b'Research only',b'42'])
        print(k,api,page,ok,flush=True)
        if not ok:failed.append(k)
    for alias in ('VCB/research','legacy/FPT','tcb-personal-mac','tcb-delegated'):
        for base in ('/api',''):
            status,url,_=get(base+'/company-assessment/'+alias)
            print(alias,status,url,flush=True)
            if status!=308 or not url.startswith(base+'/company-assessment/'):failed.append(alias)
    assert not failed,failed
