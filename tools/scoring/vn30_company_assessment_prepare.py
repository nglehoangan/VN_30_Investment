#!/usr/bin/env python3
"""Read-only successor Prepare for Company Assessment; exact release authority stays with the host."""
import argparse
import json
import sys

from vn30_score import Once, database_inventory, day, scope, ticker
from vn30_company_assessment import PURPOSE, candidate, executable_proposal, review_request

# The route names identify executable profiles, not approved methodology or authority.
SECTOR_PROFILES = {'BANK': 'CURRENT_BANK_DATASET'}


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
