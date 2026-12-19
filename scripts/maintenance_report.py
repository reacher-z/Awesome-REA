#!/usr/bin/env python3
"""Compare two public catalog snapshots from the repository root. Write JSON to stdout."""
import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess

import strict_json


def git(*args):
    result = subprocess.run(['git', *args], capture_output=True, encoding='utf-8')
    if result.returncode:
        raise ValueError(result.stderr.strip() or 'Git could not read the requested revision')
    return result.stdout


def commit(ref):
    return git('rev-parse', '--verify', '--end-of-options', f'{ref}^{{commit}}').strip()


def records(revision, *files):
    indexed = {}
    for filename in files:
        source = f'{revision}:data/{filename}.json'
        rows = strict_json.loads(git('cat-file', 'blob', source))
        if not isinstance(rows, list):
            raise ValueError(f'{source}: expected a record list')
        for row in rows:
            key = row.get('id') if isinstance(row, dict) else None
            if not isinstance(key, str) or not key or key in indexed:
                raise ValueError(f'{source}: missing or duplicate record ID {key!r}')
            indexed[key] = row
    return indexed


def coverage(rows, curated):
    targets = Counter()
    categories = Counter()
    for key, row in rows.items():
        labels = row.get('targets')
        if not isinstance(labels, list) or not labels or not all(isinstance(label, str) and label for label in labels):
            raise ValueError(f'{key}: expected target labels')
        targets.update(set(labels))
        if curated:
            category = row.get('category')
            if not isinstance(category, str) or not category:
                raise ValueError(f'{key}: expected a category')
            categories[category] += 1
    result = {'records': len(rows), 'targets': targets}
    if curated:
        result['categories'] = categories
    return result


def compare(start, end, *files, curated=False):
    before = records(start, *files)
    after = records(end, *files)
    return {
        'from': coverage(before, curated),
        'to': coverage(after, curated),
        'changes': {
            'added': sorted(after.keys() - before.keys()),
            'removed': sorted(before.keys() - after.keys()),
            'modified': sorted(key for key in before.keys() & after.keys() if before[key] != after[key]),
        },
    }


def scan_count(revision):
    source = f'{revision}:data/source-index.json'
    index = strict_json.loads(git('cat-file', 'blob', source))
    if not isinstance(index, dict) or not isinstance(index.get('resources'), list):
        raise ValueError(f'{source}: expected a resources list')
    return len(index['resources'])


def link_status(path):
    report = strict_json.load_path(path)
    if not isinstance(report, dict) or not isinstance(report.get('finished_at'), str):
        raise ValueError('Expected a dated check_links.py report')
    if datetime.fromisoformat(report['finished_at']).tzinfo is None:
        raise ValueError('Expected a timestamp with a time zone')
    checked = report.get('checked')
    counts = report.get('counts')
    statuses = {'ok', 'dead', 'recorded-missing', 'reported-source-missing', 'inconclusive'}
    if (not isinstance(counts, dict) or counts.keys() != statuses or type(checked) is not int
            or any(type(n) is not int or n < 0 for n in counts.values()) or sum(counts.values()) != checked):
        raise ValueError('Expected check_links.py status counts totaling the number of checked URLs')
    return {'finished_at': report['finished_at'], 'checked': checked, 'counts': counts}


def corrections(path, start, end):
    """The editor selects correction PRs. Check their merge commits against the requested interval."""
    entries = strict_json.load_path(path)
    if not isinstance(entries, list) or not entries:
        raise ValueError('Expected a nonempty list of merged correction PRs')
    commits = set(git('rev-list', '--ancestry-path', f'{start}..{end}').splitlines())
    authors = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError('Expected a correction PR object')
        url = entry.get('url')
        merge = entry.get('mergeCommit')
        if not isinstance(url, str) or not re.fullmatch(r'https://github\.com/reacher-z/Awesome-REA/pull/[1-9][0-9]*', url):
            raise ValueError('Expected an Awesome-REA pull request URL')
        if (entry.get('state') != 'MERGED' or not isinstance(merge, dict)
                or not isinstance(merge.get('oid'), str) or merge['oid'] not in commits):
            raise ValueError(f'{url}: merge commit missing from the local interval')
        author = entry.get('author')
        login = author.get('login') if isinstance(author, dict) else None
        account = login.lower() if isinstance(login, str) and login.strip() else None
        if url in authors and authors[url] != account:
            raise ValueError(f'{url}: conflicting authors')
        authors[url] = account
    accounts = set(authors.values())
    return sorted(authors), 'unavailable' if None in accounts else len(accounts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('start', help='Earlier commit or release tag')
    parser.add_argument('end', help='Later commit or release tag')
    parser.add_argument('--link-report', type=Path, help='Dated JSON from scripts/check_links.py')
    parser.add_argument('--corrections', type=Path, help='Selected merged correction PRs in GitHub CLI JSON format')
    args = parser.parse_args()
    try:
        start, end = commit(args.start), commit(args.end)
        prs, accounts = corrections(args.corrections, start, end) if args.corrections else ('unavailable', 'unavailable')
        report = {
            'interval': {'from': start, 'to': end},
            'units': ('Record IDs per collection. Each target counts every matching record once. '
                      'Populations overlap. Unique project and person totals are unavailable.'),
            'curated': compare(start, end, 'rea-resources', 'tool-resources', curated=True),
            'papers': compare(start, end, 'papers'),
            'scan_records': {'from': scan_count(start), 'to': scan_count(end)},
            'correction_prs': prs,
            'correction_author_accounts': accounts,
            'link_check': link_status(args.link_report) if args.link_report else 'unavailable',
        }
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
