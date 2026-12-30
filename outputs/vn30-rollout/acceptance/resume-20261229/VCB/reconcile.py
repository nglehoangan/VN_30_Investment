"""Read-only inputs. Emit only isolated reconciliation manifests, never operational records."""
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
from tools.scoring import annual_reassessment as fr
from tools.scoring.vn30_current_snapshot_v2 import prepare

out = Path(__file__).parent
def read(path):
    return json.loads(Path(path).read_bytes())

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def save(name, doc):
    (out/name).write_text(json.dumps(doc, ensure_ascii=False, indent=2)+'\n')

projection = prepare()
assert projection == read(out/'effective-preview.json')
p = Path('docs/maintenance/uto-v1/VCB_FR_PORTABLE.json')
assert digest(p) == '7ce3f6b19e0512c8f48bef8fb99957ad8de7381b4e7efa928537b437f6c95e25'
record = read(p)
trace = fr.inspect_financial_execution(record['identity'], dict(path=str(p),sha256=digest(p)))
bundle = fr.artifact(record['nativeBundle'])
pending = {(r['date'],r['rubric']):r for r in fr.financial_blockers(trace)}
assert len(pending)==76 and not bundle['observations']
rows = []
lookup = {r['id']:i for i,r in enumerate(projection['rubrics'])}
for k,checkpoint in enumerate(trace['checkpoints']):
    for j,r in enumerate(checkpoint['rows']):
        key = checkpoint['date'], r['rubric']
        if key not in pending:
            continue
        rows.append(dict(**pending.pop(key),pointer=f'/trace/checkpoints/{k}/rows/{j}',
                         retainedCutoff=r['current']['cutoff'],reuse=r['reuse'],
                         status=r['current']['status'],review=r['current']['review'],
                         nonAdmissibleResearchReference=f"effective-preview.json#/rubrics/{lookup[key[1]]}"))
assert not pending and len(rows)==76
counts = Counter(r['date'] for r in rows)
save('FR-reconciliation.json',dict(source=str(p),sha256=digest(p),bundle=record['nativeBundle'],
     nativeObservations=len(bundle['observations']),byCheckpoint=counts,admitted=0,rows=rows))
delta = read(out/'pins/DELTA_INVENTORY.json')
staged = read(out/'staged-files.json')
profiles = {}
for f in (Path.home()/'Library/Application Support/VN30/PersonalOwnerUser').glob('*.json'):
    if f.name.startswith('snapshot-release-'): continue
    old = read(f).get('payload',{}).get('subject',{}).get('executablePins')
    if not old: continue
    h = sha256(json.dumps(old,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    for name,profile in delta['profiles'].items():
        if h != profile['arraySha256']:continue
        paths = [i['path'] for i in old]
        if name=='mbbDrift':
            paths += [*staged,'tools/scoring/vn30_current_snapshot_v2.py','tools/scoring/annual_reassessment.py',
                      'tools/scoring/vn30_research_worker.py','tools/scoring/vn30_wr01_native.py']
        profiles[name] = {p:staged[p]['staged'] if p in staged else digest(p) for p in dict.fromkeys(paths)}
assert len(profiles)==2
for p,details in staged.items():assert digest(p)==details['original']
save('pins/isolated-profile.json',dict(scope='VCB technical staging only. No production eligibility or approval.',
   currentHostActivationComparison=profiles['activationDrift'],snapshotComparisonWithPatch=profiles['mbbDrift'],
   hashes={str(p):digest(p) for p in [out/'integration.patch',out/'effective-preview.json',out/'FR-reconciliation.json',
       out/'BANK-REPLAY-20261230.json',out/'post-cutoff.json',out/'applicability-review.json',out/'pins/DELTA_INVENTORY.json',
       Path('tests/unit/test_vcb_effective_snapshot.py'),Path('tests/unit/test_vn30_snapshot_release_e2e.py')]}))
print(counts,{n:len(v) for n,v in profiles.items()})
