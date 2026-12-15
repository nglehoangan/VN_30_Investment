"""Recompute the MBB native research fixture using each retained exact executable."""
import argparse
import itertools
import json
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from tools.maintenance.common import digest_json
from tools.scoring.vn30_lifecycle import ROOT as root
from tools.scoring.vn30_wr01_native import MODULES, GROUPS

p=root/'outputs/vn30-rollout/acceptance/mbb-2026-11-30/WP5_HISTORICAL_NORMALIZED_CANDIDATE'
bundle=json.loads((p/'WP5_V30_INDEPENDENT_REVIEW_SIGNING_PAYLOAD.json').read_bytes())
reg=json.loads((p/'MBB_WP5_V30_EXECUTION.json').read_bytes())
runner='tools/scoring/vn30_wr01_native.mjs'
def h(data): return sha256(data).hexdigest()
def recover(path, expected):
    original=root/path
    if original.is_file() and h(original.read_bytes())==expected:return original.read_bytes()
    revisions=subprocess.check_output(['git','log','--all','--format=%H','--',path],text=True).splitlines()
    for rev in revisions:
        x=subprocess.run(['git','show',f'{rev}:{path}'],capture_output=True)
        if x.returncode==0 and h(x.stdout)==expected:return x.stdout
    raise ValueError(f'EXACT_ASSET_UNAVAILABLE:{path}:{expected}')
def replay(runtime,payload):
    x=subprocess.run(['node',runner],input=json.dumps(payload),cwd=runtime,text=True,capture_output=True,timeout=50)
    if x.returncode: raise ValueError('NATIVE_PROCESS_FAILED:'+x.stderr[-400:])
    return json.loads(x.stdout)
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(Path('/private/tmp')):
        parser.error('Use a disposable output under /private/tmp.')
    rows={}
    with TemporaryDirectory(dir='/private/tmp') as d, ZipFile(root/bundle['legacyEvidenceArchive']['path']) as archive:
        t=Path(d)
        shutil.copytree(root/'src',t/'src')
        shutil.copytree(root/'tools/scoring/isolated/wp5-v30',t/'tools/scoring/isolated/wp5-v30')
        (t/'node_modules').symlink_to(root/'node_modules',target_is_directory=True)
        (t/'tools/scoring').mkdir(parents=True,exist_ok=True)
        manifest=json.loads(archive.read('MANIFEST_SHA256.json'))
        assert all(h(archive.read(name))==digest for name,digest in manifest.items())
        for k,r in bundle['rows'].items():
            try:
                if r['kind']=='RETAINED_CAMPAIGN_V2':
                    pro=json.loads(archive.read(r['sourceArchiveMember']))
                    original=pro['receipt']
                    assert digest_json(pro)==r['proposalHash']
                    for source in pro['retained'].values():
                        assert h(archive.read('campaign-v2/native/'+source['file']))==source['sha256']
                    analyst=json.loads(archive.read('campaign-v2/native/'+pro['retained']['analystInput']['file']))
                    refs=pro['evidence']
                    mod,entry=MODULES[k]
                    family=k.split('-')[0]
                    path=f'src/domain/current-scoring/{mod}'+('-campaign' if family in GROUPS else '')+'.ts'
                    grant_pin=pro['authorization']
                    grant_data=(root/grant_pin['path']).read_bytes()
                    assert h(grant_data)==grant_pin['sha256']
                    implementation=json.loads(grant_data)['implementation']
                    for pin in original['modulePins']:
                        (t/pin['path']).write_bytes(recover(pin['path'],pin['sha256']))
                    (t/runner).write_bytes(recover(runner,original['runnerHash']))
                    if family in GROUPS: (t/path).write_bytes(recover(path,implementation[path]))
                    payload=dict(modulePath=path,entry=entry,assessment=analyst['assessment'],sector=pro['identity']['sector'],
                                                                        rubric=k,identity=pro['identity'],locators={ref:row['locator'] for ref,row in refs.items()})
                    if family in GROUPS:payload['proposalOnly']=True
                    for order in itertools.permutations(refs):
                        payload['refs']=list(order)
                        if digest_json(payload)==original['inputHash']:break
                    else:raise ValueError('EXACT_NATIVE_INPUT_BINDING_NOT_REPRODUCED')
                    out=replay(t,payload);out['status']='PROPOSED_ONLY'
                    expected=original['outputHash'];observed=digest_json(out)
                else:
                    current=reg['checkpoints']['2026-11-30']['rows'][k]
                    payload=current['input']
                    assert digest_json(payload)==r['inputHash']
                    for item in bundle['candidateExecutables']:
                        assert h((root/item['path']).read_bytes())==item['sha256']
                    (t/runner).write_bytes((root/runner).read_bytes())
                    out=replay(t,payload)
                    expected=r['nativeOutputHash'];observed=h(json.dumps(out,sort_keys=True,separators=(',',':')).encode())
                rows[k]={'status':'EXACT_MATCH' if expected==observed else 'OUTPUT_DRIFT','points':out['points'],
                                                'expectedOutputHash':expected,'actualOutputHash':observed}
            except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
                rows[k]={'status':'BLOCKED','reason':str(e)}
            print(k,rows[k]['status'],rows[k].get('points',rows[k].get('reason','')),flush=True)
    result={'mode':'ISOLATED_NATIVE_OUTPUT_REPLAY','rows':rows,'exactRows':sum(x['status']=='EXACT_MATCH' for x in rows.values()),
                                    'observedPoints':sum(x['points'] for x in rows.values() if x['status']=='EXACT_MATCH'),
                                    'productionAuthorized':False}
    with args.output.open('x') as output:
        json.dump(result,output,indent=2,sort_keys=True)
        output.write('\n')
    return int(result['exactRows'] != len(bundle['rows']))


if __name__ == '__main__':
    raise SystemExit(main())
