-- Purpose-aware routing metadata for existing canonical observations and derivations.
-- These bindings never grant formal scoring, historical PIT, publication or investment authority.
CREATE TABLE "fundamental_observation_purpose_binding" (
 "observation_id" TEXT NOT NULL,
 "purpose" TEXT NOT NULL,
 "authorized_consumer" TEXT NOT NULL,
 "economic_cutoff" TEXT NOT NULL,
 "knowledge_time" TEXT NOT NULL,
 "authority_reference" TEXT NOT NULL,
 "recorded_at" TEXT NOT NULL,
 "body" TEXT NOT NULL CHECK (json_valid("body") AND length("body") <= 1000000),
 "body_hash" TEXT NOT NULL CHECK (length("body_hash") = 64),
 PRIMARY KEY ("observation_id","purpose","authorized_consumer","economic_cutoff","knowledge_time"),
 FOREIGN KEY ("observation_id") REFERENCES "fundamental_observation"("id") ON DELETE RESTRICT ON UPDATE RESTRICT
);
CREATE INDEX "fundamental_observation_purpose_binding_purpose_consumer_idx"
 ON "fundamental_observation_purpose_binding"("purpose","authorized_consumer","economic_cutoff","knowledge_time");

CREATE TABLE "fundamental_derivation_purpose_binding" (
 "derivation_id" TEXT NOT NULL,
 "purpose" TEXT NOT NULL,
 "authorized_consumer" TEXT NOT NULL,
 "economic_cutoff" TEXT NOT NULL,
 "knowledge_time" TEXT NOT NULL,
 "authority_reference" TEXT NOT NULL,
 "recorded_at" TEXT NOT NULL,
 "body" TEXT NOT NULL CHECK (json_valid("body") AND length("body") <= 1000000),
 "body_hash" TEXT NOT NULL CHECK (length("body_hash") = 64),
 PRIMARY KEY ("derivation_id","purpose","authorized_consumer","economic_cutoff","knowledge_time"),
 FOREIGN KEY ("derivation_id") REFERENCES "fundamental_derivation"("id") ON DELETE RESTRICT ON UPDATE RESTRICT
);
CREATE INDEX "fundamental_derivation_purpose_binding_purpose_consumer_idx"
 ON "fundamental_derivation_purpose_binding"("purpose","authorized_consumer","economic_cutoff","knowledge_time");

CREATE TRIGGER "fundamental_observation_purpose_binding_no_update"
BEFORE UPDATE ON "fundamental_observation_purpose_binding"
BEGIN SELECT RAISE(ABORT,'Immutable observation purpose binding'); END;
CREATE TRIGGER "fundamental_observation_purpose_binding_no_delete"
BEFORE DELETE ON "fundamental_observation_purpose_binding"
BEGIN SELECT RAISE(ABORT,'Immutable observation purpose binding'); END;
CREATE TRIGGER "fundamental_derivation_purpose_binding_no_update"
BEFORE UPDATE ON "fundamental_derivation_purpose_binding"
BEGIN SELECT RAISE(ABORT,'Immutable derivation purpose binding'); END;
CREATE TRIGGER "fundamental_derivation_purpose_binding_no_delete"
BEFORE DELETE ON "fundamental_derivation_purpose_binding"
BEGIN SELECT RAISE(ABORT,'Immutable derivation purpose binding'); END;
