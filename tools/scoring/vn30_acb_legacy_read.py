"""Replay ACB's original CA03 contract from a recovered historical source tree."""
import json
from contextlib import closing
from pathlib import Path
import sys

# The deployment executes this adapter from the registered historical source tree.
sys.path.insert(0, str(Path.cwd()))
from tools.scoring import bank_company_publication as bank


def read(database):
    release, ca = bank.release, bank.ca
    restored, packet = bank.bank.check()
    original = release.json_pin(ca.source_pin(bank.bank.REGISTRATION))
    registered_db = original["payload"]["database"]
    # The retained source tree can bind the same DB with a symlink. Compare the
    # physical destination, then replay the original payload and its original hash.
    ca.require(Path(registered_db) == Path(database)
               and Path(restored["payload"]["database"]).resolve() == Path(registered_db),
               "COMPANY_DATABASE_SCOPE")
    normalized = {**restored["payload"], "database": registered_db}
    ca.require(normalized == original["payload"] and ca.digest(normalized) == original["payloadHash"],
               "COMPANY_BANK_SERVER_RELEASE_REGISTRATION_REQUIRED")
    approval = ca.source_pin(bank.CA03_AUTHORITY)
    authority = release.json_pin(approval)

    with closing(release.open_db(database)) as db:
        db.execute("BEGIN")
        card = bank.persisted(db, original, packet)
        subject = release.release_subject(card)
        bank.qualified_release(authority["qualifiedRelease"], subject, database)
        ca.require(authority["subject"] == subject and authority["permissions"] == ["READ", "PUBLISH"]
                   and authority["database"] == database, "COMPANY_PUBLICATION_SUBJECT_OR_PERMISSION")
        release.verify_owner(approval, "company-assessment-publication-owner-v1",
            f"Approve company assessment READ and PUBLISH {ca.digest(subject)} for "
            f"{ca.PURPOSE}; qualified release {authority['qualifiedRelease']['sha256']}",
            release.timestamp(card["calculatedAt"]))
        release.not_revoked(db, approval["sha256"], authority["qualifiedRelease"]["sha256"])
        rows = release.catalog_rows(db, card)
        envelope = release.publication_envelope(card, approval)
        ca.require(bool(rows) and rows[0] == release.catalog_tuple(card, envelope),
                   "COMPANY_ACTIVE_PUBLICATION_MISMATCH")
        return {"card": card, "publication": envelope, "publicationHash": ca.digest(envelope)}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1]), ensure_ascii=False))
