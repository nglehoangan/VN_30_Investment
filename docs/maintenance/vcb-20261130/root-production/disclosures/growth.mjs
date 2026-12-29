import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {pairedGrowth,scoreGrowth} from '../../../../../src/domain/current-scoring/gq-research.ts'
import {fileURLToPath} from 'node:url'
const dir=fileURLToPath(new URL('.',import.meta.url))
const k=process.argv[2]
assert(process.argv.length===3 && ['BID','MCH'].includes(k))
const read=f=>JSON.parse(readFileSync(f))
const w=read(dir+'../annual-research/'+k+'.json'),idx=read(dir+k+'.reviewed.json')
const series=w.providerComparison,raw=readFileSync(series.path)
assert.equal(createHash('sha256').update(raw).digest('hex'),series.sha256)
assert.equal(idx.subject.ticker,k)
const bank=w.sector==='BANK'
const annual=[2022,2023,2024,2025].map(year=>{
 const variants=JSON.parse(raw).reports['bao-cao-tom-tat'].periods[year].variants
 assert(variants.length===1 && !variants[0].modeMismatch && variants[0].providerContent==='Đã kiểm toán')
 const get=num=>{const row=variants[0].groups[0].rows.filter(r=>r.code==='KQKD_'+num);assert.equal(row.length,1);assert(+row[0].value>0);return +row[0].value}
 return {year,variant:variants[0].id,earnings:get(13),eps:get(15),ratio:bank?get(11)/get(10):get(4)/get(2)}
})
const growth=key=>pairedGrowth(annual.slice(1).map((r,i)=>[r[key],annual[i][key]]))
const earnings=growth('earnings'),eps=growth('eps')
const note=rationale=>({refs:[series.path],rationale})
const caution=bank?'Provision expense absorbed '+(100*annual[3].ratio).toFixed(2)+'% of pre-provision income. Reported profit growth exceeds EPS growth. Credit cycle and capital changes need reconciliation.':'Reported EPS fell substantially faster than profit in FY25. The share denominator needs an action bridge. Gross margin also fell compared with FY24.'
const evidence={trend:note('Reported 3-year profit CAGR '+earnings.cagr),per_share:note('Unadjusted series CAGR '+eps.cagr),base_effects:note(caution)}
const a={id:'GQ-HIST',normalization:bank?'BANK':'NONFINANCIAL',scopeAligned:false,direct:{proposal:null,evidence,detailGap:'NORMALIZED_SCOPE_AND_PER_SHARE_BRIDGE_UNAVAILABLE',knownAdverse:!bank},profile:{proposal:null,evidence,reason:'No verified attribution of denominator or perimeter changes'},counter:[{...note(caution),disposition:'UNRESOLVED_NON_INVALIDATING',effectOnBand:'Unadjusted EPS does not distinguish new issuance from proportional actions'}],limitations:['Provider series only. No T1 availability assumption or accepted predecessor.'],assumptions:[]}
const result=scoreGrowth(a,w.sector,ref=>ref===series.path && idx.verifiedPostingEvents.some(e=>e.sha256===series.sha256 && e.qualified && e.availableBy<=idx.annualEventPlan.checkpoints[0].date))
writeFileSync(dir+k+'.growth.json',JSON.stringify({annual,earnings,eps,ratio:bank?'credit provisions / pre-provision profit':'gross margin',source:series.sha256,result},null,2)+'\n')
console.log(k,earnings.cagr,eps.cagr,annual.slice(-2).map(a=>a.ratio),result.points,result.gaps)
