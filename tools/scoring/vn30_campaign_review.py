"""Consolidate existing WR01 v2 rubric proposals and ingest independent review."""
from pathlib import Path
from tempfile import NamedTemporaryFile
import json
import os
from zipfile import ZIP_DEFLATED, ZipFile
from types import SimpleNamespace

from control import Rollout, atomic, digest, pinned, read
from tools.maintenance.campaign_retention import isolated_store
from tools.maintenance.common import sha256_file
from tools.scoring.delegated_approval import require, verify_signature
from tools.scoring import vn30_research_worker as worker

ACCEPTED = 'ACCEPTED_WITH_LIMITATIONS'
CHALLENGES = {'REJECTED', 'REVISION_REQUIRED'}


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
        require(set(row) == {'proposalHash', 'disposition', 'checks', 'blockers'} and
                row['proposalHash'] in proposals, 'CAMPAIGN_REVIEW_PROPOSAL_BINDING')
        proposal = proposals[row['proposalHash']]
        require(proposal['rubric'] == rubric and
                proposal['receipt']['status'] == 'NATIVE_PROPOSED_NUMERIC' and
                set(row['checks']) == worker.CHECKS and
                all(worker.qualified(check, set(proposal['evidence'])) for check in row['checks'].values()) and
                isinstance(row['blockers'], list), 'CAMPAIGN_REVIEW_CHECKS_REQUIRED')
        require((row['disposition'] == ACCEPTED and not row['blockers']) or
                (row['disposition'] in CHALLENGES and row['blockers'] and
                 all(worker.text(blocker) for blocker in row['blockers'])), 'CAMPAIGN_REVIEW_DISPOSITION')
    return body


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
        rows[rubric] = {'weight': rule['maximum'], 'proposalHash': selected.get(rubric),
                        'nativeStatus': receipt.get('status', 'AWAITING_ANALYST'),
                        'points': output.get('points'), 'band': output.get('band'),
                        'route': output.get('route'), 'review': reviews.get(rubric)}
    numeric = [row for row in rows.values() if row['points'] is not None]
    accepted = [row for row in numeric if (row['review'] or {}).get('disposition') == ACCEPTED]
    weight = sum(row['weight'] for row in numeric)
    complete = len(accepted) == len(matrix)
    return {'contract': 'vn30-wr01-campaign-scorecard-v2', 'authorization': pin, 'identity': grant['identity'],
            'status': 'ACCEPTED_RESEARCH_ONLY' if complete else 'PARTIAL_PROPOSALS_ONLY',
            'rows': rows, 'proposedPoints': sum(row['points'] for row in numeric),
            'proposedRatedWeight': weight, 'openWeight': sum(row['weight'] for row in rows.values()) - weight,
            'genuineNRWeight': 0, 'acceptedPoints': sum(row['points'] for row in accepted),
            'acceptedWeight': sum(row['weight'] for row in accepted),
            'fullResearchScore': sum(row['points'] for row in accepted) if complete else None,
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
                if rubric in state['selected'] and proposals[state['selected'][rubric]]['receipt']['status'] == 'NATIVE_PROPOSED_NUMERIC':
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
