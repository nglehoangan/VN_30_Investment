"""Read-only selection from the existing owner delegation store."""
from subprocess import SubprocessError

from tools.scoring.delegated_approval import OPERATIONS, SCOPE, instant, require


def discover(operator, *, universe, security_id, scope, executor, operations,
             methodology, criteria, checkpoint=None):
    """Select one whole grant for a qualified stage, or return its exact missing scope."""
    require(set(scope) == set(SCOPE) and scope["universe"] == universe.pin
            and universe.eligible(scope["ticker"], scope["cutoff"])["securityId"] == security_id,
            "DELEGATION_SECURITY_OR_UNIVERSE_MISMATCH")
    require(executor and methodology and criteria and operations and operations <= OPERATIONS,
            "EXACT_DELEGATION_STAGE_REQUIRED")
    report = {"mode": "auto", "scope": scope, "securityId": security_id, "executor": executor,
              "requiredOperations": sorted(operations), "methodology": methodology, "criteria": criteria}
    paths = sorted(operator.directory.iterdir())
    candidates = []
    rejected = {}
    for path in paths:
        if not path.name.endswith(".delegation.json"):
            continue
        identity = path.name.removesuffix(".delegation.json")
        if checkpoint and identity != checkpoint["delegationId"]:
            continue
        try:
            require(path.is_file(), "INVALID_DELEGATION_RECORD")
            record = operator.inspect(identity)
            parent = record["payload"]
            require(parent["contract"] == "vn30-owner-delegation-v1", "DELEGATION_CONTRACT")
            require(record["status"] == "ACTIVE", record["status"])
            require(not checkpoint or record["sha256"] == checkpoint["delegationHash"],
                    "CHECKPOINT_DELEGATION_HASH_MISMATCH")
            for key in SCOPE:
                require(parent["scope"][key] == scope[key], f"SCOPE_MISMATCH_{key}")
            require(parent["executor"] == executor, "EXECUTOR_MISMATCH")
            require(methodology in parent["methodologyVersions"], "METHODOLOGY_NOT_DELEGATED")
            require(criteria == parent["acceptanceCriteriaVersion"], "CRITERIA_NOT_DELEGATED")
            require(operations <= set(record["allowed"]) and
                    not operations.intersection(parent["forbiddenOperations"]),
                    "INSUFFICIENT_OPERATION_SCOPE")
        except (OSError, SubprocessError) as error:
            return report | {"status": "OPERATOR_RECORD_UNAVAILABLE", "recordId": identity,
                             "reason": str(error)}
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            rejected[identity] = str(error)
            continue
        candidates.append(record)

    report["rejected"] = rejected
    if not candidates:
        return report | {"status": "CHECKPOINT_AUTHORITY_UNAVAILABLE" if checkpoint else "NO_MATCH",
                         "checkpoint": checkpoint}

    minimal = least_privilege(candidates)
    if len(minimal) != 1:
        return report | {"status": "AMBIGUOUS", "candidateIds": [row["id"] for row in minimal]}
    chosen = minimal[0]
    return report | {"status": "SELECTED", "delegationId": chosen["id"],
                     "delegationHash": chosen["sha256"], "allowedOperations": chosen["allowed"],
                     "forbiddenOperations": chosen["payload"]["forbiddenOperations"],
                     "reason": "EXACT_CHECKPOINT" if checkpoint else "UNIQUE_LEAST_PRIVILEGE_MATCH"}


def least_privilege(candidates, *, research=False):
    def precedes(first, second):
        # An earlier expiration cannot compensate for extra operations or retries.
        a, b = first["payload"], second["payload"]
        left = (set(a["allowedOperations"]), set(a["methodologyVersions"]),
                a["maximumRetries"], instant(a["expiresAt"]))
        right = (set(b["allowedOperations"]), set(b["methodologyVersions"]),
                 b["maximumRetries"], instant(b["expiresAt"]))
        if research:
            left += (set(a["research"]["sourcePolicies"]), a["research"]["through"],
                     -instant(a["validFrom"]).timestamp(), -int(a["scope"]["cutoff"].replace("-", "")))
            right += (set(b["research"]["sourcePolicies"]), b["research"]["through"],
                      -instant(b["validFrom"]).timestamp(), -int(b["scope"]["cutoff"].replace("-", "")))
            if a["research"]["reviewerKeyHash"] != b["research"]["reviewerKeyHash"]:
                return False
        # An explicitly broader set of prohibitions is at least as restrictive.
        a_forbidden, b_forbidden = set(a["forbiddenOperations"]), set(b["forbiddenOperations"])
        return (
            (left != right or a_forbidden != b_forbidden)
            and a_forbidden >= b_forbidden
            and all(x <= y for x, y in zip(left, right))
        )

    return [row for row in candidates if not any(precedes(other, row) for other in candidates)]
