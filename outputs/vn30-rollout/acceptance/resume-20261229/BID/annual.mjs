import {scoreGrowth,pairedGrowth} from '../../../../../src/domain/current-scoring/gq-research.ts'
import {scoreFinancialHealth} from '../../../../../src/domain/current-scoring/fh-research.ts'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const e=JSON.parse(readFileSync('docs/maintenance/vcb-20261130/root-production/disclosures/BID.reviewed.json')).verifiedPostingEvents[0]
assert(e.id.startsWith('BID-')&&e.audited&&e.qualified&&e.availableBy==='2026-03-31'&&createHash('sha256').update(readFileSync(e.source)).digest('hex')===e.sha256)
const ref=i=>e.sha256+'#page='+i
const valid=x=>[9,10,12,42,53,56,58].map(ref).includes(x)
const n=(rationale,...pages)=>({rationale,refs:pages.map(ref)})
const ratios={parentROE:29904264/((173552902-5563943+144984194-5235108)/2),eps:pairedGrowth([[3774,3214]]),parent:pairedGrowth([[29904264,25212049]]),grossLoanDeposit:[2056082420/1953165486,2372955074/2222991628],provisionsToPPOP:[21040890/53117111,22998662/60786180],npl:[(3666965+5577478+19820172)/2056082420,(4473881+4677985+25824953)/2372955074],otherDelta:13125073-5024697,ppopDelta:60786180-53117111,recoveryDelta:14773450-8018025}
const evidence={trend:n('Parent earnings grew 18.61% versus restated FY24.',12),per_share:n('Basic EPS grew 17.42% despite a higher weighted share count.',12,58),base_effects:n('Net other gains rose more than PPOP. Recoveries explain most of that rise.',12,56),acquisitions:n('No acquisition contribution credited. Growth concentration identified in recoveries without assuming unchanged perimeter.',12,56),limited_quality:n('PPOP excluding net other fell by VND 431307 million. Credit recoveries are real income but recurrence at this scale is unproven.',12,56)}
const a={id:'GQ-HIST',normalization:'BANK',scopeAligned:true,direct:{proposal:null,evidence,detailGap:'NORMALIZED_SCOPE_AND_PER_SHARE_BRIDGE_UNAVAILABLE',knownAdverse:false},profile:{proposal:{points:2,band:'LIMITED_OR_LOW_QUALITY_GROWTH_PROFILE',rationale:evidence.limited_quality.rationale,higher:'Loss-category loans rose and growth depends on recovery uplift.',lower:'Positive NII and basic EPS growth contradict persistent weakness.'},evidence},counter:[{...n('Net interest income rose from 58002978 to 63295106 million VND. Loss-category loans also grew.',12,42),disposition:'BOUNDED_LIMITATION',effectOnBand:'Core expansion offsets some concern but cannot explain total earnings uplift alone.'}],limitations:['One audited paired interval. No assertion of recurring recovery rate or full M&A bridge.'],assumptions:['Use restated comparatives. Removing other income is sensitivity only.']}
const growth=scoreGrowth(a,'BANK',valid)
const topics={leverage_context:n('Equity 173552902 on assets 3330825720 million VND',9,10),asset_quality:n('Group 5 rose from 19820172 to 25824953 million VND',42),funding:n('Gross customer loans above customer deposits. Other institutions provided 417965201 million VND.',9,10)}
const fh=['FH-BS','FH-LIQ','FH-STRESS'].map(id=>scoreFinancialHealth({id,method:'BANK',topics,materialFunding:true,capitalConclusionEstablished:false,proposed:null,counter:{...n('No prudential capital or timed liquidity conclusion from balance sheet alone.',9,10),resolved:false}},'BANK',valid))
console.log(JSON.stringify({e,ratios,a,growth,fh},null,2))
