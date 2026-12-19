"""Inventory tracked sources and local rollout evidence. Never mutate inputs."""
import hashlib
import json
import os
import re
import subprocess
from collections import defaultdict, Counter
from pathlib import Path
from urllib.parse import unquote

OUT = Path('docs/architecture')
REPORTS = {'agent-stack-inventory.json', 'agent-stack-reference-graph.json',
           'cleanup-manifest.json', 'AGENT_ARCHITECTURE_IMPLEMENTATION_REPORT.md'}
CODE = {'.ts', '.tsx', '.js', '.mjs', '.py', '.sh', '.cjs'}
PROTECTED = re.compile('publication|approval|receipt|authority|authorization|pub0[1-4]', re.I)
REPLAY = re.compile('replay|historical|retained|legacy', re.I)
TOKEN = re.compile(rb'(?<![\w@./%+-])[\w@./%+-]+\.(?:tsx?|m?js|cjs|py|sh|json|md|ya?ml|prisma|zip)\b|\b[a-f0-9]{64}\b')
IMPORT = re.compile(r'''(?:from\s+|import\s*\(?|require\s*\()\s*['"]([^'"]+)['"]|^from ([\w.]+) import''', re.M)
PIN = re.compile(rb'"path"\s*:\s*"([^"\\]+\.(?:tsx?|m?js|py|sh))"\s*,\s*"sha256"\s*:\s*"([a-f0-9]{64})"')


def files():
    paths = set(subprocess.check_output(['git', 'ls-files', '-z']).decode().strip('\0').split('\0'))
    for root in ('outputs', 'skills', 'tools', 'scripts', 'src', 'tests', 'docs'):
        paths.update(str(p) for p in Path(root).rglob('*') if p.is_file()
                     and '__pycache__' not in p.parts and p.name != '.DS_Store')
    return sorted(p for p in paths if Path(p).is_file() and not Path(p).is_symlink()
                  and Path(p) not in {OUT / name for name in REPORTS})


def inventory():
    paths = files()
    hashes, names, by_hash = {}, defaultdict(list), defaultdict(list)
    for p in paths:
        with open(p, 'rb') as f:
            hashes[p] = hashlib.sha256(f.read()).hexdigest()
        names[Path(p).name].append(p)
        by_hash[hashes[p]].append(p)
    refs, incoming, imported = defaultdict(set), defaultdict(set), set()
    drift = defaultdict(set)
    for p in paths:
        suffix = Path(p).suffix.lower()
        if suffix not in CODE | {'.json', '.md', '.txt', '.yaml', '.yml', '.prisma', '.log'}:
            continue
        data = Path(p).read_bytes()
        base = os.path.dirname(p)
        for match in set(TOKEN.findall(data)):
            key = unquote(match.decode()) if not match.startswith(b'@/') else 'src/' + match.decode()[2:]
            local = os.path.normpath(os.path.join(base, key))
            if key in hashes:
                refs[p].add(key)
            elif local in hashes:
                refs[p].add(local)
            elif key in by_hash:
                refs[p].update(by_hash[key])
            elif '/' not in key and len(names.get(key, [])) == 1:
                refs[p].add(names[key][0])
        if suffix in CODE:
            for js, py in IMPORT.findall(data.decode(errors='replace')):
                target = py.replace('.', '/') if py else js.replace('@/', 'src/')
                if target.startswith('.'):
                    target = os.path.normpath(os.path.join(base, target))
                for stem in (target, target + '/index', base + '/' + target):
                    found = next((stem + ext for ext in ('', '.ts', '.tsx', '.js', '.mjs', '.py')
                                  if stem + ext in hashes), None)
                    if found:
                        refs[p].add(found)
                        imported.add(found)
                        break
        if suffix == '.json':
            for raw, sha in PIN.findall(data):
                target = raw.decode()
                if target.startswith(('src/', 'tools/', 'scripts/', 'skills/')) and hashes.get(target) != sha.decode():
                    drift[target, sha.decode()].add(p)
        refs[p].discard(p)
        for q in refs[p]:
            incoming[q].add(p)
    issues = []
    for (target, expected), sources in sorted(drift.items()):
        issues.append(dict(path=target, expected=expected, current=hashes.get(target), referencedBy=sorted(sources)))
    uncertain = {item['path'] for item in issues}
    rows = []
    for p in paths:
        if not (p.startswith(('skills/', 'tools/', 'scripts/', 'src/', 'tests/', 'outputs/'))
                or PROTECTED.search(p) or REPLAY.search(p) or 'worker' in p.lower()
                or p in ('package.json', 'prisma/schema.prisma') or p in uncertain):
            continue
        protected = any(PROTECTED.search(k) for k in (p, *incoming[p], *refs[p]))
        replay = any(REPLAY.search(k) for k in (p, *incoming[p], *refs[p]))
        skill = p.startswith('skills/') and p.endswith('/SKILL.md')
        if p in uncertain:
            disposition, reason = 'BLOCKED_UNCLEAR_REFERENCE', 'Different executable pin. Resolve exact historical bytes before migration.'
        elif skill and 'rollout-orchestrator' not in p:
            disposition, reason = 'WRAP_ACTIVE', 'Existing skill contract. Keep guarded entry point.'
        elif protected or replay or incoming[p] or skill or p.startswith(('tests/', 'outputs/')):
            disposition, reason = 'KEEP_ACTIVE', 'Retain evidence, test, entry point or referenced component in place.'
        else:
            disposition, reason = 'BLOCKED_UNCLEAR_REFERENCE', 'Static inspection cannot exclude dynamic or manual use.'
        rows.append(dict(path=p, type='skill' if skill else Path(p).suffix or 'file', sha256=hashes[p],
                         references=sorted(refs[p]), referencedBy=sorted(incoming[p]), imported=p in imported,
                         active='ENTRY' if skill else 'STATIC_IMPORT' if p in imported else 'UNVERIFIED',
                         historicalReplay=replay, publicationApprovalDependency=protected,
                         disposition=disposition, reason=reason,
                         risk='HIGH' if protected or replay or p in uncertain else 'REVIEW'))
    return rows, dict(filesScanned=len(paths), edges={p: sorted(v) for p, v in sorted(refs.items()) if v},
                      executablePinDifferences=issues)


if __name__ == '__main__':
    rows, graph = inventory()
    OUT.mkdir(parents=True, exist_ok=True)
    counts = Counter(row['disposition'] for row in rows)
    for filename, obj in [('agent-stack-inventory.json', rows), ('agent-stack-reference-graph.json', graph),
                          ('cleanup-manifest.json', dict(counts=counts, deletionAuthorized=False, deletions=[],
                            backlog=[r['path'] for r in rows if r['disposition']=='BLOCKED_UNCLEAR_REFERENCE']))]:
        (OUT / filename).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')
    print(len(rows), counts, len(graph['executablePinDifferences']))
