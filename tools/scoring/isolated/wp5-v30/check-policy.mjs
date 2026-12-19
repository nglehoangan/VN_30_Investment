import assert from "node:assert/strict";
import { realpathSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const load = createRequire(realpathSync(resolve("node_modules/vitest/package.json")));
const vite = createRequire(load.resolve("vite/package.json"));
const { createJiti } = await import(pathToFileURL(vite.resolve("jiti")).href);
const jiti = createJiti(import.meta.url, {alias:{"@":resolve("src")},fsCache:false});
const {primaryPoints,mosPoints,qualifiedRelativeMultiple,forecastGaps,WP5_V3} =
  await jiti.import(new URL("./forecast-policy.ts",import.meta.url).pathname);
const {returnBand} = await jiti.import(resolve("src/domain/current-scoring/valuation-research.ts"));
let checks = 0;
const check = (a,b) => {assert.deepEqual(a,b); checks++;};
for (const [i,edge] of [.70,.80,.90,.97,1.03,1.15].entries()) {
  check(primaryPoints(edge-1e-8,1),i);
  check(primaryPoints(edge,1),i+1);
  check(primaryPoints(edge+1e-8,1),i+1);
}
for (const [edge,a,b] of [[.08,0,2],[.12,2,4],[.15,4,6],[.18,6,7],[.22,7,8]]) {
  check(returnBand(edge-1e-8).min,a);
  check(returnBand(edge).min,b);
  check(returnBand(edge+1e-8).min,b);
}
check(returnBand(-.05).min,0);
check([returnBand(.06).max,returnBand(.10).max,returnBand(.14).max],[1,3,5]);
for (const [price,points] of [[100,0],[100.01,0],[99.99,1],[90.01,1],[90,2],[89.99,2],[75.01,2],[75,3],[74.99,3]])
  check(mosPoints(100,price,true),points);
check(mosPoints(100,75,false),2);
const date = "2026-11-30";
const use = ref => ref === "BANK";
const peers = {type:"PEERS",issuerRisk:{market:"HOSE",business:"BANK",roe:.15,npl:.02,car:.12},
  anchors:[1,1.2,1.4].map((multiple,i)=>({id:String(i),available:"2026-10-30",observed:"2026-10-30",
    multiple,ref:"BANK",basisVerified:true,market:"HOSE",business:"BANK",roe:.15,npl:.02,car:.12}))};
check(qualifiedRelativeMultiple(peers,date,false,use),1.2);
check(qualifiedRelativeMultiple(peers,date,true,use),1);
check(qualifiedRelativeMultiple({...peers,anchors:[...peers.anchors.slice(0,2),{...peers.anchors[2],car:.3}]},date,false,use),null);
check(qualifiedRelativeMultiple({...peers,anchors:[...peers.anchors.slice(0,2),peers.anchors[0]]},date,false,use),null);
const parameter = {selected:1,conservative:.9,adverse:.8,population:"historical",normalization:"ratio",
  rationale:"scope",confidence:"LOW",kind:"FORECAST",trigger:"new report",anchors:[{ref:"BANK",availableOn:"2026-10-30"}]};
const basis = {version:WP5_V3,decision:"selected",upside:"why higher",downside:"why lower",parameters:{sample:parameter}};
check(forecastGaps(basis,["sample"],date,use),[]);
check(forecastGaps({...basis,parameters:{sample:{...parameter,anchors:[{ref:"BANK",availableOn:"2026-12-01"}]}}},
  ["sample"],date,use),["V3_UNSUPPORTED_FORECAST:sample"]);
// Retained qualified ordinary BANK anchors are regression comparators. Their
// published points and historical executable mappings are not recomputed.
for (const [price,value,ret,downside,points] of [
  [19600,16102,.0829,6596,[2,2,0]], [20350,20658,.067,5260,[4,0,0]],
]) check([primaryPoints(value,price),returnBand(ret).min,mosPoints(downside,price,false)],points);
const receipt=JSON.parse(readFileSync(process.argv[2]));
for (const [at,p] of Object.entries(receipt.nativePoints)) {
  for (const [rubric,points] of Object.entries(p)) {
    check(receipt.checkpoints[at].rows[rubric].native.status,"PROPOSED_ONLY");
    assert(points === null || points <= ({ "VAL-PRIMARY":6,"VAL-RET":6,"VAL-MOS":3 })[rubric]); checks++;
  }
}
check(receipt.trace.coverage.CONFIRMED_CURRENT.count,0);
check(receipt.trace.coverage.PROVISIONAL.count,0);
check(receipt.controls.zero_is_proposal.points,0);
check(receipt.controls.no_review.points,null);
console.log(JSON.stringify({checks,passed:checks}));
