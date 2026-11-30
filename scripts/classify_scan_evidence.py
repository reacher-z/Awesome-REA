#!/usr/bin/env python3
"""Assign Level 1, Level 2 or Unknown to automatically scanned repositories.

The scan uses README size, heading count and section signals. Level 1
requires installation and usage guidance. Level 2 covers usable READMEs
missing either. Unknown covers notes-only and unreadable sources.

Usage:
    python3 scripts/classify_scan_evidence.py
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "data" / "source-index.json"
SUPPLEMENTS_PATH = ROOT / "data" / "source-supplements" / "index.json"
OUTPUT_PATH = ROOT / "data" / "scan-evidence-classes.json"
SPEC_VERSION = "scan-evidence-level-v1"
README_MIN_BYTES = 400
SECTION_SIGNALS = ("installation", "usage", "requirements", "examples", "license-section")


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def classify(record: dict) -> dict:
    """Return one scan entry; use the README evidence rubric."""
    signals = {str(value) for value in (record.get("readme_signals") or [])}
    bytes_count = record.get("readme_bytes")
    scanned = record.get("scan_status") == "readme-scanned" and isinstance(bytes_count, int)
    heading_count = record.get("readme_heading_count")
    heading_count = heading_count if isinstance(heading_count, int) else 0
    docs = scanned and bytes_count >= README_MIN_BYTES
    install = "installation" in signals
    usage = "usage" in signals
    signal_count = len(signals & set(SECTION_SIGNALS))
    docs_full = bool(docs and install and usage and (heading_count >= 4 or signal_count >= 3))

    if not scanned:
        evidence_class = None
        evidence_status = "unknown"
        unknown_reason = "unreadable"
        reason = "automated scan did not record a readable README"
    elif not docs:
        evidence_class = None
        evidence_status = "observed"
        unknown_reason = "notes"
        reason = "README is missing or shorter than the documentation threshold"
    elif not (install and usage):
        evidence_class = 2
        evidence_status = "observed"
        unknown_reason = None
        missing = " and ".join(name for name, present in (("installation", install), ("usage", usage)) if not present)
        reason = f"README documentation exists, but {missing} guidance was not found"
    else:
        evidence_class = 1
        evidence_status = "observed"
        unknown_reason = None
        reason = ("README documents installation and usage; release assets, demo media and "
                  "buildability were not observed by the scan")

    return {
        "id": record["id"],
        "full_name": record.get("full_name") or record.get("name") or record["id"],
        "url": record["url"],
        "evidence_class": evidence_class,
        "unknown_reason": unknown_reason,
        "basis": "scan-metadata",
        "signals": {
            "code": True,
            "code_basis": "repo",
            "docs": docs,
            "docs_bytes": bytes_count if isinstance(bytes_count, int) else None,
            "docs_full": docs_full,
            "install_documented": install,
            "usage_documented": usage,
            "requirements_documented": "requirements" in signals,
            "examples_documented": "examples" in signals,
            "license_section": "license-section" in signals,
            "readme_heading_count": heading_count,
            # Recorded as not observed rather than false: the scan never looked
            # for release assets or demo media.
            "demo": None,
            "download": None,
            "demo_observed": False,
            "download_observed": False,
        },
        "reason": reason,
        "observed_at": record.get("observed_at") or record.get("metadata_observed_at"),
        "evidence_status": evidence_status,
        # Reconstruction scope is not reviewed for automatically scanned entries.
        "scope": "unknown",
        "runtime_status": "not-run",
        "c0_candidate": False,
    }


def supplement_records() -> list[dict]:
    """Published public-cloud batches add scanned repositories beyond source-index.json."""
    if not SUPPLEMENTS_PATH.is_file():
        return []
    index = json.loads(SUPPLEMENTS_PATH.read_text(encoding="utf-8"))
    records = []
    for batch in index.get("batches") or []:
        path = SUPPLEMENTS_PATH.parent / f"{batch}.json"
        if not path.is_file():
            raise SystemExit(f"Missing source supplement: {path}")
        document = json.loads(path.read_text(encoding="utf-8"))
        if document.get("publication_status") != "ready":
            continue
        records.extend(document.get("resources") or [])
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()

    source = json.loads(args.source.read_text(encoding="utf-8"))
    records = source.get("resources")
    if not isinstance(records, list) or not records:
        raise SystemExit(f"{args.source} has no resource records")
    seen = {record.get("id") for record in records}
    for record in supplement_records():
        if record.get("scan_status") != "readme-scanned" or record.get("id") in seen:
            continue
        seen.add(record.get("id"))
        records.append(record)

    identifiers = [record.get("id") for record in records]
    if any(not isinstance(identifier, str) or not identifier for identifier in identifiers):
        raise SystemExit("Every scan record needs a nonempty string ID")
    if len(identifiers) != len(set(identifiers)):
        raise SystemExit("Scan record IDs must be unique")

    entries = [classify(record) for record in records]
    counts = {str(value): 0 for value in range(1, 3)}
    unknown = 0
    for entry in entries:
        if entry["evidence_class"] is None:
            unknown += 1
        else:
            counts[str(entry["evidence_class"])] += 1

    document = {
        "schema_version": 1,
        "meta": {
            "spec_version": SPEC_VERSION,
            "generated_at": now_utc(),
            "source": "data/source-index.json",
            "source_completed_at": source.get("meta", {}).get("completed_at"),
            "entry_count": len(entries),
            "class_counts": counts,
            "unknown_count": unknown,
            "method": ("Coarse documentation-evidence levels from the committed automated README scan. "
                       "The scan records README size, heading count and section signals."),
            "rubric": {
                "1": "README documents both installation and usage. Demo, release assets and buildability remain unobserved.",
                "2": "README documentation exists, but installation or usage guidance was not found.",
                "unknown": "Notes-only or unreadable source.",
            },
            "limits": [
                "Levels describe README documentation.",
                "Section signals come from README headings and keywords.",
                "The automated mapping assigns Level 1, Level 2 or unknown.",
            ],
        },
        "entries": entries,
    }
    args.output.write_text(json.dumps(document, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(entries)} scan evidence levels to {args.output.relative_to(ROOT)}")
    print("  " + ", ".join(f"Level {key}: {value}" for key, value in counts.items()) + f", Unknown: {unknown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
