#!/usr/bin/env python3
"""Read-only purpose and research binding for the admitted TCB BANK dataset."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
import sqlite3

from vn30_company_assessment import ROOT, PURPOSE, digest, pinned, require, source_pin
from vn30_company_assessment_prepare import prepare_company
from vn30_score import Once, day, ticker

DIRECTORY = ROOT / 'outputs/vn30-rollout/acceptance/tcb-2026-11-30'
BINDING = DIRECTORY / 'TCB_COMPANY_ASSESSMENT_BINDING_AND_CA01_READINESS.json'
BINDING_HASH = '5187ecf2161b7ac22c6f7b7207a261d25ae3b079b571154d0f3a6025c399b662'


def prepare_tcb(args):
    require((ticker(args.ticker), day(args.cutoff)) == ('TCB', '2026-11-30'), 'COMPANY_TCB_EXACT_SCOPE')
    native = prepare_company(args)
    binding = json.loads(BINDING.read_bytes())['binding']
    require(digest(binding) == BINDING_HASH, 'COMPANY_TCB_BINDING_HASH')
    identity = binding['identity']
    require(all(native.get(key) == value for key, value in identity.items())
            and native['purpose'] == binding['purpose'] == PURPOSE, 'COMPANY_TCB_PURPOSE_AND_IDENTITY')
    data = binding['admittedDataset']
    receipt = json.loads(pinned(ROOT, data['receipt']))
    manifest = receipt['manifest']
    registration = json.loads(pinned(ROOT, data['registration']))
    require(receipt['id'] == data['id'] and digest(manifest) == receipt['datasetHash'] == data['hash']
            and manifest['identity'] == identity and manifest['purpose'] == PURPOSE
            and manifest['admissionPayloadHash'] == registration['payloadHash']
            and manifest['market'] == binding['market'] == registration['market']
            and manifest['share'] == registration['share']
            and manifest['knownAt'] == binding['datasetKnownAt']
            and manifest['historicalPitGranted'] is False and manifest['grantsScoring'] is False,
            'COMPANY_TCB_ADMITTED_DATASET_BINDING')
    for pin in (registration['ownerSource'], manifest['share']):
        pinned(ROOT, pin)
    research = binding['research']
    scorecard = json.loads(pinned(ROOT, research['payload']))
    owner = json.loads(pinned(ROOT, research['ownerAcceptance']))
    rubric_ids = {row['rubric'] for row in json.loads(pinned(ROOT, binding['matrix']))['rubrics']}
    rows = scorecard['rubrics']
    require(owner['status'] == 'ACCEPTED_RESEARCH_ONLY' and owner['result'] == research['payload']
            and owner['identity'] == scorecard['identity']
            and all(scorecard['identity'][key] == identity[key] for key in ('ticker', 'cutoff', 'sector', 'universe'))
            and digest(scorecard) == research['canonicalHash'] and research['coverage'] == scorecard['coverage']
            and research['reviewHash'] == scorecard['reviewHash']
            and len(rows) == len(rubric_ids) == 23 and rubric_ids == {row['id'] for row in rows}
            and {row['id']: digest(row) for row in rows} == research['rowHashes']
            and scorecard['researchScore'] is None and scorecard['formalScore'] is None,
            'COMPANY_TCB_ACCEPTED_RESEARCH_LINEAGE')
    dataset_row = next((row for row in native['inventory']['current_financial_dataset'] if row['id'] == data['id']), None)
    require(dataset_row is not None, 'COMPANY_TCB_LIVE_DATASET_REQUIRED')
    market = manifest['market']
    database = ROOT / 'data/vn30.sqlite'
    with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
        row = db.execute('SELECT body,body_hash FROM current_financial_dataset WHERE id=?', (data['id'],)).fetchone()
        require(row and sha256(row[0].encode()).hexdigest() == row[1] == dataset_row['sha256']
                and json.loads(row[0]) == {key: receipt[key] for key in ('id', 'datasetHash', 'manifest')},
                'COMPANY_TCB_LIVE_DATASET_HASH')
        for target in (data['id'], data['registration']['sha256'], *(fact['id'] for fact in manifest['facts'])):
            require(not db.execute("SELECT 1 FROM source_admission_event WHERE kind='REVOCATION' AND target_id=?",
                                   (target,)).fetchone(), 'COMPANY_TCB_ADMISSION_REVOKED')
        row = db.execute('SELECT market_id,raw_hash,provenance FROM market_boundary_ingest_link WHERE identity_key=? '
                         'AND NOT EXISTS (SELECT 1 FROM market_boundary_ingest_revocation WHERE identity_key=?)',
                         (market['identityKey'], market['identityKey'])).fetchone()
        require(row and row[:2] == (market['id'], market['rawHash']), 'COMPANY_TCB_LIVE_MARKET_REQUIRED')
        provenance = json.loads(row[2])
        row = db.execute('SELECT body,body_hash FROM market_boundary_record WHERE id=?', (market['id'],)).fetchone()
        require(row and row[1] == market['hash'], 'COMPANY_TCB_MARKET_HASH')
        sealed = json.loads(row[0])
        content_hash = sealed.pop('contentHash')
        [price] = sealed['body']['observations']
        require(digest(sealed) == content_hash == market['hash'] and sealed['id'] == market['id']
                and price['ticker'] == 'TCB' and price['exchange'] == 'HOSE'
                and price['securityId'] == identity['securityId'] and price['tradingDate'] == args.cutoff
                and (price['field'], price['adjustment'], price['unit']) == ('CLOSE', 'RAW', 'VND_PER_SHARE')
                and price['source']['hash'] == market['rawHash']
                and price['availableAt'] == provenance['canonicalAvailability'] == binding['marketAvailableAt']
                and price['availableAt'] <= manifest['knownAt']
                and provenance['originalReceivedAt'] == binding['marketOriginalReceivedAt']
                and provenance['historicalPIT'] is False, 'COMPANY_TCB_MARKET_SCOPE')
    return {**identity, 'purpose': PURPOSE, 'status': 'PURPOSE_BOUND_CA01_UNAVAILABLE',
            'bindingHash': BINDING_HASH, 'source': source_pin(BINDING), 'dataset': data,
            'researchCanonicalHash': research['canonicalHash'], 'coverage': research['coverage'],
            'marketOriginalReceivedAt': provenance['originalReceivedAt'], 'historicalPIT': False,
            'ca01Candidate': None, 'ca01CandidateHash': None,
            'blockers': ['NO_QUALIFIED_TCB_BANK_CA01_CANDIDATE_ROUTE'],
            'scoringAuthorized': False, 'publicationAuthorized': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--ticker', required=True, action=Once)
    parser.add_argument('--cutoff', required=True, action=Once)
    parser.add_argument('--universe-version', required=True, action=Once)
    try:
        result = prepare_tcb(parser.parse_args())
    except (ValueError, KeyError, OSError, sqlite3.Error) as error:
        result = {'status': 'BLOCKED', 'blockers': [str(error)]}
    print(json.dumps(result, indent=2))
    raise SystemExit(int(result['status'] == 'BLOCKED'))
