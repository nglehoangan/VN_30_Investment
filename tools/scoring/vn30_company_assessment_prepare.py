#!/usr/bin/env python3
"""Read-only successor Prepare for Company Assessment; exact release authority stays with the host."""
import argparse
import json
import sys

from vn30_score import Once, database_inventory, day, scope, ticker
from vn30_company_assessment import PURPOSE, candidate, executable_proposal, review_request

# The route names identify executable profiles, not approved methodology or authority.
SECTOR_PROFILES = {'BANK': 'CURRENT_BANK_DATASET'}



def prepare_financial_profile(identity, registration):
    """Read the exact server-registered FR input for Company Assessment review."""
    from tools.scoring.annual_reassessment import require_financial_execution
    from tools.scoring.vn30_wr01_native import FinancialNativeAdapter

    research = registration["financialResearchIdentity"]
    require_identity = ("ticker", "cutoff", "sector", "securityId")
    if any(research.get(key) != identity[key] for key in require_identity) or research.get("universe") != identity["universe"]:
        raise ValueError("FR_COMPANY_RECEIPT_IDENTITY")
    trace = require_financial_execution(research, registration.get("financialReporting"))
    adapter = FinancialNativeAdapter({"request": {**identity, "referenceDate": identity["cutoff"]}},
                                     trace["nativeBundle"])
    rows = []
    for row in trace["rows"]:
        effective = row["effective"]
        original = effective["original"] if effective else None
        if original and (original["ticker"] != identity["ticker"] or original["sector"] != identity["sector"] or
                         original["rubric"] != row["rubric"] or
                         not original["cutoff"] <= original["acceptedOn"] <= identity["cutoff"] <= original["expiresOn"]):
            raise ValueError("FR_COMPANY_EFFECTIVE_SCOPE_OR_EXPIRY")
        if original:
            if adapter.verify_predecessor(row["rubric"], original["binding"]) != original:
                raise ValueError("FR_COMPANY_ACCEPTED_LINEAGE_BINDING")
            if effective["basis"] == "INHERITED" and adapter.applicable(
                original, row["rubric"], trace["checkpoints"][-1]
            ) != "APPLICABLE":
                raise ValueError("FR_COMPANY_INHERITED_APPLICABILITY_UNQUALIFIED")
        rows.append({"id": row["rubric"], "weight": row["weight"], "disposition": row["disposition"],
                     "effectivePoints": original["points"] if original else None, "effectiveLineage": effective})
    from control import digest

    subject = {"identity": identity, "financialReporting": registration["financialReporting"], "rubrics": rows}
    rated = sum(row["weight"] for row in rows if row["effectivePoints"] is not None)
    if not rated:
        raise ValueError("FR_COMPANY_ACCEPTED_EFFECTIVE_COVERAGE_REQUIRED")
    return {**identity, "profile": "FR_COMPANY_ASSESSMENT", "status": "FR_COMPANY_REVIEW_CANDIDATE",
            "stage": "REVIEW", "candidate": subject, "candidateHash": digest(subject),
            "ratedWeight": rated, "companyAssessmentScore": None,
            "blockers": ["COMPANY_INDEPENDENT_FORMAL_REVIEW_REQUIRED",
                         "COMPANY_EXACT_EXECUTABLE_OWNER_AUTHORIZATION_REQUIRED"]}

def prepare_company(args):
    symbol, cutoff = ticker(args.ticker), day(args.cutoff)
    report = {'ticker': symbol, 'cutoff': cutoff, 'purpose': PURPOSE,
              'universeVersion': args.universe_version, 'scoringAuthorized': False,
              'publicationAuthorized': False}
    # Use the same membership and sector resolution as native scoring.
    try:
        _, _, job, legacy = scope(args)
    except (ValueError, OSError, KeyError) as error:
        return {**report, 'status': 'BLOCKED', 'stage': 'IDENTITY', 'blockers': [str(error)]}
    request = job['request']
    identity = {**report, 'universeVersion': request['universe']['version'],
                'securityId': request['securityId'], 'sector': request['sector'],
                'exchange': request['exchange'], 'universe': request['universe']}
    if (symbol, cutoff) == ('FPT', '2026-11-13'):
        packet = candidate(symbol, cutoff, identity['universeVersion'])
        return {**identity, 'sector': packet['identity']['sector'], 'status': 'CANDIDATE', 'candidate': packet,
                'reviewRequest': review_request(packet), 'executableProposal': executable_proposal(packet)}
    historical = (symbol, cutoff) in {('ACB', '2026-11-30'), ('TCB', '2026-11-30')}
    if not historical:
        from vn30_company_assessment_release import registry_entry

        registered = registry_entry(symbol)
        if registered and registered.get("cutoff") == cutoff and registered.get("profile") == "FR_COMPANY_ASSESSMENT":
            return prepare_financial_profile(identity, registered)
        return {**identity, 'status': 'BLOCKED', 'stage': 'FINANCIAL_REPORTING',
                'blockers': ['FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED']}
    profile = SECTOR_PROFILES.get(request['sector'])
    if profile is None:
        return {**identity, 'status': 'BLOCKED', 'stage': 'ROUTING', 'blockers': ['COMPANY_SECTOR_PROFILE_UNREGISTERED']}

    inventory = database_inventory(job)
    blockers = []
    if not inventory.get('current_financial_dataset'):
        blockers.append(inventory.get('reason', 'NO_ADMITTED_CURRENT_DATASET_AT_CUTOFF'))
    # The legacy CURRENT_FORMAL_VALUATION receipt is evidence of a different purpose.
    # An inventory hit alone cannot bind an assessment, a methodology or executable authority.
    blockers.append('COMPANY_BANK_PURPOSE_BINDING_REQUIRED')
    if getattr(args, 'approved_bank_research', False):
        from vn30_bank_company_readiness import reconcile
        proposed = reconcile({key: identity[key] for key in (
            'ticker', 'cutoff', 'universeVersion', 'securityId', 'sector', 'exchange', 'universe')}, inventory)
    else:
        proposed = None
    if proposed is not None and (symbol, cutoff) == ('ACB', '2026-11-30'):
        from acb_live_company_prepare import CANDIDATE, bind
        if CANDIDATE.is_file():
            bound = bind(proposed, inventory)
            from acb_live_company_prepare import verify_ca01_owner
            owner = verify_ca01_owner(bound['packet'])
            return {**identity, 'status': 'CA01_REVIEW_CANDIDATE', 'stage': 'REVIEW', 'profile': profile,
                    'candidate': bound['packet'], 'reviewRequest': bound['reviewRequest'],
                    'candidateSource': bound['candidateSource'],
                    'bindings': {'dataset': bound['binding'], 'methodology': bound['packet']['methodologyId'],
                                 'review': owner or 'OWNER_EXACT_CA01_PENDING', 'executableAuthority': 'UNBOUND',
                                 'publicationAuthority': 'UNBOUND'},
                    'blockers': ([] if owner else ['COMPANY_EXACT_CA01_OWNER_APPROVAL_REQUIRED']) +
                                ['COMPANY_BANK_SERVER_RELEASE_REGISTRATION_REQUIRED']}
    return {**identity, 'status': 'BLOCKED', 'stage': 'BINDING', 'profile': profile,
            **({'readiness': proposed} if proposed is not None else {}),
            'inventory': inventory, 'legacyRouteRegistered': legacy is not None,
            'bindings': {'dataset': 'UNQUALIFIED', 'methodology': 'UNBOUND', 'review': 'UNBOUND',
                         'executableAuthority': 'UNBOUND', 'publicationAuthority': 'UNBOUND'},
            'blockers': blockers}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--ticker', required=True, action=Once)
    parser.add_argument('--cutoff', required=True, action=Once)
    parser.add_argument('--universe-version', required=True, action=Once)
    parser.add_argument('--approved-bank-research', action='store_true', help='Read-only ACB approved-ledger rehearsal')
    try:
        result = prepare_company(parser.parse_args())
    except (ValueError, OSError, KeyError) as error:
        result = {'status': 'BLOCKED', 'blockers': [str(error)], 'scoringAuthorized': False,
                  'publicationAuthorized': False}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result['status'] == 'BLOCKED')


if __name__ == '__main__':
    sys.exit(main())
