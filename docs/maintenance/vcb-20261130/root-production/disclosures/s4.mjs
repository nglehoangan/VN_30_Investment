import {readFileSync as raw,writeFileSync,mkdtempSync,mkdirSync} from 'node:fs'
import {dirname,join,resolve} from 'node:path'
import {tmpdir} from 'node:os'
import assert from 'node:assert/strict'
const load=async p=>await import(resolve('src/infrastructure/source-admission/'+p+'.ts'))
const {VersionStandingAuthority}=await load('versioned-authority')
const {GovernedBankAdmissions,bankVersionApprovalHash,BANK_ADMISSION_RUNTIME}=await load('current-bank-admission')
const {sha}=await load('registry')
const {currentReceiptTime}=await load('current-financial')
const root=process.cwd(),out='docs/maintenance/vcb-20261130/root-production/',read=p=>JSON.parse(raw(p))
const vp={path:out+'VCB_BANK_VERSION_APPROVED.json',sha256:'a5c51c15d8f1cc8c4a3594c74101b00ecb81b46ed075aaed066134fa4e6396c2'}
const v=read(vp.path),s=v.subject,requirements=v.binding.requirements,proof=read(out+'VCB_S4_REPLAY.json')
assert.equal(bankVersionApprovalHash(v),'7c3c1a7b8c1fc67284044822fe9f441dff9505111817d14a9d740092ff7d0d18')
for(const [p,h] of Object.entries(proof.pins))assert.equal(sha(raw(p)),h)
const time=new Date().toISOString()
import {DatabaseSync} from 'node:sqlite'
const sql=new DatabaseSync(':memory:')
sql.exec(raw('prisma/proposals/current-financial-dataset-v1.sql','utf8'))
sql.exec('create table source_admission_event(id text,kind text,target_id text)')
const db={$queryRawUnsafe:(q,...args)=>sql.prepare(q).all(...args),$executeRawUnsafe:(q,...args)=>sql.prepare(q).run(...args),
 async $transaction(fn){sql.exec('begin');try{const x=await fn(this);sql.exec('commit');return x}catch(e){sql.exec('rollback');throw e}}}
const service=new GovernedBankAdmissions(db,root,()=>vp,{now:()=>time})
const ctx={ticker:s.ticker,securityId:s.securityId,economicCutoff:s.referenceDate,knownAt:time,purpose:'CURRENT_FORMAL_VALUATION'}
const r=await service.ingest(ctx)
assert(!r.duplicate);assert((await service.ingest(ctx)).duplicate)
const consumed=await service.consume(r.id,ctx)
assert.equal(consumed.facts.length,10)
const {CurrentBankFinancialDatasets}=await load('current-bank-dataset')
const ds=new CurrentBankFinancialDatasets(db,root,service,{requirements,market:async()=>proof.price,shares:async()=>proof.shares})
const bound=await ds.bind(r.id,ctx)
assert((await ds.bind(r.id,ctx)).duplicate)
const replay=await ds.consume(bound.id,ctx)
assert.equal(replay.datasetHash,bound.datasetHash)
sql.close()
writeFileSync(out+'VCB_S4_ISOLATED.json',JSON.stringify({isolated:true,liveRevocationChecked:false,operationalAuthority:false,marketAndShares:'RETAINED_RESEARCH_ONLY',readbackMatched:true,duplicateVerified:true,...bound},null,2)+'\n',{flag:'wx'})
console.log(bound.id)
