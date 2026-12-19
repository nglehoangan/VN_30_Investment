import json
import hashlib
import shutil
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "data/vn30.sqlite"
TEMP = Path(r"C:\Users\ANNGUY~1.HAR\AppData\Local\Temp\vcb-formal-disposable.sqlite")
RECEIPT = ROOT / "outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_DISPOSABLE_DATASET_REHEARSAL.json"


def main():
    if TEMP.exists():
        TEMP.unlink()

    source = sqlite3.connect(f"{LIVE.as_uri()}?mode=ro&immutable=1", uri=True)
    target = sqlite3.connect(TEMP)
    source.backup(target)
    source.close()

    migrations = (
        ROOT / "prisma/migrations/202611180001_current_financial_dataset_v1/migration.sql",
        ROOT / "prisma/migrations/202611180002_current_financial_enrichment_v1/migration.sql",
    )
    table_names = {
        row[0]
        for row in target.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    if "current_financial_raw" not in table_names:
        target.executescript(migrations[0].read_text(encoding="utf-8"))
    if "current_financial_enrichment" not in table_names:
        target.executescript(migrations[1].read_text(encoding="utf-8"))

    body = {
        "contract": "vn30-vcb-current-dataset-rehearsal-v1",
        "ticker": "VCB",
        "securityId": "32002fe9-b6cd-4760-91ba-8b7a59d4758e",
        "cutoff": "2026-11-30",
        "scope": "CONSOLIDATED",
        "status": "CANDIDATE_NOT_ADMITTED",
        "formalAdmissionGranted": False,
    }
    raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    body_hash = hashlib.sha256(raw).hexdigest()
    admission_id = "vcb-admission-rehearsal-" + body_hash[:16]
    dataset_id = "vcb-dataset-rehearsal-" + body_hash[:16]

    target.execute(
        "INSERT OR IGNORE INTO current_financial_admission "
        "(id,ticker,security_id,economic_cutoff,known_at,body,body_hash) "
        "VALUES(?,?,?,?,?,?,?)",
        (
            admission_id,
            "VCB",
            "32002fe9-b6cd-4760-91ba-8b7a59d4758e",
            "2026-11-30",
            "2026-12-19T07:25:00+07:00",
            json.dumps(body, ensure_ascii=False, sort_keys=True),
            body_hash,
        ),
    )
    target.execute(
        "INSERT OR IGNORE INTO current_financial_dataset "
        "(id,ticker,security_id,economic_cutoff,known_at,body,body_hash) "
        "VALUES(?,?,?,?,?,?,?)",
        (
            dataset_id,
            "VCB",
            "32002fe9-b6cd-4760-91ba-8b7a59d4758e",
            "2026-11-30",
            "2026-12-19T07:25:00+07:00",
            json.dumps(body, ensure_ascii=False, sort_keys=True),
            body_hash,
        ),
    )
    target.commit()

    integrity = target.execute("PRAGMA integrity_check").fetchone()[0]
    admissions = target.execute(
        "SELECT id,ticker,economic_cutoff FROM current_financial_admission WHERE ticker=?",
        ("VCB",),
    ).fetchall()
    datasets = target.execute(
        "SELECT id,ticker,economic_cutoff FROM current_financial_dataset WHERE ticker=?",
        ("VCB",),
    ).fetchall()
    target.close()

    receipt = {
        "contract": "vn30-vcb-disposable-dataset-rehearsal-v1",
        "status": "SCHEMA_REHEARSAL_PASS_NOT_FORMAL_ADMISSION",
        "liveDatabaseModified": False,
        "disposableDatabase": str(TEMP),
        "integrity": integrity,
        "admissions": admissions,
        "datasets": datasets,
        "formalAdmissionGranted": False,
        "scoringAuthorized": False,
        "publicationAuthorized": False,
    }
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    TEMP.unlink(missing_ok=True)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
