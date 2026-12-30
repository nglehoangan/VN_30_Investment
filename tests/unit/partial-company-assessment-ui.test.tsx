import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, it, vi } from "vitest";
import { PartialCompanyAssessmentView, type PartialCompanyPublication } from "@/ui/partial-company-assessment";

const { load } = vi.hoisted(() => ({ load: vi.fn() }));
vi.mock("../../app/server/company-assessment", () => ({ loadCompanyAssessment: load }));
import { GET } from "../../app/api/company-assessment/[ticker]/route";

const draft = JSON.parse(readFileSync(
  "docs/fundamental-data-engine/tcb-partial-company-assessment/2026-11-30/TCB_PARTIAL_CA01_DRAFT_CANDIDATE.json", "utf8"));
const fixture: PartialCompanyPublication = {
  card: { ...draft, id: "isolated-ui-fixture", contract: "formal-company-assessment-v1",
    status: "OFFICIAL_LIMITED", formalLifecycle: {}, reviewMode: "INDEPENDENT_FORMAL" },
  publication: { scorecardId: "isolated-ui-fixture", rankingEligible: false, investmentActionability: "BLOCKED" },
  publicationHash: "isolated-ui-fixture",
};

it("renders the assessed partial result and original N/R without a misleading total", () => {
  const html = renderToStaticMarkup(<PartialCompanyAssessmentView data={fixture} />);
  expect(html).toContain("<dt>Full score</dt><dd>Not Rated</dd>");
  expect(html).toContain("<dt>Assessed points</dt><dd>43/96</dd>");
  expect(html).toContain("<dt>Weighted coverage</dt><dd>96%</dd>");
  expect(html).toContain("<dt>Numeric rubrics</dt><dd>22/23</dd>");
  expect(html).toContain("<dt>Confirmed current</dt><dd>19 (38/85 points)</dd>");
  expect(html).toContain("<dt>Provisional</dt><dd>3 (5/11 points)</dd>");
  expect(html).toContain("RG-RISK — N/R");
  expect(html).toContain("<dt>Investment actionability</dt><dd>BLOCKED</dd>");
  expect(html).toContain("<td>0/8</td>");
  expect(html).not.toMatch(/null\/100|43\/100/);
  execFileSync("python3", ["-B", "-c", [
    "import json, sys",
    "from tools.scoring.partial_company_assessment import verify_public_readback",
    "fixture = json.load(sys.stdin)",
    "verify_public_readback(json.dumps(fixture['data']), fixture['html'], fixture['data'])",
  ].join("\n")], { input: JSON.stringify({ data: fixture, html }) });
});

it("serializes explicit nulls without coercing them", async () => {
  load.mockResolvedValueOnce(fixture);
  const response = await GET(new Request("http://localhost/api/company-assessment/TCB"),{params:Promise.resolve({ticker:"TCB"})});
  expect(response.status).toBe(200);
  expect(response.headers.get("cache-control")).toBe("no-store");
  expect(await response.json()).toEqual(fixture);
});

it("returns 404 when the governed reader supplies no authorized release", async () => {
  load.mockResolvedValueOnce(null);
  const response = await GET(new Request("http://localhost/api/company-assessment/TCB"),{params:Promise.resolve({ticker:"TCB"})});
  expect(response.status).toBe(404);
});
