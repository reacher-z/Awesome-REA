#!/usr/bin/env python3
"""Collect one class-scoped discovery round into a local batch pool directory.

This is the scheduled lead ingest's collection stage without the commit: collect,
prepare against the current checkout, verify the batch schema, and copy the
selected batch into the pool directory the curation screen reads. The batch stays
outside the git tree, because lead batches enter the repository only through the
followed-source ingest workflow.

Usage:
    python3 scripts/collect_round_batch.py --pool .cache/class-scan-pool
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

WORKFLOW_PATH = ".github/workflows/class-curation.yml"


def run_collect(output_dir: Path) -> Path:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "collect_discovery_leads.py"),
         "collect", "--output", str(output_dir)],
        cwd=ROOT, capture_output=True, encoding="utf-8",
    )
    if result.returncode != 0:
        raise SystemExit(f"collect failed: {result.stderr[-2000:]}")
    candidates = output_dir / "candidates.json"
    if not candidates.is_file():
        raise SystemExit("collect produced no candidates.json")
    return candidates


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pool", type=Path, required=True,
                        help="pool directory the curation screen reads; kept out of git")
    parser.add_argument("--output-dir", type=Path, default=Path(".cache/class-curation"),
                        help="collector scratch directory")
    args = parser.parse_args()

    candidates = run_collect(ROOT / args.output_dir)
    collection = json.loads(candidates.read_text(encoding="utf-8"))

    run_id = os.environ.get("GITHUB_RUN_ID") or str(int(dt.datetime.now(dt.timezone.utc).timestamp()))
    provenance = {
        "repository": os.environ.get("GITHUB_REPOSITORY", "reacher-z/Awesome-REA"),
        "workflow_path": WORKFLOW_PATH,
        "run_id": int(run_id),
        "run_attempt": int(os.environ.get("GITHUB_RUN_ATTEMPT", "1")),
        "event": os.environ.get("GITHUB_EVENT_NAME", "manual"),
        "head_sha": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                   capture_output=True, encoding="utf-8").stdout.strip(),
        "registry_sha256": collection["registry_sha256"],
    }
    provenance_path = ROOT / args.output_dir / "provenance.json"
    provenance_path.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "collect_discovery_leads.py"), "prepare",
         "--collection", str(candidates), "--provenance", str(provenance_path)],
        cwd=ROOT, capture_output=True, encoding="utf-8",
    )
    if result.returncode != 0:
        raise SystemExit(f"prepare failed: {result.stderr[-2000:]}")
    prepared = json.loads(result.stdout.strip().splitlines()[-1])
    if prepared.get("status") != "selected" or not prepared.get("path"):
        print(json.dumps({"status": prepared.get("status", "unknown"),
                          "records": prepared.get("records", 0)}))
        return 0

    batch_rel = Path(prepared["path"])
    batch = ROOT / batch_rel
    if not batch.is_file():
        raise SystemExit(f"prepare named a missing batch: {batch_rel}")

    import discovery_leads as leads

    payload = json.loads(batch.read_text(encoding="utf-8"))
    bad = [lead["id"] for lead in payload.get("leads", []) if leads.lead_problems(lead)]
    if bad:
        raise SystemExit(f"batch failed the schema check for {len(bad)} leads: {bad[:5]}")

    month = batch_rel.parent.name
    name = batch_rel.name
    target = ROOT / args.pool / month
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(batch, target / name)
    print(json.dumps({"status": "selected", "records": prepared.get("records", 0),
                      "batch": str(batch_rel)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
