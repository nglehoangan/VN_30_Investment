"""Consolidate existing WR01 v2 rubric proposals and ingest independent review."""
from pathlib import Path
from tempfile import NamedTemporaryFile
import json
import os
from zipfile import ZIP_DEFLATED, ZipFile
from types import SimpleNamespace

from control import Rollout, atomic, day, digest, pinned, read
from tools.maintenance.campaign_retention import isolated_store
from tools.maintenance.common import sha256_file
from tools.scoring.delegated_approval import require, verify_signature
from tools.scoring import vn30_research_worker as worker

ACCEPTED = 'ACCEPTED_WITH_LIMITATIONS'
CHALLENGES = {'REJECTED', 'REVISION_REQUIRED'}
RETAIN_NR = 'RETAIN_NR'
RETAIN_HISTORY = 'RETAIN_HISTORICAL'
ECONOMIC_NR_CODES = {'MATERIAL_ECONOMIC_INSUFFICIENCY', 'MATERIAL_COMPARABILITY_GAP'}


def regular(path):
    require(not path.is_symlink(), 'EXECUTION_PATH_ALIAS_REJECTED')
    return path


def proposal_inventory(store, pin, grant, matrix):
    proposals = {}
    for path in sorted(store.glob('proposal-*.json')):
        proposal = read(regular(path))
        if proposal.get('authorization') != pin:
            continue
        rubric = proposal['rubric']
        require(path.stem == 'proposal-' + digest(proposal) and
                proposal['contract'] == 'vn30-wr01-native-proposal-v2' and
                proposal['status'] == 'PROPOSED_ONLY' and proposal['identity'] == grant['identity'] and
                rubric in matrix, 'CAMPAIGN_PROPOSAL_INTEGRITY')
        receipt = proposal['receipt']
        if receipt['status'] == 'NATIVE_PROPOSED_NUMERIC':
            output = receipt['output']
            require(output['rubricId'] == rubric and receipt['outputHash'] == digest(output) and
                    type(output['points']) is int and 0 <= output['points'] <= matrix[rubric]['maximum'],
                    'CAMPAIGN_NATIVE_RESULT_INTEGRITY')
        for item in proposal['retained'].values():
            require(item['file'] == 'evidence-' + item['sha256'] and
                    sha256_file(regular(store / item['file'])) == item['sha256'],
                    'CAMPAIGN_EVIDENCE_SNAPSHOT_MISMATCH')
        if receipt.get('status') == 'NATIVE_UNQUALIFIED':
            item = proposal['retained'].get('analystInput')
            require(item and item['sha256'] == receipt.get('source', {}).get('sha256'),
                    'CAMPAIGN_UNQUALIFIED_INPUT_BINDING')
            packet = read(store / item['file'])
            require(packet.get('contract') == 'vn30-wr01-native-input-v1' and
                    packet.get('identity') == grant['identity'] and packet.get('author') == grant['analyst'] and
                    packet.get('rubric') == rubric and isinstance(packet.get('assessment'), dict) and
                    packet['assessment'] and not any(packet['assessment'].get(flag) for flag in
                                                     ('synthetic', 'simulated', 'fixture', 'readinessOnly')),
                    'CAMPAIGN_UNQUALIFIED_INPUT_SCOPE')
        proposals[digest(proposal)] = proposal
    return proposals


def verify_review(envelope, key_pin, pin, grant, proposals):
    require(set(envelope) == {'payload', 'sha256', 'signature'}, 'CAMPAIGN_REVIEW_ENVELOPE')
    body = envelope['payload']
    require(set(body) == {'contract', 'authorization', 'identity', 'author', 'rows'} and
            body['contract'] == 'vn30-wr01-campaign-review-v2' and
            body['authorization'] == pin['sha256'] and body['identity'] == grant['identity'] and
            body['author'] == grant['reviewer'] != grant['analyst'] and
            isinstance(body['rows'], dict) and body['rows'] and envelope['sha256'] == digest(body),
            'CAMPAIGN_REVIEW_SCOPE')
    pinned(worker.ROOT, key_pin)
    verify_signature(worker.ROOT / key_pin['path'], body, envelope['signature'])
    for rubric, row in body['rows'].items():
        nr = row.get('disposition') == RETAIN_NR
        historical = row.get('disposition') == RETAIN_HISTORY
        fields = {'proposalHash', 'disposition', 'checks', 'blockers'}
        if nr:
            fields.add('economicNR')
        if historical:
            fields.add('historical')
        require(set(row) == fields and
                row['proposalHash'] in proposals, 'CAMPAIGN_REVIEW_PROPOSAL_BINDING')
        proposal = proposals[row['proposalHash']]
        require(proposal['rubric'] == rubric and
                proposal['receipt']['status'] == ('NATIVE_UNQUALIFIED' if nr or historical else 'NATIVE_PROPOSED_NUMERIC') and
                set(row['checks']) == worker.CHECKS and
                all(worker.qualified(check, set(proposal['evidence'])) for check in row['checks'].values()) and
                isinstance(row['blockers'], list), 'CAMPAIGN_REVIEW_CHECKS_REQUIRED')
        if historical:
            validate_historical(row, proposal, grant)
            continue
        if nr:
            validate_economic_nr(row, proposal)
            continue
        require((row['disposition'] == ACCEPTED and not row['blockers']) or
                (row['disposition'] in CHALLENGES and row['blockers'] and
                 all(worker.text(blocker) for blocker in row['blockers'])), 'CAMPAIGN_REVIEW_DISPOSITION')
    return body


def validate_economic_nr(row, proposal):
    """Require an actual native result and reviewer challenge of economic insufficiency."""
    output = proposal['receipt']['output']
    grounds = row['economicNR']
    routes = output.get('routes')
    # Native growth/industry selectors explicitly emit a null proxy outside
    # their two scoped rubrics. No other null route demonstrates exhaustion.
    rubric = proposal['rubric']
    if isinstance(routes, dict):
        routes = dict(routes)
        for prefix, proxy, applicable in (('GQ-', 'PX02', 'GQ-INC'), ('IC-', 'PX03', 'IC-POS')):
            if rubric.startswith(prefix) and rubric != applicable and routes.get(proxy) is None:
                routes.pop(proxy, None)
    required = {'B', 'A'} if rubric.startswith(('GQ-', 'IC-', 'RG-')) or rubric in ('FH-LIQ', 'FH-STRESS') else set()
    if rubric in ('GQ-INC', 'IC-POS'):
        required.add('PX02' if rubric == 'GQ-INC' else 'PX03')
    receipt = proposal['receipt']
    evidence = proposal['evidence']
    retained = proposal.get('retained', {})
    require(not any(output.get(flag) or (output.get('routeQualification') or {}).get(flag)
                    for flag in ('synthetic', 'simulated', 'fixture', 'readinessOnly')) and
            receipt.get('status') == 'NATIVE_UNQUALIFIED' and
            all(worker.text(receipt.get(key)) for key in ('inputHash', 'runnerHash', 'entry')) and
            evidence and set(retained) == set(evidence) | {'analystInput'} and
            all(source.get('qualification') == 'QUALIFIED_PUBLIC_RESEARCH' and
                worker.text(source.get('locator')) and worker.text(retained[ref].get('sha256')) and
                source.get('pin', {}).get('sha256') == retained[ref]['sha256']
                for ref, source in evidence.items()) and
            output['rubricId'] == proposal['rubric'] and output['points'] is None and
            proposal['receipt']['outputHash'] == digest(output) and isinstance(routes, dict) and routes and required <= set(routes) and
            set(grounds) == {'code', 'whyNoBand', 'routes'} and grounds['code'] in ECONOMIC_NR_CODES and
            worker.text(grounds['whyNoBand']) and isinstance(grounds['routes'], dict) and
            grounds['routes'] and set(grounds['routes']) == set(routes) and
            all(isinstance(route, dict) for route in routes.values()) and
            bool(row['blockers']) and all(worker.text(message) for message in row['blockers']),
            'CAMPAIGN_GENUINE_NR_ECONOMIC_BASIS')
    for key, reason in grounds['routes'].items():
        route = routes[key]
        gaps = route.get('gaps', [])
        require(route.get('evaluated', True) is True and 'points' in route and route['points'] is None and isinstance(gaps, list) and gaps and
                all(worker.text(gap) for gap in gaps) and
                not any(any(flag in gap.upper() for flag in ('AUTHORITY', 'SIGNATURE', 'UNREGISTERED',
                            'SIMULATED', 'FIXTURE', 'READINESS', 'EMPTY_PACKET', 'NOT_EXECUTED',
                            'EXECUTION_ERROR', 'SOURCE_INTEGRITY', 'COUNTEREVIDENCE_BLOCKS',
                            'NO_PROFILE_ANALYST_PROPOSAL', 'SCENARIO_CONTRACT', 'REVIEW_BINDING',
                            'PROPOSAL_BINDING', 'ANALYST_REVIEW_INCOMPLETE', 'INVALID_BAND',
                            'BAND_MISMATCH', 'RUBRIC_SCOPE', 'METHODOLOGY')) for gap in gaps) and
                worker.qualified(reason, set(proposal['evidence'])), 'CAMPAIGN_GENUINE_NR_ROUTE_UNRESOLVED')


def validate_historical(row, current, grant):
    """Validate the exact signed earlier native proposal and dated applicability."""
    from tools.scoring.vn30_wr01_compatibility import applicability_expiry, policy_evidence_expiry

    binding = row['historical']
    require(set(binding) == {'priorProposal', 'priorReview', 'applicability', 'decisiveEvidence'},
            'CAMPAIGN_HISTORICAL_BINDING')
    prior = json.loads(pinned(worker.ROOT, binding['priorProposal']))
    auth = prior['authorization']
    registry = read(worker.WR01 / 'RESEARCH_EXECUTION_AUTHORIZATIONS.json')
    require(auth in registry['grants'], 'CAMPAIGN_HISTORICAL_GRANT_UNREGISTERED')
    predecessor_grant = json.loads(pinned(worker.ROOT, auth))
    cutoff = grant['identity']['cutoff']
    prior_date = day(prior['identity']['cutoff'])
    rubric = current['rubric']
    require(predecessor_grant.get('contract') == worker.CAMPAIGN and
            predecessor_grant.get('status') == 'OWNER_AUTHORIZED' and
            prior.get('contract') == 'vn30-wr01-native-proposal-v2' and
            prior['identity'] == predecessor_grant['identity'] and prior_date < cutoff and
            all(prior['identity'][key] == grant['identity'][key] for key in ('ticker', 'sector', 'methodology')) and
            predecessor_grant['methodologyPins'] == grant['methodologyPins'] and
            prior['rubric'] == rubric and prior['receipt']['status'] == 'NATIVE_PROPOSED_NUMERIC' and
            prior['receipt']['outputHash'] == digest(prior['receipt']['output']) and
            prior['receipt']['output']['rubricId'] == rubric and
            type(prior['receipt']['output']['points']) is int and prior['receipt']['output']['points'] >= 0,
            'CAMPAIGN_HISTORICAL_PREDECESSOR_MISMATCH')
    key = registry.get('reviewerKeys', {}).get(auth['sha256'])
    require(key, 'CAMPAIGN_HISTORICAL_REVIEWER_KEY_UNREGISTERED')
    prior_envelope = json.loads(pinned(worker.ROOT, binding['priorReview']))
    # A consolidated predecessor envelope may cover other rubrics. Its signature
    # is checked before reading the one disposition used by this carry.
    prior_body = prior_envelope['payload']
    pinned(worker.ROOT, key)
    require(prior_envelope['sha256'] == digest(prior_body) and
            prior_body['contract'] == 'vn30-wr01-campaign-review-v2' and
            prior_body['authorization'] == auth['sha256'] and prior_body['identity'] == prior['identity'] and
            prior_body['author'] == predecessor_grant['reviewer'] != predecessor_grant['analyst'],
            'CAMPAIGN_HISTORICAL_REVIEW_SCOPE')
    verify_signature(worker.ROOT / key['path'], prior_body, prior_envelope['signature'])
    accepted = prior_body['rows'][rubric]
    require(accepted['proposalHash'] == digest(prior) and accepted['disposition'] == ACCEPTED and
            not accepted['blockers'] and set(accepted['checks']) == worker.CHECKS and
            all(worker.qualified(check, set(prior['evidence'])) for check in accepted['checks'].values()),
            'CAMPAIGN_HISTORICAL_ACCEPTANCE_REQUIRED')
    evidence = binding['decisiveEvidence']
    require(evidence and all(item['role'] == 'DECISIVE' and item['ref'] in prior['evidence'] and
            item['periodEnd'] == prior['evidence'][item['ref']]['periodEnd'] and
            day(item['publicationDate']) <= prior['evidence'][item['ref']]['availableBy']
            for item in evidence), 'CAMPAIGN_HISTORICAL_EVIDENCE_DATE')
    # Default horizons are never inferred from the issuer or supplied by the submitter.
    maximum = policy_evidence_expiry(evidence)['proposedExpiresOn']
    applicability = binding['applicability']
    worker.applicability(applicability, cutoff, set(current['evidence']), True)
    require(maximum is not None and applicability_expiry(applicability) <= maximum and not row['blockers'],
            'CAMPAIGN_HISTORICAL_EXPIRY_BOUNDARY')
    return prior['receipt']['output'] | {'originCutoff': prior_date, 'expiresOn': applicability_expiry(applicability)}



def load_reviews(store, state, key_pin, pin, grant, proposals):
    reviews = {}
    for rubric, hash_value in state['reviews'].items():
        require(isinstance(hash_value, str) and len(hash_value) == 64 and
                all(ch in '0123456789abcdef' for ch in hash_value), 'CAMPAIGN_REVIEW_POINTER')
        envelope = read(regular(store / ('review-' + hash_value + '.json')))
        require(digest(envelope) == hash_value, 'CAMPAIGN_REVIEW_INTEGRITY')
        row = verify_review(envelope, key_pin, pin, grant, proposals)['rows'][rubric]
        require(row['proposalHash'] == state['selected'][rubric], 'CAMPAIGN_REVIEW_PROPOSAL_BINDING')
        reviews[rubric] = row
    return reviews


def consolidate(pin, grant, matrix, proposals, selected, reviews):
    require(set(selected) <= set(matrix) and all(value in proposals and proposals[value]['rubric'] == rubric
                                               for rubric, value in selected.items()), 'CAMPAIGN_SELECTED_SCOPE')
    rows = {}
    for rubric, rule in matrix.items():
        proposal = proposals.get(selected.get(rubric))
        receipt = proposal['receipt'] if proposal else {}
        numeric = receipt.get('status') == 'NATIVE_PROPOSED_NUMERIC'
        output = receipt['output'] if numeric else {}
        review = reviews.get(rubric)
        historical = (review or {}).get('disposition') == RETAIN_HISTORY
        if historical:
            output = validate_historical(review, proposal, grant)
            require(output['points'] <= rule['maximum'], 'CAMPAIGN_HISTORICAL_BAND_RANGE')
        rows[rubric] = {'weight': rule['maximum'], 'proposalHash': selected.get(rubric),
                        'nativeStatus': receipt.get('status', 'AWAITING_ANALYST'),
                        'points': output.get('points'), 'band': output.get('band'),
                        'route': output.get('route'), 'review': review,
                        'validity': 'PROVISIONAL' if historical else None,
                        'historicalOrigin': output.get('originCutoff'), 'expiresOn': output.get('expiresOn')}
    numeric = [row for row in rows.values() if row['points'] is not None]
    accepted = [row for row in numeric if (row['review'] or {}).get('disposition') in {ACCEPTED, RETAIN_HISTORY}]
    weight = sum(row['weight'] for row in numeric)
    nr = [row for row in rows.values() if (row['review'] or {}).get('disposition') == RETAIN_NR]
    nr_weight = sum(row['weight'] for row in nr)
    complete = len(accepted) + len(nr) == len(matrix)
    return {'contract': 'vn30-wr01-campaign-scorecard-v2', 'authorization': pin, 'identity': grant['identity'],
            'status': 'ACCEPTED_RESEARCH_ONLY' if complete else 'PARTIAL_PROPOSALS_ONLY',
            'rows': rows, 'proposedPoints': sum(row['points'] for row in numeric),
            'proposedRatedWeight': weight, 'openWeight': sum(row['weight'] for row in rows.values()) - weight - nr_weight,
            'genuineNRWeight': nr_weight, 'acceptedPoints': sum(row['points'] for row in accepted),
            'acceptedWeight': sum(row['weight'] for row in accepted),
            'fullResearchScore': sum(row['points'] for row in accepted) if complete and not nr else None,
            'publicationAuthorized': False, 'productionAuthorized': False, 'scoreWrites': 0}


def run(args, universe, request, pin, grant):
    require(args.store and isolated_store(worker.ROOT, args.store), 'ISOLATED_SCRATCH_STORE_REQUIRED')
    store = Path(args.store).resolve()
    lock = Rollout(store, universe)
    regular(store / '.rollout.lock')
    matrix = {row['rubric']: row for row in read(worker.DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']}
    registry = read(worker.DIRECTORY / 'VN30_RESEARCH_METHODOLOGY_REGISTRY.json')
    key_pin = read(worker.WR01 / 'RESEARCH_EXECUTION_AUTHORIZATIONS.json').get('reviewerKeys', {}).get(pin['sha256'])
    campaign = store / ('campaign-' + pin['sha256'] + '.json')
    context = worker.prepare(request, universe)
    empty = {'selected': {}, 'reviews': {}, 'submissions': {}}
    with lock.lock():
        state = read(regular(campaign)) if campaign.exists() else empty
        proposals = proposal_inventory(store, pin, grant, matrix)
        if args.reviewer:
            require(key_pin, 'CAMPAIGN_REVIEWER_KEY_UNREGISTERED')
            envelope = read(args.reviewer)
            body = verify_review(envelope, key_pin, pin, grant, proposals)
            reviews = load_reviews(store, state, key_pin, pin, grant, proposals)
            for rubric, row in body['rows'].items():
                require(row['proposalHash'] == state['selected'].get(rubric) and
                        (rubric not in reviews or reviews[rubric] == row), 'CAMPAIGN_REVIEW_STALE_OR_IMMUTABLE')
            review_hash = digest(envelope)
            atomic(regular(store / ('review-' + review_hash + '.json')), envelope, True)
            state['reviews'].update(dict.fromkeys(body['rows'], review_hash))
            atomic(regular(campaign), state)
        if not args.reviewer and not args.result_readback:
            for rubric in matrix:
                if rubric not in state['selected']:
                    matches = [h for h, proposal in proposals.items() if proposal['rubric'] == rubric]
                    require(len(matches) <= 1, 'CAMPAIGN_PROPOSAL_SELECTION_AMBIGUOUS')
                    if matches:
                        state['selected'][rubric] = matches[0]
                        state['submissions'][rubric] = proposals[matches[0]]['submissionHash']
            atomic(regular(campaign), state)
    if not args.reviewer and not args.result_readback:
        # Individual solver calls own the existing serial lease.
        for rubric in matrix:
            inbox = regular(store / ('submission-' + rubric + '.json'))
            if not inbox.is_file():
                continue
            try:
                submission = read(inbox)
                require(isinstance(submission, dict) and submission.get('rubric') == rubric,
                        'CAMPAIGN_INBOX_RUBRIC')
            except (ValueError, OSError) as error:
                input_hash = sha256_file(inbox)
                atomic(regular(store / ('blocked-' + rubric + '-' + input_hash + '.json')),
                       {'rubric': rubric, 'submissionHash': input_hash, 'reason': str(error)}, True)
                continue
            submitted = digest(submission)
            with lock.lock():
                state = read(regular(campaign))
                if state['submissions'].get(rubric) == submitted:
                    continue
                proposals = proposal_inventory(store, pin, grant, matrix)
                reviews = load_reviews(store, state, key_pin, pin, grant, proposals)
                if rubric in state['selected'] and (
                    rubric in reviews or proposals[state['selected'][rubric]]['receipt']['status'] == 'NATIVE_PROPOSED_NUMERIC'
                ):
                    if (reviews.get(rubric) or {}).get('disposition') not in CHALLENGES:
                        atomic(regular(store / ('blocked-' + rubric + '-' + submitted + '.json')),
                               {'rubric': rubric, 'submissionHash': submitted,
                                'reason': 'CAMPAIGN_CORRECTION_REQUIRES_CHALLENGE'}, True)
                        continue
            try:
                result = worker.execute_campaign(SimpleNamespace(analyst=inbox, reviewer=None, result_readback=False),
                                                 pin, grant, context, matrix, registry, store, universe)
            except (ValueError, KeyError, TypeError, OSError) as error:
                atomic(regular(store / ('blocked-' + rubric + '-' + submitted + '.json')),
                       {'rubric': rubric, 'submissionHash': submitted, 'reason': str(error)}, True)
                continue
            with lock.lock():
                current = read(regular(campaign))
                require(current == state, 'CAMPAIGN_STATE_CHANGED_RETRY')
                current['selected'][rubric] = digest(result)
                current['submissions'][rubric] = submitted
                current['reviews'].pop(rubric, None)
                atomic(regular(campaign), current)
    with lock.lock():
        state = read(regular(campaign)) if campaign.is_file() else empty
        proposals = proposal_inventory(store, pin, grant, matrix)
        reviews = load_reviews(store, state, key_pin, pin, grant, proposals)
        scorecard = consolidate(pin, grant, matrix, proposals, state['selected'], reviews)
        if not args.result_readback:
            finalize_package(store, scorecard, state, proposals)
        return scorecard


def finalize_package(store, scorecard, state, proposals):
    seal = digest(scorecard)
    card = regular(store / ('scorecard-' + seal + '.json'))
    atomic(card, scorecard, True)
    target = regular(store / ('cio-' + seal + '.zip'))
    if target.exists():
        return
    files = {card}
    for proposal_hash in state['selected'].values():
        proposal = proposals[proposal_hash]
        files.add(store / ('proposal-' + proposal_hash + '.json'))
        files.update(store / item['file'] for item in proposal['retained'].values())
    files.update(store / ('review-' + review_hash + '.json') for review_hash in state['reviews'].values())
    with NamedTemporaryFile(dir=store, prefix='.cio-', delete=False) as temp:
        staged = Path(temp.name)
    try:
        with ZipFile(staged, 'w', ZIP_DEFLATED) as archive:
            manifest = {}
            for path in sorted(files):
                archive.write(regular(path), path.name)
                manifest[path.name] = sha256_file(path)
            archive.writestr('manifest.json', json.dumps(manifest, sort_keys=True))
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)


def financial_review_subject(report, bundle, cutoff, *, analyst, reviewer):
    """Build one unsigned review subject from native FR proposal receipts."""
    require(analyst and reviewer and analyst != reviewer, "CAMPAIGN_REVIEW_ROLES_REQUIRED")
    checkpoint = next((row for row in report["checkpoints"] if row["date"] == cutoff), None)
    require(checkpoint is not None, "FR_REVIEW_CHECKPOINT_REQUIRED")
    proposals = {}
    for row in checkpoint["rows"]:
        current = row.get("current") or {}
        native = current.get("native") or {}
        if row["rubric"] not in checkpoint["rubrics"] or native.get("status") != "NATIVE_NUMERIC":
            continue
        outcome = native["output"]
        require(row["assessmentId"] == checkpoint["assessmentId"] and
                outcome["rubricId"] == row["rubric"] and native["outputHash"] == digest(outcome) and
                type(outcome["points"]) is int and 0 <= outcome["points"] <= row["weight"],
                "FR_REVIEW_NATIVE_PROPOSAL_BINDING")
        for code in native["modulePins"]:
            pinned(worker.ROOT, code)
        pinned(worker.ROOT, native["source"])
        require(sha256_file(worker.ROOT / "tools/scoring/vn30_wr01_native.mjs") == native["runnerHash"],
                "FR_REVIEW_NATIVE_RUNNER_DRIFT")
        artifact = {"rubric": row["rubric"], "weight": row["weight"], "assessmentId": row["assessmentId"],
                    "source": native["source"], "native": native}
        proposals[row["rubric"]] = {"proposalHash": digest(artifact), **artifact}
    require(proposals, "FR_REVIEW_NATIVE_PROPOSALS_REQUIRED")
    return {"contract": "vn30-fr-independent-review-subject-v1", "scope": "ISOLATED_RETROSPECTIVE_RESEARCH",
            "identity": {**bundle["identity"], "cutoff": cutoff}, "requestedFRCutoff": report["cutoff"],
            "frCheckpoint": checkpoint["assessmentId"], "disclosureIndexHash": bundle["indexHash"],
            "disclosureEvents": checkpoint["events"], "analyst": analyst, "reviewer": reviewer,
            "status": "AWAITING_REGISTERED_INDEPENDENT_REVIEW", "proposalScope": sorted(proposals),
            "proposals": proposals,
            "reviewRequirements": {"checks": sorted(worker.CHECKS), "exactProposalHash": True,
                                   "independentSignature": True, "registeredReviewerKey": True,
                                   "recordActualAcceptanceDate": True, "productionAuthority": False}}
