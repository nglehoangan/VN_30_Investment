import { resolve } from "node:path";
import { createRequire } from "node:module";
import { realpathSync, readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const here = process.cwd();
const vite = createRequire(realpathSync(resolve("node_modules/vitest/package.json"))).resolve("vite/package.json");
const { createJiti } = await import(pathToFileURL(createRequire(vite).resolve("jiti")));
const jiti = createJiti(import.meta.url, { fsCache: false, alias: {
  "@": resolve(here, "src"),
  "server-only": resolve(here,"node_modules/next/dist/compiled/server-only/empty.js"),
} });
const { GET } = await jiti.import(resolve(here,"app/api/company-assessment/[ticker]/route.ts"));
const sandbox=process.argv[2];
const input=JSON.parse(readFileSync(process.argv[3],"utf8"));
process.chdir(sandbox);
process.env.DATABASE_URL="file:"+input.database;
const response=await GET(new Request("http://localhost/api/company-assessment/TST"),{
  params: Promise.resolve({ticker:"TST"})
});
const body=await response.json();
if(response.status!==200||response.headers.get("cache-control")!=="no-store"||
   body.card.companyAssessmentScore!==38||body.card.coverage.effective.weight!==100||
   body.card.rubrics.find(r=>r.id==="VAL-RET").effectivePoints!==0||
   body.card.reviewMode!=="ISOLATED_FR_COMPANY_ASSESSMENT_FIXTURE"){
  throw new Error("ISOLATED_FR_APP_READBACK_MISMATCH");
}
console.log(JSON.stringify({status:response.status, cacheControl:response.headers.get("cache-control"),body}));
