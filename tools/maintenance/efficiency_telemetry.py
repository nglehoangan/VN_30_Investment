"""Project-only aggregate, no prompts, arguments or raw tool responses persisted."""
from collections import Counter
from pathlib import Path
import json, re, sys
from tools.maintenance.copilot_session_telemetry import parse_timestamp

FIELDS=('input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens')
def delta(peak, totals):
    change=Counter()
    for k in FIELDS:
        value=totals.get(k,0)
        change[k]=max(0,value-peak[k])
        peak[k]=max(peak[k],value)
    return change

def scan(files):
    counts,tools,reads,outputs=Counter(),Counter(),Counter(),Counter()
    validations=Counter();skill_paths=Counter()
    stages={}; sessions=set(); seen=set(); ticks=set()
    for f in files:
        with f.open('rb') as stream:
            meta=json.loads(next(stream))['payload']
            if Path(meta['cwd']).resolve()!=Path.cwd():continue
            sid=meta['id']
            if sid in sessions:continue
            sessions.add(sid)
            counts['subagentSessions']+=int(bool(meta.get('parent_thread_id')))
            peak=Counter();stage='unattributed';calls={};local=Counter()
            for line in stream:
                try:event=json.loads(line)
                except ValueError:
                    counts['malformed']+=1
                    continue
                p=event.get('payload') or {}
                if not isinstance(p,dict):continue
                typ=p.get('type')
                if event.get('type')=='event_msg' and typ=='token_count':
                    total=(p.get('info') or {}).get('total_token_usage')
                    if not total:continue
                    if total.get('input_tokens',0)<peak['input_tokens']:counts['nonMonotone']+=1
                    d=delta(peak,total)
                    if not d['input_tokens'] and not d['output_tokens']:
                        counts['repeatedTotals']+=1
                        continue
                    tick=(event.get('timestamp'),tuple(total.get(k) for k in FIELDS))
                    if tick in ticks:continue
                    ticks.add(tick)
                    counts.update(d)
                    counts['tokenUpdates']+=1
                    if parse_timestamp(tick[0]):counts['through']=max(counts.get('through',''),tick[0])
                    stages.setdefault(stage,Counter()).update(d)
                    stage='unattributed'
                if event.get('type')!='response_item':continue
                cid=p.get('call_id')
                if not cid or (cid,typ) in seen:continue
                seen.add((cid,typ))
                if typ in ('function_call','custom_tool_call'):
                    name=p.get('name','unknown')
                    calls[cid]=name;tools[name]+=1
                    args=p.get('arguments','')
                    if name=='exec':
                        cmd=p.get('input','')
                    elif name=='exec_command' and isinstance(args,str):
                        try:cmd=json.loads(args).get('cmd','')
                        except ValueError:continue
                    else:continue
                    match=re.search(r'--ticker[= ]+([A-Z0-9]{3})\b',cmd)
                    step=re.search(r'--target-stage[= ]+([a-z_]+)',cmd)
                    if match and step:stage=match[1]+'/'+step[1]
                    # Count mentions of specific test targets, not claimed successful runs.
                    for target in set(re.findall(r'(?:tests/unit/|tests\.unit\.)(test_[a-zA-Z0-9_]+)',cmd)):
                        validations[target]+=1
                    if re.search(r'\b(pytest|vitest|unittest|typecheck)\b',cmd):local[cmd]+=1
                    for path in set(re.findall(r'(?<![\w/.-])((?:skills|tools|docs|src|tests)/[\w./-]+\.(?:md|py|ts|json))\b',cmd)):
                        if re.search(r'\b(cat|sed|head|tail|rg|grep|less|wc)\b',cmd):
                            reads[path]+=1
                            if path.endswith('/SKILL.md'):skill_paths[path]+=1
                elif typ in ('function_call_output','custom_tool_call_output'):
                    output=p.get('output','')
                    n=len((output if isinstance(output,str) else json.dumps(output)).encode())
                    counts['outputBytes']+=n;counts['outputs']+=1
                    outputs[calls.get(cid,'unknown')]+=n
                    if n>16384:
                        counts['over16KiB']+=1;counts['over16KiBBytes']+=n
            counts['repeatedValidationCommands']+=sum(n-1 for n in local.values())
    counts['sessions']=len(sessions)
    counts['uncached']=counts['input_tokens']-counts['cached_input_tokens']
    counts['repeatReadReferences']=sum(n-1 for n in reads.values())
    counts['skillReadReferences']=sum(n for k,n in reads.items() if k.endswith('/SKILL.md'))
    counts['repeatValidationTargetMentions']=sum(n-1 for n in validations.values())
    counts['repeatSkillReferences']=sum(n-1 for n in skill_paths.values())
    counts['toolCalls']=sum(tools.values())
    return dict(counts=counts,tools=tools,outputBytesByTool=outputs,readReferences=reads.most_common(20),skillReferences=skill_paths,validationMentions=validations.most_common(10),
                lastExplicitCliBeforeUpdate=stages)

if __name__=='__main__':
    result=scan(sorted((Path.home()/'.codex/sessions').rglob('*.jsonl')))
    Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
    print(result['counts'])
