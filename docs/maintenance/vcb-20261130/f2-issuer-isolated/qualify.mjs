// Run at repository root with node --import tsx. Offline candidate only.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {sourceBytes,sha} from '../../../../src/infrastructure/source-admission/registry.ts'
import {VersionStandingAuthority} from '../../../../src/infrastructure/source-admission/versioned-authority.ts'
import {d2ConservativeBoundary,D2_POLICY_CANDIDATE} from '../../../../src/domain/fundamentals/d2-availability.ts'
const root=process.cwd(),base='docs/maintenance/vcb-20261130/',dir=base+'f2-issuer-isolated/'
const pin=path=>({path,sha256:sha(readFileSync(path))}),bytes=p=>sourceBytes(root,p),read=p=>JSON.parse(bytes(p))
function save(name,value){
 const path=dir+name+'.json',s=JSON.stringify(value,null,2)+'\n'
 if(existsSync(path))assert.equal(readFileSync(path,'utf8'),s,'Preserve prior snapshot')
 else writeFileSync(path,s,{flag:'wx'})
 return pin(path)
}
const comparison={path:base+'ISSUER_SOURCE_COMPARISON.json',sha256:'952515880f3ec8372acec743550ab9536e9b601c55ab07454e3e0f300a5f5013'}
const c=read(comparison),prep=read(c.prep),subject=c.subject
assert.deepEqual(subject,prep.subject)
assert.equal(subject.securityId,'32002fe9-b6cd-4760-91ba-8b7a59d4758e')
assert.equal(subject.referenceDate,'2026-11-30')
const u='docs/fundamental-data-engine/standing-authority-version/2026-11-12/'
const registry=pin(u+'VERSIONED_SOURCE_REGISTRY.json'),inputs=pin(u+'TRUSTED_SOURCE_INPUTS.json')
const active=new VersionStandingAuthority(root,()=>registry,read(inputs))
const origins=['https://vietcombank.com.vn','https://www.vietcombank.com.vn']
function allowed(url){
 const x=new URL(url)
 return origins.includes(x.origin)&&!x.username&&!x.password&&!x.hash&&x.pathname.startsWith('/-/media/Project/VCB-Sites/VCB/Nha-Dau-tu/Files/BC-dinh-ky/')&&!/%(2f|5c)/i.test(x.pathname)
}
function check(d,index){
 const original=c.documents[index]
 assert.equal(d.issuer,subject.ticker)
 assert(allowed(d.sourceUrl)&&allowed(d.listedUrl))
 const a=read(d.acquisition),l=read(d.listing)
 const hits=l.SectionResults.flatMap(s=>s.Results).filter(x=>x.Id===d.issuerListingId)
 assert.equal(hits.length,1)
 assert.equal('https://www.vietcombank.com.vn'+hits[0].Html.match(/href="([^"]+)"/)[1],d.listedUrl)
 assert.equal(a.url,d.sourceUrl)
 assert.equal(a.response,'200 '+a.url+' application/pdf')
 assert.equal(a.received,d.received)
 assert.equal(a.sha256,d.file.sha256)
 assert.equal(bytes(d.file).length,a.size)
 assert.equal(bytes(d.file).subarray(0,5).toString(),'%PDF-')
 assert.equal(a.headers.filter(h=>h.startsWith('HTTP/')).length,1)
 if(d.listedUrl!==d.sourceUrl){
  const q=read(c.listedQ3Receipt)
  assert.equal(q.url,d.listedUrl)
  assert.equal(q.sha256,a.sha256)
  assert.equal(q.response,'200 '+q.url+' application/pdf')
 }
 const m=prep.documents[index]
 assert.equal(d.end,m.end);assert.equal(d.role,m.role)
 assert.equal(d.end<=subject.referenceDate,true)
 assert.equal(d.cells.length,m.cells.length)
 for(const cell of d.cells){
  const match=m.cells.find(x=>x.concept===cell.concept)
  for(const key of ['start','end','unit','scope','native','locator','framework'])assert.equal(cell[key],match[key])
  assert(cell.page>0&&cell.page===original.cells.find(x=>x.concept===cell.concept).page)
 }
 assert.equal(bytes(d.file).equals(bytes(d.mirror)),d.identical)
 return {ticker:d.issuer,securityId:subject.securityId,sourceRole:'ISSUER_DISCLOSURE',documentId:d.issuerListingId,
 url:a.url,sourceUrl:a.url,sha256:a.sha256,httpStatus:200,retrievedAt:a.received,listing:d.listing,query:d.listingQuery,
 acquisition:d.acquisition,listedUrl:d.listedUrl,listingObservedAt:bytes(d.listingQuery).toString().trim().split('\n')[1],
 status:'ISOLATED_CAPTURE_ONLY'}
}
const receipts=save('CAPTURES',c.documents.map(check))
const bindings=read(inputs)
bindings.catalogs.pdfReceipts=[receipts]
const trial=new VersionStandingAuthority(root,()=>registry,bindings)
const docs=[],facts=[],checks=[]
for(const [n,d] of c.documents.entries()){
 const req={domain:'F2',knownAt:new Date(read(receipts)[n].listingObservedAt).toISOString(),bytes:bytes(d.file),url:d.sourceUrl,claimedHash:d.file.sha256}
 const classify=service=>{try{const {classification,reason}=service.classifyEvidence(req);return {classification,reason}}catch(e){return {error:e.message}}}
 const current=classify(active),isolated=classify(trial)
 console.log(d.role,current,isolated)
 assert.equal(isolated.classification,'VERIFIED_NEW_SOURCE_PENDING_AUTHORITY')
 assert.notEqual(current.classification,'APPROVED_STANDING_SOURCE')
 const id='VCB:'+d.issuerListingId+':'+d.file.sha256
 docs.push({...d.file,id,role:d.role,end:d.end,url:d.sourceUrl,sourceRole:'ISSUER_DISCLOSURE',originalRetrievedAt:d.received,
 receiptPath:receipts.path,receiptHash:receipts.sha256,receiptPointer:'/'+n,publication:'UNVERIFIED',historicalEligible:false})
 for(const {mirrorPage,ocrLine,mappingRef,...cell} of d.cells)facts.push({...cell,doc:id})
 checks.push({current,isolated,documentId:d.issuerListingId,lateAcquisition:Date.parse(d.received)>=Date.parse(d2ConservativeBoundary(subject.referenceDate))})
}
const catalog=save('CATALOG',{contract:'bank-admission-review-catalog-v1',status:'ISOLATED_UNAPPROVED',subject,documents:docs,facts})
const financial=prep.requirements.map(({vintageRole,...r})=>{
 const doc=docs.find(x=>x.role===vintageRole)
 assert(doc&&doc.end===r.end)
 return {...r,vintage:doc.role+':'+doc.id}
})
assert.equal(new Set(financial.map(x=>x.itemId)).size,10)
assert.equal(new Set(facts.map(x=>x.concept)).size,9)
const requirements=save('REQUIREMENTS',{contract:'current-bank-dataset-requirements-v1',status:'ISOLATED_UNAPPROVED',ticker:subject.ticker,securityId:subject.securityId,cutoff:subject.referenceDate,financial})
const negatives=[]
for(const change of [{issuer:'ACB'},{sourceUrl:c.documents[0].sourceUrl.replace('.vn/','.vn.example/')},{end:'2026-06-30'},{issuerListingId:c.documents[1].issuerListingId},{received:'2026-11-01T00:00:00Z'},{file:c.documents[1].file},{cells:c.documents[0].cells.map(x=>({...x,scope:'STANDALONE'}))}]){
 assert.throws(()=>check({...c.documents[0],...change},0),assert.AssertionError)
 negatives.push(Object.keys(change)[0])
}
assert.equal(d2ConservativeBoundary('2026-11-29'),'2026-11-29T17:00:00.000Z')
assert.equal(d2ConservativeBoundary('2026-11-30'),'2026-11-30T17:00:00.000Z')
assert(checks.every(x=>x.lateAcquisition))
assert.equal(D2_POLICY_CANDIDATE.productionActivationApproved,false)
// A comparison match is not a revision decision. Never select a newer hash implicitly.
function conflict(a,b){
 return a.role===b.role&&a.end===b.end&&a.sha256!==b.sha256
}
assert(conflict(docs[0],{...docs[0],...c.documents[0].mirror}))
assert(!conflict(docs[1],{...docs[1],...c.documents[1].mirror}))
assert(!conflict(docs[0],docs[1]))
assert(docs.every(d=>d.publication==='UNVERIFIED'&&!d.historicalEligible))
const contracts=['src/domain/fundamentals/standing-source-policy.ts','src/domain/fundamentals/source-authority.ts','src/domain/fundamentals/d2-availability.ts','src/domain/fundamentals/d2-policy-candidate-v1.json',...['current-bank-admission','current-bank-dataset','current-bank-scoring','current-financial','versioned-authority','registry'].map(x=>'src/infrastructure/source-admission/'+x+'.ts')].map(pin)
console.log(save('RESULT',{comparison,registry,inputs,receipts,catalog,requirements,contracts,checks,negatives,approvalEligible:false,admission:false,production:false}))
