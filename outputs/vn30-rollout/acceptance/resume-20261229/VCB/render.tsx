import {renderToStaticMarkup} from 'react-dom/server'
import {EffectiveReviewView} from './src/ui/company-assessment'
import card from './effective-preview.json'
import assert from 'node:assert/strict'
const html=renderToStaticMarkup(EffectiveReviewView({candidate:{effectiveSnapshot:card} as any}))
for (const k of ['No confirmed score','Research only · 42/100','Direct provisional','Inherited provisional','MATERIAL_REVIEW_PENDING','2026-03-27'])assert(html.includes(k),k)
assert.equal(html.split('No direct score').length-1,2)
console.log('Isolated render PASS')
