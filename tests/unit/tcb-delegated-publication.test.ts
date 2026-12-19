import { expect, it, vi } from "vitest";

const { load } = vi.hoisted(() => ({ load: vi.fn() }));
vi.mock("../../app/server/tcb-delegated-publication", () => ({ loadTcbDelegatedPublication: load }));
import { GET } from "../../app/api/company-assessment/tcb-delegated/route";

it("keeps unactivated delegated releases unavailable", async () => {
  load.mockResolvedValueOnce(null);
  expect((await GET()).status).toBe(404);
});

it("serializes explicit null with the exact delegated partial coverage", async () => {
  const release = { card: { companyAssessmentScore: null, assessedPoints: 43, assessedWeight: 96 },
    publication: { rankingEligible: false, investmentActionability: "BLOCKED" } };
  load.mockResolvedValueOnce(release);
  const response = await GET();
  expect(response.headers.get("cache-control")).toBe("no-store");
  expect(await response.json()).toEqual(release);
});
