# Evidence levels (Level 0, Level 1, Level 2 and Unknown)

[简体中文](evidence-classes.zh-CN.md) · [Documentation](README.md)

The [curated classifier](../scripts/classify_evidence_classes.py) assigns levels from public evidence and writes them to [the curated evidence data](../data/evidence-classes.json) using `evidence-level-v1`.

## 1. Curated levels

| Level | Definition | Badge |
| --- | --- | --- |
| Level 0 | A manually reviewed, full computer-use environment for OSWorld-grade long-horizon tasks. | L0 |
| Level 1 | Reproduces the target enough to serve as a reinforcement-learning environment, short of long-horizon benchmark scope. | L1 |
| Level 2 | A reproduction without a usable environment. | L2 |
| Unknown | Notes only, missing code or usable documentation, or an unreadable source. | ? |

`evidence_class` stores `0`, `1`, `2` or `null`. Notes-only and unreadable sources both display as Unknown. The data preserves `unknown_reason` as `notes` or `unreadable`, respectively. The classifier writes a null `unknown_reason` for numeric levels. Notes-only records keep the status `observed`, and unreadable sources use `unknown`. The data also records `scope` and `runtime_status`.

The homepage supports filtering by evidence level. Level 0 and Level 1 entries can show a documented demo preview. When only a demo link is available, the card reads “Demo available · no screenshot”.

## 2. Curated signals

Only public content behind the entry URL is used (GitHub REST, GitLab REST or a page fetch):

| Signal | Meaning |
| --- | --- |
| `code` | The URL is a code repository, or the page links to one. |
| `docs` / `docs_full` | README or page text is at least 400 bytes; headings cover installation/build and usage. |
| `download` | Release **assets**, a direct executable artifact, or a package command that installs **the target software itself** (the package name must match the repository). |
| `download_links` | Concrete download links and install commands found in the README, linked documents such as `docs/INSTALL.md`, and the distribution pages the README points at. Project homepages alone do not count. |
| `demo` | A non-branding raster screenshot, video-platform link or demo/playable link. |

Not a download: a release tag without assets; a build dependency such as `pip install ninja` when the repository is `foo`.
Not a demo: logos, badges, chat invitations, progress charts or CI/release badges.

Decision order:

1. The source is unavailable or unreadable → Unknown (`unreadable`).
2. Code or usable documentation is missing → Unknown (`notes`).
3. Code and documentation are present, with a demo or download method missing → Level 2.
4. Code, documentation, demo and download method are present → Level 1, the automatic maximum.
5. Level 0 requires manual review of scope, target version and primary evidence and a `scope: full` entry in the [manual review file](../data/evidence-class-zero-reviews.json). The record must be a case study with code, documentation covering installation and usage, a download method and a demo. Case studies tagged Binary are ineligible.

## 3. Scan levels

The [scan classifier](../scripts/classify_scan_evidence.py) writes [the scan evidence data](../data/scan-evidence-classes.json) from the committed snapshot and public supplement batches. Scans use three buckets:

| Scan level | README signal |
| --- | --- |
| Level 1 | Installation and usage are both documented. |
| Level 2 | Usable documentation is present, with installation or usage guidance missing. |
| Unknown | Usable documentation is absent or the source is unreadable. The data preserves `unknown_reason`. |

## 4. Method and limits

- Read current distributions from the data files rather than copying them into prose:

  ```bash
  python3 - <<'PY'
  import collections, json
  curated = json.load(open('data/evidence-classes.json', encoding='utf-8'))
  scan = json.load(open('data/scan-evidence-classes.json', encoding='utf-8'))
  print('curated', curated['meta']['class_counts'], 'unknown', curated['meta']['unknown_count'])
  print('basis', collections.Counter(entry['basis'] for entry in curated['entries']))
  print('scan', scan['meta']['class_counts'], 'unknown', scan['meta']['unknown_count'])
  PY
  ```

- Level 0 is the intersection of `evidence_class == 0` and `scope: full` reviews.
- The GitHub token is sent only to `api.github.com`; cross-origin redirects strip the authorization header. Ordinary page fetches carry no token.
- Demo filtering removes logos, badges, QR codes, chat groups and sponsorship links.
- Preview images are selected by [`scripts/build_evidence_previews.py`](../scripts/build_evidence_previews.py) into [`data/evidence-previews.json`](../data/evidence-previews.json). [`scripts/fetch_previews.py`](../scripts/fetch_previews.py) fills `.cache/previews/` before the build, in this order: an image already cached, the copy awesomerea.org serves (named in `previews/sources.json`, checked against `build-manifest.json`), then the upstream host with three attempts, so an image the site serves stays on it when its host is slow; and `build_site.py` copies them into `previews/`; the page never hotlinks a third-party image. When Pillow is installed, as in the publication builds ([publish-requirements.txt](../scripts/publish-requirements.txt)), [`scripts/preview_thumbs.py`](../scripts/preview_thumbs.py) also writes a WebP thumbnail at most 480 px wide into `previews/thumbs/`. `/resources/` rows show it and link the full screenshot (a video still is shown without a link). An image that cannot be converted, or whose thumbnail would not be smaller, keeps its original, and the build prints the reason. The homepage and entry pages show the originals.
- The single-entry review helper is [`scripts/verify_evidence_entry.py`](../scripts/verify_evidence_entry.py).

## 5. Regeneration

```bash
python3 scripts/classify_evidence_classes.py            # use the local evidence cache
python3 scripts/classify_evidence_classes.py --fresh    # refetch everything
python3 scripts/classify_evidence_classes.py --ids <id,...> --merge  # classify new catalog records only
python3 scripts/classify_scan_evidence.py               # deterministic over the scan snapshot
python3 scripts/build_evidence_previews.py                  # keeps an existing preview when a run finds no media
python3 scripts/build_evidence_previews.py --drop-missing   # drops previews this run did not find
python3 scripts/fetch_previews.py
python3 scripts/build_site.py
python3 scripts/verify_evidence_entry.py <entry-url>
```

`build_site.py` merges `evidence_class`, `evidence_status`, `scope`, `runtime_status`, `evidence_review` and preview fields into `catalog.json` / `catalog-index.json`, writes the compact `scan-classes.json` for the repository view, and requires an evidence record for every curated entry. `/api/v1/resources.json`, its CSV twin and each entry's `record.json` carry `evidence_class`, `evidence_status`, `scope`, `preview_kind` and an absolute `preview_url`; API version 1.1.0 added them, as the last five CSV columns. The `/downloads/` bundle carries the same fields.
