// Analyst workpapers only. The project selector owns all route and band validation.
import {scoreGrowth, pairedGrowth, profiles} from '../../../../../src/domain/current-scoring/gq-research.ts'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const {event, paper, sector, pages} = JSON.parse(readFileSync(0))
const refs = pages.map(i=>event.sha256+'#page='+i)
let a = paper.analyst
if (!a) {
  const {points, parent, eps, higher, lower, scope, basis, finding} = paper
  const note = rationale=>({refs,rationale})
  const change = pair => (100*pairedGrowth([pair.map(Number)]).cumulative).toFixed(2)+'%'
  const evidence = {
    trend:note('FY25 parent earnings change '+change(parent)),
    per_share:note('Basic EPS change '+change(eps)+' using FY25 comparative columns.'),
    acquisitions:note(scope), base_effects:note(basis),
    [paper.topic]:note(finding)
  }
  a = {id:'GQ-HIST', normalization:'NONFINANCIAL',scopeAligned:true,
    direct:{proposal:null,evidence,knownAdverse:false,detailGap:'NORMALIZED_ORGANIC_AND_PER_SHARE_BRIDGE_UNAVAILABLE'},
    profile:{proposal:{points,band:profiles['GQ-HIST'][points],rationale:finding,higher,lower},evidence},
    counter:[{...note(paper.counter),disposition:'BOUNDED_LIMITATION',effectOnBand:paper.effect}],
    limitations:['One paired audited interval, organic bridge incomplete. Retained OCR requires visual confirmation.'],
    assumptions:['Use FY25 consolidated comparatives including disclosed EPS restatements. No organic attribution.']}
}
console.log(JSON.stringify(scoreGrowth(a,sector,r=>refs.includes(r))))
