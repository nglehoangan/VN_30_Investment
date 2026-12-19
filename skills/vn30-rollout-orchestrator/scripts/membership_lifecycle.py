"""Select the centrally qualified VN30 version while preserving explicit historical pins."""
from control import REGISTRY, ROOT, Universe, day, read

POLICY = 'VN30_EFFECTIVE_MEMBERSHIP_LIFECYCLE_v1.0'
MATERIAL_EVENTS = {'SEMIANNUAL_REVIEW', 'QUARTERLY_REVIEW', 'ADDITION', 'REMOVAL', 'REPLACEMENT', 'IDENTITY_CHANGE', 'RULE_CHANGE'}


def resolve_universe(version, reference_date, root=ROOT):
    cutoff = day(reference_date)
    registry = read(root / REGISTRY)
    if version != 'effective' and not any(
        row['id'] == version and row.get('membershipPolicy') == POLICY for row in registry['versions']
    ):
        return Universe(version, root)

    lifecycle = registry['lifecycle']
    if lifecycle['policy'] != POLICY:
        raise ValueError('VN30_MEMBERSHIP_LIFECYCLE_POLICY')
    for event in lifecycle['events']:
        if event['kind'] in MATERIAL_EVENTS and event['status'] == 'PENDING' and day(event['effectiveDate']) <= cutoff:
            raise ValueError('VN30_EFFECTIVE_CONSTITUENT_EVENT_PENDING')
    matches = [row for row in registry['versions'] if row['coverageFrom'] <= cutoff <= row['coverageThrough']
               and (version == 'effective' or row['id'] == version)]
    if not matches:
        raise ValueError('REFERENCE_DATE_COVERAGE_UNVERIFIED_NOT_MEMBERSHIP_EXIT')
    if len(matches) != 1:
        raise ValueError('AMBIGUOUS_QUALIFIED_MEMBERSHIP_INTERVAL')
    return Universe(matches[0]['id'], root)
