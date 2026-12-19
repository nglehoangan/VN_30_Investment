import { expect, it, vi } from "vitest";

const { load } = vi.hoisted(() => ({ load: vi.fn() }));
vi.mock("../../app/server/tcb-personal-mac-publication", () => ({ loadTcbPersonalMacPublication: load }));
import { GET } from "../../app/api/company-assessment/tcb-personal-mac/route";

it("identifies the deployed authority route while an unactivated read is unavailable", async () => {
  load.mockResolvedValueOnce(null);
  const response = await GET();
  expect(response.status).toBe(404);
  expect(response.headers.get("x-vn30-tcb-authority")).toBe("personal-mac-v1");
});

it("returns the explicitly null partial score with owner-attested provenance", async () => {
  const release = { card: { companyAssessmentScore: null, assessedPoints: 43, assessedWeight: 96,
    formalReview: { provenance: "OWNER_ATTESTED" } } };
  load.mockResolvedValueOnce(release);
  const response = await GET();
  expect(response.headers.get("cache-control")).toBe("no-store");
  expect(await response.json()).toEqual(release);
});
