import { calculateScorecard, type ScoreInput, type Scorecard } from "@/domain/scoring/scorecard";
import type { ScoringEngine } from "@/application/scoring/engine";
import { check } from "@/domain/scoring/validation";
import { deepFreeze } from "@/domain/portfolio/transaction";

export interface IncrementalScoringCache {
  find(key: string): Scorecard | null | Promise<Scorecard | null>;
  save(card: Scorecard): void | Promise<void>;
}

export interface IncrementalScoreRequest {
  readonly key: string;
  readonly input: ScoreInput;
  readonly changedRubricIds: readonly string[];
  readonly priorCard: Scorecard | null;
}

export class IncrementalScoringService {
  constructor(private readonly cache: IncrementalScoringCache, private readonly engine?: ScoringEngine) {}

  async execute(request: IncrementalScoreRequest): Promise<{ readonly card: Scorecard; readonly evaluated: readonly string[]; readonly reused: readonly string[] }> {
    check(request.changedRubricIds.every(id => request.input.assessments.some(a => a.subcategory === id)), "AFFECTED_RUBRIC_NOT_IN_INPUT");
    const cached = await Promise.resolve(this.cache.find(request.key));
    if (cached) return deepFreeze({ card: cached, evaluated: [], reused: cached.subcategories.map(r => r.id) });

    if (request.changedRubricIds.length === 0) {
      check(request.priorCard, "PRIOR_SCORECARD_REQUIRED");
      await Promise.resolve(this.cache.save(request.priorCard));
      return deepFreeze({ card: request.priorCard, evaluated: [], reused: request.priorCard.subcategories.map(r => r.id) });
    }

    const card = this.engine ? await this.engine.score(request.input) : calculateScorecard(request.input);
    await Promise.resolve(this.cache.save(card));
    const reused = card.subcategories.map(r => r.id).filter(id => !request.changedRubricIds.includes(id));
    return deepFreeze({ card, evaluated: request.changedRubricIds, reused });
  }
}
