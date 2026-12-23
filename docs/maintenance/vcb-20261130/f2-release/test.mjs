// Synthetic authority only in disposable test root. No DB, dispatch or live registry.
import {DatabaseSync} from 'node:sqlite'
import assert from 'node:assert/strict'
import {mkdtempSync,readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,dirname} from 'node:path'
import {pathToFileURL} from 'node:url'
const repo=process.cwd(),stage=process.argv[2]
assert(stage&&stage!==repo)
const load=path=>import(pathToFileURL(join(stage,'src/infrastructure',path+'.ts')))
const {VersionStandingAuthority}=await load('source-admission/versioned-authority')
const {GovernedBankAdmissions,bankVersionApprovalHash,BANK_ADMISSION_RUNTIME}=await load('source-admission/current-bank-admission')
const {sha}=await load('source-admission/registry')
const {snapshotHash:hash}=await load('fundamentals/snapshot-hash')
const read=p=>JSON.parse(readFileSync(p))
const root=mkdtempSync(join(tmpdir(),'f2-case-')),dir='docs/maintenance/vcb-20261130/',u='docs/fundamental-data-engine/standing-authority-version/2026-11-12/'
function put(path,data){
 const b=typeof data==='string'||Buffer.isBuffer(data)?data:JSON.stringify(data)
 mkdirSync(dirname(join(root,path)),{recursive:true})
 writeFileSync(join(root,path),b)
 return {path,sha256:sha(b)}
}
const pin=path=>({path,sha256:sha(readFileSync(path))})
const now='2026-12-28T00:00:00.000Z'
const ctx=s=>({ticker:s.ticker,securityId:s.securityId,economicCutoff:s.referenceDate,knownAt:now,purpose:'CURRENT_FORMAL_VALUATION'})
const clock={now:()=>now}
for(const path of ['docs/fundamental-data-engine/acb-scoring-readiness/2026-11-19/bank-admission/BANK_VERSION_APPROVED.json','docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BANK_VERSION_APPROVED.json']){
 const s=read(path).subject
 try{
 const service=new GovernedBankAdmissions(null,repo,()=>pin(path),clock)
 const a=service.plan(ctx(s))
 console.log('mirror',s.ticker,a.plan.facts.length,hash(a.plan))
 assert.equal(hash(a.plan),s.ticker==='ACB'?'1a6d5d1e198217a95c6f5484ee98c2b92b00fe487741b240de00742495f79585':'065418440f8f4bdda4cc7f8798b45d251459257b3c8c456b2b56ac748e8c50ce')
 }catch(e){throw e}
}
const prep=read(dir+'MACOS_BANK_PREPARATION.json')
const code=[...BANK_ADMISSION_RUNTIME,'src/infrastructure/source-admission/versioned-authority.ts','src/domain/fundamentals/d2-availability.ts','src/domain/fundamentals/d2-policy-candidate-v1.json'].map(p=>put(p,readFileSync(p.startsWith('src/')?join(stage,p):p)))
for(const p of [prep.standingPolicy,read(prep.standingPolicy.path).source,prep.subject.universe.profile])put(p.path,readFileSync(p.path))
const initial=read(u+'VERSIONED_SOURCE_REGISTRY.json')
for(const p of initial.authorities.find(x=>x.domain==='F2').code)assert.equal(sha(readFileSync(p.path)),p.sha256,p.path)
const fixture=read(dir+'f2-issuer-isolated/CATALOG.json')
for(const d of fixture.documents)put(d.path,readFileSync(d.path))
function run(edit=()=>{},db=null,switchAt=Infinity){
 const catalog=structuredClone(fixture),s=catalog.subject
 catalog.status='APPROVED'
 const receipts=read(dir+'f2-issuer-isolated/CAPTURES.json').map(r=>({...r,status:'CAPTURED',redirects:[],finalUrl:r.url}))
 const reg=structuredClone(initial),a=reg.authorities.find(x=>x.domain==='F2')
 a.code=code;a.version='TEST-ONLY'
 const schedule={contract:'f2-issuer-schedule-v1',status:'APPROVED',authorityHash:hash({...a,issuerSchedule:null}),entries:[]}
 for(const [i,d] of catalog.documents.entries()){
  const uuid=receipts[i].documentId
  const proof={status:'VERIFIED',documentHash:d.sha256,documentId:uuid,ticker:s.ticker,securityId:s.securityId,periodEnd:d.end,role:d.role,
    kind:'ISSUER_DISCLOSURE',conflict:false,capture:put('synthetic-'+i,'TEST ONLY '+uuid),locator:'test',capturedAt:'2026-12-23T08:00:00Z',
    verifiedAt:'2026-12-24T00:00:00Z',precision:'DATE_ONLY',publishedAt:null,publicationDate:'2026-11-29',timezone:'Asia/Ho_Chi_Minh'}
  const entry={subject:structuredClone(s),role:d.role,end:d.end,revisionStatus:'RESOLVED',documentHash:d.sha256,uuid,pointer:d.receiptPointer,origin:new URL(d.url).origin,url:d.url}
  if(!i)edit({entry,proof,receipt:receipts[i],doc:d,catalog})
  entry.publication=put('proof'+i,proof)
  schedule.entries.push(entry)
 }
 const rp=put('test-receipts',receipts)
 for(const d of catalog.documents){d.receiptPath=rp.path;d.receiptHash=rp.sha256}
 const cp=put('test-catalog',catalog)
 for(const x of schedule.entries){x.receipt=rp;x.catalog=cp}
 a.issuerSchedule=put('test-schedule',schedule)
 reg.ownerDecision=put('test-only',readFileSync(initial.ownerDecision.path,'utf8')+'\nTEST ONLY\nApprove F2 issuer schedule '+a.issuerSchedule.sha256+' for '+a.id+' '+a.version)
 const registry=put('test-registry',reg)
 let calls=0;const authority=new VersionStandingAuthority(root,()=>++calls>=switchAt?null:registry,{catalogs:{pdfReceipts:[rp]},marketReferences:{}})
 const v={contract:'standing-bank-financial-admission-version-v1',id:'fixture-only',status:'APPROVED',outstandingPermissions:false,policyVersion:prep.policyVersion,subject:s,code,standingPolicy:prep.standingPolicy,catalog:cp,issuerRegistry:registry,recordedAt:'2026-12-25T00:00:00.000Z'}
 v.ownerSource=put('fixture-only','TEST ONLY\nApprove exact BANK admission version '+bankVersionApprovalHash(v)+' for '+s.ticker+' at '+s.referenceDate)
 const vp=put('fixture-version',v)
 const service=new GovernedBankAdmissions(db,root,()=>vp,clock,authority);return db?{service,context:ctx(s)}:service.plan(ctx(s)).plan
}
const result=run()
assert.equal(result.facts.length,10)
assert.equal(result.facts[0].retainedProvenance.disclosure.boundary,'2026-11-29T17:00:00.000Z')
console.log('PASS isolated issuer plan',result.facts.length)
const cases=[
 [({entry})=>entry.origin='https://unqualified.example',/ISSUER_ORIGIN/],
 [({receipt})=>receipt.securityId='other',/ISSUER_RECEIPT/],
 [({receipt})=>receipt.ticker='OTHER',/ISSUER_RECEIPT/],
 [({doc})=>doc.path='missing.pdf',/ENOENT/],
 [({doc,catalog})=>doc.path=catalog.documents[1].path,/SOURCE_HASH_MISMATCH/],
 [({catalog})=>catalog.facts[0].scope='STANDALONE',/BANK_STATEMENT/],
 [({catalog})=>catalog.facts[0].end='2026-06-30',/BANK_CELL/],
 [({entry})=>entry.revisionStatus='CONFLICT',/ISSUER_CATALOG/],
 [({proof})=>delete proof.publicationDate,/ISSUER_PRECISION/],
 [({proof})=>proof.publicationDate='2026-11-30',/ISSUER_PUBLICATION_WINDOW/],
 [({proof})=>proof.publicationDate='2026-12-01',/ISSUER_PUBLICATION_WINDOW/],
 [({proof})=>Object.assign(proof,{precision:'TIMESTAMP',publicationDate:null,publishedAt:'2026-11-02T00:00:00Z',capturedAt:'2026-11-01T00:00:00Z'}),/ISSUER_PUBLICATION_AFTER_CAPTURE/],
 [({proof})=>proof.conflict=true,/ISSUER_PUBLICATION_IDENTITY/],
 [({receipt})=>receipt.redirects=['https://other.example'],/ISSUER_DIRECT/]]
for(const [edit,reason] of cases)assert.throws(()=>run(edit),reason)
console.log('PASS negatives',cases.length)
assert.throws(()=>run(undefined,null,2),/ISSUER_REGISTRY_NOT_ACTIVE/)
assert.equal(run(undefined,null,3).facts.length,10)
const sql=new DatabaseSync(':memory:')
sql.exec(readFileSync('prisma/proposals/current-financial-dataset-v1.sql','utf8'))
sql.exec('create table source_admission_event(id text,kind text,target_id text)')
const db={$queryRawUnsafe:(q,...args)=>sql.prepare(q).all(...args),$executeRawUnsafe:(q,...args)=>sql.prepare(q).run(...args),
 async $transaction(fn){sql.exec('begin');try{const x=await fn(this);sql.exec('commit');return x}catch(e){sql.exec('rollback');throw e}}}
const {service,context}=run(undefined,db)
const r=await service.ingest(context)
assert(!r.duplicate)
assert((await service.ingest(context)).duplicate)
const consumed=await service.consume(r.id,context)
assert.equal(consumed.facts.length,10)
const proof=consumed.facts[0].retainedProvenance.disclosure
for(const k of ['registry','publication','capture','receipt','catalog','schedule']){
 sql.prepare('insert into source_admission_event values(?,?,?)').run(k,'REVOCATION',proof[k].sha256)
 await assert.rejects(service.ingest(context),/FINANCIAL_ADMISSION_REVOKED/)
 await assert.rejects(service.consume(r.id,context),/FINANCIAL_ADMISSION_REVOKED/)
 sql.exec('delete from source_admission_event')
}
sql.close()
console.log('PASS registry switch, isolated SQLite ingest/duplicate/readback, 6 revocations at both gates')
