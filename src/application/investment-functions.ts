import type { ScoringEngine } from "@/application/scoring/engine";
import type { DecisionEngine } from "@/application/decision/engine";
import type { WorkflowEngine } from "@/application/workflow/engine";
import type { PortfolioEngine } from "@/application/portfolio/engine";
import type { ScoreInput, Scorecard } from "@/domain/scoring/scorecard";
import type { RankInput, Ranking } from "@/domain/ranking/rank";
import type { DecisionInput } from "@/domain/decision/contracts";
import type { Decision } from "@/domain/decision/engine";
import type { ReviewCommand, ReviewArtifact } from "@/domain/workflow/contracts";
import type { PortfolioState } from "@/domain/portfolio/reconstruct";
import type { ReconciliationEvidence } from "@/domain/portfolio/reconciliation";
import { reconcilePortfolio } from "@/domain/portfolio/reconciliation";
import { deepFreeze } from "@/domain/portfolio/transaction";
import { check } from "@/domain/scoring/validation";
import { instant } from "@/shared/time";

export type RuntimeState =
  | "BLOCKED_BY_DATA"
  | "BLOCKED_BY_AUTHORITY"
  | "BLOCKED_BY_VALIDATION"
  | "ELIGIBLE";

export interface SnapshotAuthorityBinding {
  readonly artifactId: string;
  readonly bodyHash: string;
  readonly ticker: string;
  readonly cutoff: string;
  readonly universeVersion: string;
  readonly methodologyId: string;
  readonly sector: string;
  readonly approvalStatus: "APPROVED" | "PROVISIONAL";
  readonly purpose: "FORMAL" | "SYNTHETIC_TEST";
  readonly formalScoringAuthorized: boolean;
  readonly rankingEligibility: "ELIGIBLE" | "INELIGIBLE";
  readonly investmentActionability: "AUTHORIZED" | "BLOCKED";
  readonly runtimeDispatchEnabled: boolean;
}

function authority(binding: SnapshotAuthorityBinding, purpose: "FORMAL" | "SYNTHETIC_TEST") {
  check(binding.approvalStatus === "APPROVED" || purpose === "SYNTHETIC_TEST", "UNAPPROVED_SNAPSHOT");
  check(binding.bodyHash.length === 64 && /^[a-f0-9]{64}$/.test(binding.bodyHash), "SNAPSHOT_BODY_HASH_REQUIRED");
  check(binding.purpose === purpose, "SNAPSHOT_PURPOSE_MISMATCH");
}

export class FormalScoringAdapter {
  constructor(private readonly engine: ScoringEngine) {}
  async execute(input: ScoreInput, binding: SnapshotAuthorityBinding, selection?: { readonly snapshotRunId: string; readonly acceptanceId: string }) {
    authority(binding, input.artifactScope);
    if (input.artifactScope === "FORMAL") {
      check(binding.formalScoringAuthorized, "FORMAL_SCORING_AUTHORITY_REQUIRED");
      check(binding.runtimeDispatchEnabled, "FORMAL_SCORING_RUNTIME_DISABLED");
    }
    return this.engine.score(input, selection);
  }
}

export class RankingAdapter {
  constructor(private readonly engine: ScoringEngine) {}
  async execute(input: RankInput, binding: SnapshotAuthorityBinding, portfolio?: Parameters<ScoringEngine["rank"]>[1]) {
    const purpose = input.cards.every(card => card.input.artifactScope === "SYNTHETIC_TEST") ? "SYNTHETIC_TEST" : "FORMAL";
    authority(binding, purpose);
    check(binding.rankingEligibility === "ELIGIBLE" || input.cards.every(card => card.input.artifactScope === "SYNTHETIC_TEST"), "RANKING_AUTHORITY_REQUIRED");
    check(input.universe.complete, "INCOMPLETE_WHOLE_UNIVERSE");
    check(input.universe.securityIds.length === 30, "WHOLE_UNIVERSE_REQUIRED");
    if (input.cards.every(card => card.input.artifactScope === "SYNTHETIC_TEST")) {
      return this.engine.rank(input, portfolio);
    }
    check(binding.runtimeDispatchEnabled, "RANKING_RUNTIME_DISABLED");
    return this.engine.rank(input, portfolio);
  }
}

export class DecisionAdapter {
  constructor(private readonly engine: DecisionEngine) {}
  async execute(command: Parameters<DecisionEngine["create"]>[0], binding: SnapshotAuthorityBinding): Promise<Decision> {
    authority(binding, command.scope);
    if (command.scope === "FORMAL") {
      check(binding.investmentActionability === "AUTHORIZED", "INVESTMENT_ACTIONABILITY_REQUIRED");
      check(binding.runtimeDispatchEnabled, "DECISION_RUNTIME_DISABLED");
    }
    return this.engine.create(command);
  }
}

export class PortfolioReviewAdapter {
  constructor(private readonly engine: WorkflowEngine) {}
  async execute(command: ReviewCommand, binding: SnapshotAuthorityBinding): Promise<ReviewArtifact> {
    authority(binding, command.scope);
    if (command.scope === "FORMAL") check(binding.runtimeDispatchEnabled, "PORTFOLIO_REVIEW_RUNTIME_DISABLED");
    return this.engine.create(command);
  }
}

export class DcaReviewAdapter {
  constructor(private readonly engine: WorkflowEngine) {}
  async execute(command: Omit<ReviewCommand, "type">, binding: SnapshotAuthorityBinding): Promise<ReviewArtifact> {
    authority(binding, command.scope);
    if (command.scope === "FORMAL") check(binding.runtimeDispatchEnabled, "DCA_RUNTIME_DISABLED");
    return this.engine.createMonthlyReview(command);
  }
}

export interface ActualBrokerFill {
  readonly securityId: string;
  readonly quantity: string;
  readonly grossCash: string;
  readonly fee: string;
  readonly tax: string;
  readonly brokerReference: string;
}

export interface PostTradeReconciliationInput {
  readonly recommendationId: string;
  readonly humanApproved: boolean;
  readonly actualFill: ActualBrokerFill;
  readonly ledgerTransactionId: string;
  readonly state: PortfolioState;
  readonly evidence: ReconciliationEvidence;
  readonly at: string;
}

export class PostTradeReconciliationAdapter {
  constructor(private readonly engine: PortfolioEngine) {}
  async execute(input: PostTradeReconciliationInput, binding: SnapshotAuthorityBinding) {
    check(binding.runtimeDispatchEnabled, "POST_TRADE_RUNTIME_DISABLED");
    check(input.humanApproved, "HUMAN_APPROVAL_REQUIRED");
    check(input.actualFill.brokerReference.trim().length > 0, "BROKER_EVIDENCE_REQUIRED");
    check(input.ledgerTransactionId.trim().length > 0, "LEDGER_TRANSACTION_REQUIRED");
    check(input.actualFill.quantity !== "" && input.actualFill.grossCash !== "" && input.actualFill.fee !== "" && input.actualFill.tax !== "",
      "ACTUAL_FILL_AMOUNT_INCOMPLETE");
    const calculatedAt = instant(input.at);
    const reconstructed = await this.engine.reconstruct(input.state.portfolioId, calculatedAt, input.state.ledgerWatermark);
    const reconciliation = reconcilePortfolio(reconstructed, input.evidence, calculatedAt);
    check(reconciliation.status === "MATCH", "UNEXPLAINED_POST_TRADE_DIFFERENCE");
    void this.engine;
    return deepFreeze({
      recommendationId: input.recommendationId,
      humanApproved: input.humanApproved,
      actualFill: input.actualFill,
      ledgerTransactionId: input.ledgerTransactionId,
      reconciliation,
      status: "MATCH",
    });
  }
}
