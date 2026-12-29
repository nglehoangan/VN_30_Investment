"""System-maintenance inventory. Never copy provider configuration contents."""
import csv, hashlib, json, re, sys, subprocess
from collections import Counter
from pathlib import Path
from tools.maintenance import agent_stack_inventory as stack

def main(dst):
    prior = {r['path']:r for r in json.loads((stack.OUT/'agent-stack-inventory.json').read_bytes())}
    home = Path.home()
    paths = {Path(f) for f in stack.files() if not f.startswith(str(dst)+'/')}
    paths.update(p for p in Path('.').glob('AGENTS.md'))
    for root in ['.agents/skills', '.codex/skills','.codex/plugins/cache','.copilot/skills']:
        paths.update((home/root).rglob('SKILL.md'))
    for root in ['.codex','.agents','.copilot','.config/github-copilot','Library/Application Support/Code/User']:
        for pattern in ['AGENTS.md','config.toml','config.json','settings.json','agents/*.toml','agents/*.md','prompts/*.md','mcp.json','copilot-instructions.md']:
            paths.update((home/root).glob(pattern))
    git={line.split('\t',1)[1]:line.split()[1] for line in subprocess.check_output(['git','ls-files','-s','-z']).decode().split('\0') if line}
    paths.update(Path(p) for p in subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z']).decode().split('\0') if p and not p.startswith(str(dst)+'/'))
    paths.update((home/'Library/Application Support/Code/User/globalStorage/github.copilot-chat').glob('*-agent/*.agent.md'))
    paths.update((home/'.codex/plugins/cache').glob('**/agents/*.yaml'))
    paths.update((home/'.agents/skills').glob('*/agents/*.yaml'))
    counts=Counter()
    seen={}
    with (dst/'inventory.tsv').open('w') as out:
        writer=csv.writer(out,delimiter='\t',lineterminator='\n')
        writer.writerow(['path','category','bytes','identity','sameIdentityAs','activity','historicalReference'])
        for p in sorted(paths):
            if (not p.is_file() or p.is_symlink() or p.suffix in {'.pem','.key','.sqlite','.db'} or
                '.fixture-credentials' in p.parts or p.name.startswith('.env')):continue
            name=str(p).replace(str(home)+'/','~/')
            cat=('skill' if p.name=='SKILL.md' else 'instructions' if p.name=='AGENTS.md' else
                 'agent' if ('/agents/' in name or name.endswith('.agent.md') or p.name=='agent_registry.py') else
                 'provider' if name.startswith(('~/','.github/','.vscode/','.codex/')) else
                 'schema' if 'schema' in name.lower() else
                 'orchestration' if re.search('orchestrat|vn30_goal|vn30_lifecycle',name) else
                 'CLI/script' if name.startswith(('scripts/','tools/','skills/','api/')) and p.suffix in stack.CODE else
                 'native' if p.suffix in stack.CODE else 'reference' if p.suffix=='.md' else 'artifact')
            key='git:'+git[name] if name in git else ''
            if cat in ('skill','instructions') or name.startswith('~/'):
                key='sha256:'+hashlib.sha256(p.read_bytes()).hexdigest()
            old=prior.get(name,{})
            state=old.get('active','UNKNOWN') if old else 'UNVERIFIED'
            writer.writerow([name,cat,p.stat().st_size,key,seen.get(key,''),state,old.get('historicalReplay','')])
            counts[cat]+=1
            seen.setdefault(key or name,name)
    print(counts,'extra copies',sum(counts.values())-len(seen))

if __name__=='__main__':
    main(Path(sys.argv[1]))
