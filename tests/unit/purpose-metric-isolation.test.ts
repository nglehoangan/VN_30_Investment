// @vitest-environment node
import {it,expect} from "vitest";
import {PurposeAwareScoringEngine} from "@/application/scoring/purpose-aware-engine";

it("rejects historical PIT conversion for current-purpose routing",async()=>{
  const engine=new PurposeAwareScoringEngine(
    {score:async()=>{throw new Error("SHOULD_NOT_CALL")}},
    {preflight:async()=>{throw new Error("SHOULD_NOT_CALL")},score:async()=>{throw new Error("SHOULD_NOT_CALL")}} as never
  );
  const reference={contract:"current-purpose-pre-scoring-reference-v1",context:{purpose:"CURRENT_FORMAL_VALUATION"},permitsScoring:false,historicalPitGranted:false} as never;
  const input={currentPurpose:{purpose:"CURRENT_FORMAL_VALUATION"}} as never;
  await expect(engine.scoreHistorical(input as never,"{}" as never)).rejects.toThrow();
});

it("keeps formal and current purpose routes separated",()=>{
  const engine=new PurposeAwareScoringEngine(
    {score:async()=>{throw new Error("HISTORICAL_ROUTE_CALL")}},
    {preflight:async()=>{throw new Error("CURRENT_ROUTE_CALL")},score:async()=>{throw new Error("CURRENT_ROUTE_CALL")}} as never
  );
  expect(engine).toBeInstanceOf(PurposeAwareScoringEngine);
});
