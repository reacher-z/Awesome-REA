#!/usr/bin/env python3
"""Screen a class-scan pool into a shortlist for the curation agent or a human reviewer.

Mechanical filter only: this script never decides what gets curated. It removes leads that
cannot become a record (already curated, archived, forked, unlicensed, no traction, off-topic
or evasion tooling) and prints the survivors with the metadata a curator needs.

Usage:
  python3 scripts/screen_leads.py --root . --pool .cache/class-scan-pool \
      --output .cache/shortlist.json [--min-stars 1] [--limit 60]
"""
import argparse
import glob
import json
import os
import sys
from pathlib import Path

# Wording that marks a project as detection evasion, anti-analysis or piracy tooling, which the
# catalog does not carry regardless of quality.
BLOCKED_TERMS = (
    'anti-detect', 'antidetect', 'anti detect', 'undetected', 'bypass ban', 'ban bypass',
    'frida-server', 'magisk hide', 'root cloak', 'rootcloak', 'zygisk hide',
    'crack', 'keygen', 'warez', 'pirated', 'drm removal', 'drm bypass',
    'cheat', 'aimbot', 'esp hack', 'wallhack', 'game cheat',
)


def license_name(value):
    """The batch stores the SPDX id as a string; tolerate the GitHub API object shape too."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return value.get('spdx_id')
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True, help='curation worktree')
    parser.add_argument('--pool', type=Path, required=True, help='class-scan pool root')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--min-stars', type=int, default=1)
    parser.add_argument('--limit', type=int, default=60, help='keep at most this many candidates')
    parser.add_argument('--include-no-license', action='store_true')
    args = parser.parse_args()

    sys.path.insert(0, str(args.root / 'scripts'))
    import discovery_leads as dl

    # existing_keys() returns {'known': {key: reason}, 'records': n, 'bytes': n}; the keys are nested.
    known = dl.existing_keys(args.root)['known']
    known_keys = set(known)

    reasons = {}
    candidates = []
    seen = set()

    for path in sorted(glob.glob(str(args.pool / '*' / '*.json'))):
        batch = json.loads(Path(path).read_text(encoding='utf-8'))
        for lead in batch.get('leads', []):
            keys = dl.match_keys(lead) | seen
            if dl.match_keys(lead) & known_keys:
                reasons['already-curated'] = reasons.get('already-curated', 0) + 1
                continue
            if dl.match_keys(lead) & seen:
                reasons['duplicate-lead'] = reasons.get('duplicate-lead', 0) + 1
                continue
            seen |= dl.match_keys(lead)

            gh = lead.get('github') or {}
            if not gh:
                reasons['not-github'] = reasons.get('not-github', 0) + 1
                continue
            if gh.get('archived'):
                reasons['archived'] = reasons.get('archived', 0) + 1
                continue
            if gh.get('fork'):
                reasons['fork'] = reasons.get('fork', 0) + 1
                continue
            stars = gh.get('stars') or 0
            if stars < args.min_stars:
                reasons['low-stars'] = reasons.get('low-stars', 0) + 1
                continue
            spdx = license_name(gh.get('license'))
            if not args.include_no_license and (not spdx or spdx in ('NOASSERTION', 'NONE')):
                reasons['no-license'] = reasons.get('no-license', 0) + 1
                continue
            text = ' '.join(str(gh.get(k) or '') for k in ('full_name', 'description')).lower() \
                + ' ' + ' '.join(gh.get('topics') or []).lower() + ' ' + str(lead.get('name') or '').lower()
            if any(term in text for term in BLOCKED_TERMS):
                reasons['blocked-topic'] = reasons.get('blocked-topic', 0) + 1
                continue

            candidates.append({
                'lead_id': lead['id'],
                'url': lead['url'],
                'name': lead.get('name') or gh.get('full_name'),
                'full_name': gh.get('full_name'),
                'description': gh.get('description') or '',
                'stars': stars,
                'license': spdx,
                'pushed_at': gh.get('pushed_at'),
                'topics': gh.get('topics') or [],
                'kind_hint': lead.get('kind_hint'),
                'homepage': gh.get('homepage'),
                'observed_at': lead.get('observed_at'),
                'sources': [f"{item.get('source_id')}" for item in lead.get('listings', [])],
            })

    candidates.sort(key=lambda item: (-item['stars'], item['full_name'] or ''))
    kept = candidates[:args.limit]
    payload = {
        'generated_at': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),
        'pool_files': len(glob.glob(str(args.pool / '*' / '*.json'))),
        'eligible': len(candidates),
        'returned': len(kept),
        'rejected': reasons,
        'candidates': kept,
    }
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in payload.items() if k != 'candidates'}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
