"""Read-only ACB Company Assessment purpose binding and CA01 preparation."""
import hashlib
import json
import sqlite3
from contextlib import closing

from vn30_company_assessment import ROOT, PURPOSE, digest, pinned, require, source_pin

DIRECTORY = ROOT / 'docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30'
CANDIDATE = DIRECTORY / 'ACB_LIVE_DATASET_CA01_REVIEW_CANDIDATE.json'


def bind(rehearsal, inventory):
    saved = json.loads(CANDIDATE.read_bytes())
    packet = saved['candidate']
    binding = packet['admittedDatasetBinding']
    require({k: v for k, v in packet.items() if k != 'admittedDatasetBinding'} == rehearsal['candidate'],
            'COMPANY_BANK_RESEARCH_LEDGER_DRIFT')
    require(digest(packet) == saved['reviewRequest']['candidateHash'], 'COMPANY_BANK_CANDIDATE_HASH')
    data = json.loads(pinned(ROOT, binding['receipt']))
    registration = json.loads(pinned(ROOT, binding['consumerRegistration']))
    pinned(ROOT, binding['executable'])
    manifest = data['manifest']
    require(data['id'] == binding['id'] and digest(manifest) == data['datasetHash'] == binding['hash']
            and manifest['purpose'] == PURPOSE and manifest['identity'] == packet['identity']
            and manifest['admissionPayloadHash'] == registration['payloadHash'], 'COMPANY_BANK_PURPOSE_BINDING')
    require(len(manifest['facts']) == 14 and manifest['market'] == registration['market']
            and manifest['share'] == registration['share'], 'COMPANY_BANK_ADMITTED_INPUTS')
    expect = next((r for r in inventory.get('current_financial_dataset', []) if r['id'] == data['id']), None)
    require(expect is not None, 'COMPANY_BANK_LIVE_DATASET_MISSING')
    database = ROOT / 'data/vn30.sqlite'
    with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
        row = db.execute('SELECT body,body_hash FROM current_financial_dataset WHERE id=?', (data['id'],)).fetchone()
        require(row and hashlib.sha256(row[0].encode()).hexdigest() == row[1] == expect['sha256']
                and json.loads(row[0]) == {k: data[k] for k in ('id', 'datasetHash', 'manifest')},
                'COMPANY_BANK_LIVE_DATASET_HASH')
        market = manifest['market']
        link = db.execute('SELECT market_id,raw_hash FROM market_boundary_ingest_link WHERE identity_key=? AND NOT EXISTS '
                          '(SELECT 1 FROM market_boundary_ingest_revocation WHERE identity_key=?)',
                          (market['identityKey'], market['identityKey'])).fetchone()
        require(link == (market['id'], market['rawHash']), 'COMPANY_BANK_ACCEPTED_MARKET_LINK_REQUIRED')
        price = db.execute('SELECT body,body_hash FROM market_boundary_record WHERE id=?',(market['id'],)).fetchone()
        require(price and price[1] == market['hash'] and json.loads(price[0])['body']['observations'][0]['value'] == '19600',
                'COMPANY_BANK_MARKET_READBACK')
    return {'packet': packet, 'reviewRequest': saved['reviewRequest'], 'candidateSource': source_pin(CANDIDATE),
            'binding': binding}


def verify_ca01_owner(packet):
    from tools.scoring import vn30_company_assessment_release as release

    directory = ROOT / 'docs/fundamental-data-engine/acb-autonomous-production/2026-11-30'
    owner = directory / 'ACB_CA01_OWNER_APPROVAL.json'
    if not owner.is_file():
        return None
    proposal = json.loads((directory / 'ACB_CA01_REVIEW_CANDIDATE.json').read_bytes())
    review = proposal['review']
    reviewed = release.verify_review(packet, review, proposal['binding'])
    pin = source_pin(owner)
    release.verify_owner(pin, 'company-assessment-self-review-owner-v1',
                         release.review_policy_statement(packet, review), reviewed)
    return pin
