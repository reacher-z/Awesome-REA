# Collection roadmap

Awesome Reverse Engineering Anything is a resource collection for reverse-engineering projects, tools, case studies, integrations, and references across websites, games, apps, native binaries, firmware, and communication protocols.

## Collection priorities

1. Expand useful projects and cases in each target area, with original links and concise descriptions.
2. Keep resource types distinct from target areas so readers can browse either way.
3. Review promising entries from the larger repository index and promote them into the curated collection when their descriptions and relevance have been checked.
4. Maintain English and Chinese entry points, searchable metadata, and consistent categories.
5. Correct outdated names, redirects, licenses, and release requirements; archive superseded entries when they no longer help readers.

## Maintenance

Pull requests and source scans support collection upkeep. Automatic checks cover schema, duplicates, link shape, generated documentation, and site builds. Editorial decisions about relevance and claims remain with maintainers.

Track category coverage, useful additions, accepted corrections, contributors, and unresolved broken links. Stars are a visibility measure, and the target is 10,000 Stars.

### Compare two releases

At each release, compare its catalog with the previous release. Run this command at the repository root with both tags available locally. Two commit IDs also work.

```sh
python3 scripts/maintenance_report.py v0.11.0 v0.12.0
```

The JSON report identifies both commits. It compares the two snapshots by stable ID, combining the two curated resource files before counting additions, removals and edits. Moving an unchanged record between files preserves its ID. A change to any field in a shared record counts as one edit. The report covers the source records in those files and `data/papers.json`. Separate translation and repository metadata files fall outside this comparison.

Read each collection separately. One record can match several targets and counts once in each. The curated category counts, paper counts and automated scan totals describe overlapping populations. Adding them would overcount projects.

Two optional inputs document maintenance activity. Keep the input files and their public source links with the report for reproduction. Omitted evidence appears as `unavailable`.

- For an accepted correction, review the merged PR and export its public metadata with `gh pr view NUMBER --repo reacher-z/Awesome-REA --json url,state,mergeCommit,author --jq '[.]' > corrections.json`. Combine selected corrections into one JSON array and pass `--corrections corrections.json`. The command checks the merge commits against local history after the first revision through the second. Fetch the intervening history in a shallow clone. The report lists those PR links and counts distinct author accounts for that selection. A missing author makes the account count unavailable.
- Pass `--link-report link-check-report.json` from a public [Source links run](https://github.com/reacher-z/Awesome-REA/actions/workflows/links.yml) or `python3 scripts/check_links.py --json link-check-report.json`. The timestamp dates the check. Read confirmed dead URLs separately from inconclusive requests and the two case-ledger missing-link categories.

## Scope

The primary deliverables are the collection, its README, its data, and its browsing website. Supporting documentation explains catalog maintenance, source records, and publication. The [documentation index](README.md) lists each guide with its language and status, including the dated launch-research notes (Chinese).
