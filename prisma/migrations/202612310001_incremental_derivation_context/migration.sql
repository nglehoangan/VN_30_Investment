-- Additive P1/P4 support. Existing append-only derivation and snapshot tables are unchanged.
CREATE TABLE "fundamental_derivation_context" (
 "derivation_id" TEXT NOT NULL PRIMARY KEY,
 "metric_variant" TEXT NOT NULL,
 "economic_cutoff" TEXT NOT NULL,
 "knowledge_time" TEXT NOT NULL,
 "reporting_scope" TEXT NOT NULL,
 "formula_version" TEXT NOT NULL,
 "dependency_identity" TEXT NOT NULL,
 "supersedes_derivation_id" TEXT,
 FOREIGN KEY ("derivation_id") REFERENCES "fundamental_derivation"("id") ON DELETE RESTRICT ON UPDATE RESTRICT,
 FOREIGN KEY ("supersedes_derivation_id") REFERENCES "fundamental_derivation"("id") ON DELETE RESTRICT ON UPDATE RESTRICT
);
CREATE INDEX "fundamental_derivation_context_derivation_id_economic_cutoff_knowledge_time_idx"
 ON "fundamental_derivation_context"("derivation_id","economic_cutoff","knowledge_time");
CREATE TRIGGER "fundamental_derivation_context_no_update" BEFORE UPDATE ON "fundamental_derivation_context"
BEGIN SELECT RAISE(ABORT,'Immutable derivation context'); END;
CREATE TRIGGER "fundamental_derivation_context_no_delete" BEFORE DELETE ON "fundamental_derivation_context"
BEGIN SELECT RAISE(ABORT,'Immutable derivation context'); END;

CREATE TABLE "incremental_scoring_cache" (
 "key" TEXT NOT NULL PRIMARY KEY,
 "ticker" TEXT NOT NULL,
 "security_id" TEXT NOT NULL,
 "economic_cutoff" TEXT NOT NULL,
 "knowledge_time" TEXT NOT NULL,
 "metric_variant" TEXT NOT NULL,
 "reporting_scope" TEXT NOT NULL,
 "formula_version" TEXT NOT NULL,
 "dependency_identity" TEXT NOT NULL,
 "supersedes_cache_key" TEXT,
 "card_body" TEXT NOT NULL CHECK (json_valid("card_body") AND length("card_body") <= 4000000),
 "card_hash" TEXT NOT NULL CHECK (length("card_hash") = 64),
 "recorded_at" TEXT NOT NULL
);
CREATE INDEX "incremental_scoring_cache_ticker_economic_cutoff_knowledge_time_idx"
 ON "incremental_scoring_cache"("ticker","economic_cutoff","knowledge_time");
CREATE INDEX "incremental_scoring_cache_dependency_identity_supersedes_cache_key_idx"
 ON "incremental_scoring_cache"("dependency_identity","supersedes_cache_key");
CREATE TRIGGER "incremental_scoring_cache_no_update" BEFORE UPDATE ON "incremental_scoring_cache"
BEGIN SELECT RAISE(ABORT,'Immutable incremental cache'); END;
CREATE TRIGGER "incremental_scoring_cache_no_delete" BEFORE DELETE ON "incremental_scoring_cache"
BEGIN SELECT RAISE(ABORT,'Immutable incremental cache'); END;
