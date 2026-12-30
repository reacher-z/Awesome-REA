#!/usr/bin/env python3
"""Screen the committed discovery queue into a shortlist for curation.

Mechanical filter only: this script never decides what gets curated. It removes leads that
cannot become a record (already curated, archived, forked, unlicensed, no traction, off-topic
or evasion tooling) and prints the survivors with the metadata a curator needs.

Usage:
  python3 scripts/screen_leads.py --root . --output .cache/shortlist.json [--min-stars 1] [--limit 60]
"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import discovery_leads as dl
from discovery_classes import read_classes
from discovery_reviews import read_reviews
from source_scope import read_scope

# Wording that marks a project as detection evasion, anti-analysis or piracy tooling, which the
# catalog does not carry regardless of quality.
BLOCKED_TERMS = (
    'anti-detect', 'antidetect', 'anti detect', 'undetected', 'bypass ban', 'ban bypass',
    'frida-server', 'magisk hide', 'root cloak', 'rootcloak', 'zygisk hide',
    'crack', 'keygen', 'warez', 'pirated', 'drm removal', 'drm bypass',
    'cheat', 'aimbot', 'esp hack', 'wallhack', 'game cheat',
)

# Text cues that strongly indicate a specific reconstruction, decompilation or port project
# so case candidates rank ahead of high-star generic tools in the shortlist.
STRONG_RE = re.compile(
    r'\b(?:decompil\w*|recompil\w*|re-?implement\w*|reconstruct\w*|reverse[\s-]engineer\w*|clean[\s-]?room|disassembl\w*|port(?:ed)?\s+to)\b',
    re.I,
)


def license_name(value):
    """The batch stores the SPDX id as a string; tolerate the GitHub API object shape too."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return value.get('spdx_id')
    return None


def identifier_key(identifier: str) -> str:
    """Normalize a scan- or lead-prefixed registry key for matching against discovery leads."""
    return 'github:' + identifier.removeprefix('scan-') if identifier.startswith('scan-') else identifier


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True, help='curation worktree')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--min-stars', type=int, default=1)
    parser.add_argument('--limit', type=int, default=60, help='keep at most this many candidates')
    parser.add_argument('--include-no-license', action='store_true')
    parser.add_argument('--round-number', type=int, default=1, help='select the next window on repeated runs')
    parser.add_argument('--review-limit', type=int, default=4, help='candidates reviewed per round')
    args = parser.parse_args()
    if args.round_number < 1 or not 1 <= args.review_limit <= 40:
        parser.error('round number must be positive and review limit must be between 1 and 40')

    batches, problems = dl.load_batches(args.root)
    if problems:
        parser.exit(1, 'Invalid discovery queue: ' + '; '.join(problems[:3]) + '\n')

    known = dl.existing_keys(args.root, batches=[])['known']
    curated = {key for key, reason in known.items() if reason == 'already-curated'}
    excluded = {identifier_key(identifier) for identifier in read_scope(args.root)}
    review_excluded = {
        identifier_key(identifier)
        for identifier, entry in read_reviews(args.root).items()
        if isinstance(entry, dict) and entry.get('decision') in ('exclude', 'hold')
    }
    classes = read_classes(args.root)
    outside_data = {
        identifier_key(identifier)
        for identifier, entry in classes.items()
        if isinstance(entry, dict) and entry.get('decision') == 'outside'
    }
    data_marked = {
        identifier_key(identifier)
        for identifier, entry in classes.items()
        if isinstance(entry, dict) and entry.get('decision') == 'data'
    }

    reasons = {}
    scored_candidates = []
    seen = set()
    for batch in reversed(batches):
        for lead in batch['leads']:
            keys = dl.match_keys(lead)
            lead_keys = keys | ({lead['id']} if lead.get('id') else set())
            if keys & curated:
                reasons['already-curated'] = reasons.get('already-curated', 0) + 1
                continue
            if lead_keys & excluded:
                reasons['scope-excluded'] = reasons.get('scope-excluded', 0) + 1
                continue
            if lead_keys & review_excluded:
                reasons['review-excluded'] = reasons.get('review-excluded', 0) + 1
                continue
            if lead_keys & outside_data:
                reasons['outside-data'] = reasons.get('outside-data', 0) + 1
                continue
            if keys & seen:
                reasons['duplicate-lead'] = reasons.get('duplicate-lead', 0) + 1
                continue
            seen.update(keys)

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

            scored_candidates.append((
                (
                    bool(lead_keys & data_marked),
                    lead.get('kind_hint') == 'case-study',
                    bool(STRONG_RE.search(text)),
                    stars,
                ),
                {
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
                    'source_class': lead.get('class'),
                    'homepage': gh.get('homepage'),
                    'observed_at': lead.get('observed_at'),
                    'sources': [item['source_id'] for item in lead['listings']],
                },
            ))

    scored_candidates.sort(key=lambda pair: (-pair[0][0], -pair[0][1], -pair[0][2], -pair[0][3], pair[1]['full_name'] or ''))
    candidates = [candidate for _, candidate in scored_candidates]
    offset = (args.round_number - 1) * args.review_limit % max(1, len(candidates))
    kept = (candidates[offset:] + candidates[:offset])[:args.limit]
    payload = {
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'queue_batches': len(batches),
        'eligible': len(candidates),
        'returned': len(kept),
        'rejected': reasons,
        'candidates': kept,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in payload.items() if k != 'candidates'}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
