import {pairedGrowth,scoreGrowth} from '../../../../../src/domain/current-scoring/gq-research.ts'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const k=process.argv[2]
assert(process.argv.length===3 && /^[A-Z]{3}$/.test(k))
const path='data/manual-extracted-api/'+k+'.json'
const periods=JSON.parse(readFileSync(path)).reports['bao-cao-tom-tat'].periods
const annual=[]
for(const year of [2022,2023,2024,2025]){
 const vs=periods[year]?.variants
 if(vs?.length!==1 || vs[0].modeMismatch || vs[0].providerContent!=='Đã kiểm toán')continue
 const get=n=>{const rows=vs[0].groups[0].rows.filter(r=>r.code==='KQKD_'+n);return rows.length===1?rows[0].value:null}
 const broker=["SSI","TCX"].includes(k);if(broker){const labels=vs[0].groups[0].rows;assert([10,11,12].every((n,i)=>[/sau thuế/i,/cổ đông/i,/cổ phiếu/i][i].test(labels.find(r=>r.code==="KQKD_"+n)?.label)));} 
 annual.push({year,variant:vs[0].id,profit:get(broker?10:13),parent:get(broker?11:14),eps:get(broker?12:15)})
}
const growth=f=>annual.length===4?pairedGrowth(annual.slice(1).map((r,i)=>[Number(r[f]),Number(annual[i][f])])):null
const profit=growth('profit'),parent=growth('parent'),eps=growth('eps')
const note=rationale=>({refs:[path],rationale})
const evidence={trend:note(JSON.stringify({profit,parent})),per_share:note(JSON.stringify({eps})),base_effects:note('Reported only. Perimeter and denominator changes unresolved')}
const result= ['GAS','MSN','SAB','VJC'].includes(k)?scoreGrowth({id:'GQ-HIST',normalization:'NONFINANCIAL',scopeAligned:false,direct:{proposal:null,evidence,detailGap:'NORMALIZED_SCOPE_AND_PER_SHARE_BRIDGE_UNAVAILABLE'},profile:{proposal:null,evidence,reason:'API series lacks T1 vintage'},counter:[{...note('EPS denominator unresolved'),disposition:'UNRESOLVED_NON_INVALIDATING',effectOnBand:'Cannot separate issuance from proportional changes'}],limitations:['Unbound API vintage'],assumptions:[]},JSON.parse(readFileSync(new URL('../annual-research/'+k+'.json',import.meta.url))).sector,ref=>false):null
console.log(JSON.stringify({annual,profit,parent,eps,result}))
