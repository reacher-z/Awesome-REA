#!/usr/bin/env python3
"""Curate shortlisted repositories into the Awesome-REA catalog with a provider-agnostic LLM agent.

Reads a shortlist produced by the discovery pipeline, fetches each candidate's README and
pinned head commit from the GitHub API, asks any of several LLM providers to decide keep-or-skip
and emit a catalog record, validates the answer against the curated-record rules in code, and
merges accepted records into data/tool-resources.json plus site/translations.zh-CN.json with the
shared strict_json parser. A --dry-run and a --selftest (offline, canned LLM answers) let the
merge path be exercised without touching the data files.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import strict_json

RESOURCE_FILE = 'data/tool-resources.json'
TRANSLATIONS_FILE = 'site/translations.zh-CN.json'
README_CHARS = 12000
GITHUB_API = 'https://api.github.com'
ANTHROPIC_URL = 'https://api.anthropic.com/v1/messages'
README_ACCEPT = 'application/vnd.github.raw+json'
USER_AGENT = 'awesome-rea-agent-curate'
KEBAB_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
# zh requirements must be positive statements; the disclaimer reviewer rejects these framings.
ZH_NEGATIVES = ('并非', '不是')

# Enumerations observed in data/tool-resources.json; keep in sync with scripts/validate.py.
CATEGORIES = (
    'reconstruction-cases', 'game-analysis', 'native-analysis', 'dynamic-analysis',
    'firmware', 'protocol-analysis', 'android', 'binary-libraries', 'binary-diffing',
    'web-analysis', 'webassembly', 'dotnet', 'jvm', 'javascript-electron',
    'agent-mcp', 'agent-workflows', 'learning', 'related-lists', 'community-integrations',
)
RELATIONSHIPS = ('independent-reconstruction', 'foundation', 'learning', 'independent-agent-integration', 'community-integration')
KINDS = ('case-study', 'tool', 'project', 'integration', 'collection', 'learning-resource', 'research', 'documentation')
CLASSES = ('game-dev', 'hardware', 'software', 'website', 'animation', 'mobile-app-dev', 'analysis', 'video', '3d-design')
TARGETS = ('game', 'app', 'binary', 'firmware', 'website', 'protocol')
RECONSTRUCTION_METHODS = ('static-recompilation', 'matching-decompilation', 'decompilation', 'engine-reimplementation', 'port', 'other')
FACETS = ('prerequisites', 'scope', 'limits', 'testing', 'license', 'attribution')
VERIFICATION = 'source-reviewed'
REQUIRED_FIELDS = ('id', 'name', 'url', 'category', 'relationship', 'kind', 'class', 'targets',
                   'description_en', 'description_zh', 'requirements', 'requirement_facets',
                   'requirements_zh', 'name_zh')
RECORD_FIELDS = ('id', 'name', 'url', 'category', 'relationship', 'kind', 'class', 'targets',
                 'reconstruction_method', 'description_en', 'description_zh', 'evidence_url',
                 'verified_at', 'added_at', 'verification', 'requirements', 'requirement_facets')
TRANSLATION_FIELDS = ('name', 'requirements')

CURATION_PROMPT = """You curate one candidate for the Awesome-REA catalog, a directory of reverse-engineering and reconstruction projects. Decide whether the candidate belongs, and if it does, emit the catalog record.

Candidate metadata (name, description, topics, stars, license) and the repository README follow at the end of this message.

Decision rules, applied in order:
1. The catalog only lists projects that reproduce a NAMED OBJECT: a rebuild, decompilation, recompilation, port or faithful recreation of one specific game, application, firmware, protocol, file format, or piece of hardware. Examples that belong: a decompilation of Super Mario 64, a reimplementation of the Game Boy firmware, a port of a named engine to a new platform.
2. REJECT general tools that are used to do such work but do not themselves reproduce a named object: CAD software, media players, frameworks, libraries, emulators with no named target, debuggers, decompilers, analysis toolkits. Reject them with a short reason.
3. If the README does not give enough evidence to fill every record field confidently, reject with a reason; never guess.

If you keep the candidate, output one JSON object with this exact shape (no markdown, no commentary):
{"keep": true,
 "record": {
   "id": "<unique kebab-case slug, lowercase letters digits hyphens only>",
   "name_zh": "<Chinese display name>",
   "name": "<Name>: <short English gloss> - the proper name, a colon, then what the project is",
   "url": "<the candidate url, verbatim>",
   "category": "<one of: %(categories)s>",
   "relationship": "<one of: %(relationships)s>",
   "kind": "<one of: %(kinds)s>",
   "class": "<one of: %(classes)s>",
   "targets": "<nonempty array from: %(targets)s>",
   "reconstruction_method": "<required when targets contains game; one of: %(methods)s>",
   "description_en": "<one or two sentences: what is reproduced, how, and what it runs on>",
   "description_zh": "<the same in Chinese, one or two sentences>",
   "requirements": "<English array of 2-4 nonempty strings: what a user needs to build/run/use it>",
   "requirement_facets": "<array of the same length as requirements, each one of: %(facets)s; label each item>",
   "requirements_zh": "<Chinese translations of requirements, same count, parallel to requirements>",
   "verification": "%(verification)s"
 }}

Record rules:
- "class" is the application domain of the REPRODUCED object (the game, app, firmware, protocol or format), never the domain of the project itself.
- "id" must not already exist in the catalog (a few recent examples of the style: %(id_examples)s); prefer <name>-case for case studies.
- "requirements_zh" items MUST be positive statements of what is needed. NEVER use negative or disclaimer phrasing such as 并非, 不是, 无法用于, 不能用于.
- No string may contain the ASCII apostrophe '%(apos)s'; write the Unicode right single quotation mark %(curly)s instead, or rephrase.
- Write descriptions and requirements from the README evidence only; do not invent versions, platforms or licenses.

If you reject the candidate, output exactly:
{"keep": false, "reason": "<one or two sentences, in English>"}

Return strictly one JSON object and nothing else.
""" % {
    'categories': ', '.join(CATEGORIES),
    'relationships': ', '.join(RELATIONSHIPS),
    'kinds': ', '.join(KINDS),
    'classes': ', '.join(CLASSES),
    'targets': ', '.join(TARGETS),
    'methods': ', '.join(RECONSTRUCTION_METHODS),
    'facets': ', '.join(FACETS),
    'verification': VERIFICATION,
    'id_examples': 'solid-exploration-case, rtl51-case, edict-quake-case',
    'apos': "'",
    'curly': '’',
}

PROVIDERS = (
    {'name': 'anthropic', 'key_env': 'ANTHROPIC_API_KEY', 'model_env': 'ANTHROPIC_MODEL', 'model': 'claude-sonnet-5-5'},
    {'name': 'openai', 'key_env': 'OPENAI_API_KEY', 'base_env': 'OPENAI_BASE_URL',
     'base': 'https://api.openai.com/v1', 'model_env': 'OPENAI_MODEL', 'model': 'gpt-5.1'},
    {'name': 'deepseek', 'key_env': 'DEEPSEEK_API_KEY', 'base': 'https://api.deepseek.com',
     'model_env': 'DEEPSEEK_MODEL', 'model': 'deepseek-chat'},
    {'name': 'zhipuai', 'key_env': 'ZHIPUAI_API_KEY', 'base': 'https://open.bigmodel.cn/api/paas/v4',
     'model_env': 'ZHIPUAI_MODEL', 'model': 'glm-4.6'},
)


def select_provider() -> dict | None:
    """First provider whose API key is present in the environment, or None."""
    for provider in PROVIDERS:
        if os.environ.get(provider['key_env']):
            return provider
    return None


def http_json(url: str, payload: dict, headers: dict, timeout: int) -> tuple[int, bytes]:
    request = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'),
                                     headers={'Content-Type': 'application/json', **headers}, method='POST')
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.status, response.read()


def call_anthropic(key: str, model: str, system: str, user: str, timeout: int) -> str:
    base = os.environ.get("ANTHROPIC_BASE_URL", ANTHROPIC_URL).rstrip("/")
    status, body = http_json(f"{base}/v1/messages" if not base.endswith("/v1/messages") else base,
                             {'model': model, 'max_tokens': 8000, 'system': system,
                              'messages': [{'role': 'user', 'content': user}]},
                             {'x-api-key': key, 'anthropic-version': '2023-06-01'}, timeout)
    if status != 200:
        raise RuntimeError(f'anthropic HTTP {status}')
    data = json.loads(body.decode('utf-8'))
    blocks = [block.get('text', '') for block in data.get('content', []) if block.get('type') == 'text']
    if not blocks:
        raise RuntimeError('anthropic response has no text block')
    return '\n'.join(blocks)


def call_openai_compatible(key: str, base: str, model: str, system: str, user: str, timeout: int) -> str:
    status, body = http_json(f'{base.rstrip("/")}/chat/completions',
                             {'model': model,
                              'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
                              'response_format': {'type': 'json_object'}},
                             {'Authorization': f'Bearer {key}'}, timeout)
    if status != 200:
        raise RuntimeError(f'{base} HTTP {status}')
    data = json.loads(body.decode('utf-8'))
    content = data.get('choices', [{}])[0].get('message', {}).get('content')
    if not content:
        raise RuntimeError('empty completion content')
    return content


def call_llm(provider: dict, system: str, user: str, timeout: int) -> str:
    key = os.environ[provider['key_env']]
    model = os.environ.get(provider['model_env'], provider['model'])
    if provider['name'] == 'anthropic':
        return call_anthropic(key, model, system, user, timeout)
    return call_openai_compatible(key, provider['base'], model, system, user, timeout)


def parse_llm_json(text: str) -> dict:
    """Parse the model answer, tolerating markdown fences and stray prose around the object."""
    cleaned = text.strip()
    if cleaned.startswith('```'):
        cleaned = re.sub(r'^```[a-zA-Z]*\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)
    try:
        return strict_json.loads(cleaned)
    except ValueError:
        start, end = cleaned.find('{'), cleaned.rfind('}')
        if start < 0 or end <= start:
            raise
        return strict_json.loads(cleaned[start:end + 1])


def github_request(url: str, token: str | None, accept: str, timeout: int) -> bytes:
    headers = {'User-Agent': USER_AGENT, 'Accept': accept}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def fetch_readme(full_name: str, token: str | None, timeout: int) -> tuple[str, str, str]:
    """Return (raw text truncated to README_CHARS, html_url, evidence_url pinned to the head commit)."""
    payload = json.loads(github_request(f'{GITHUB_API}/repos/{full_name}/readme', token,
                                        'application/vnd.github+json', timeout).decode('utf-8'))
    if payload.get('encoding') == 'base64' and payload.get('content'):
        raw = base64.b64decode(payload['content'])
    elif payload.get('download_url'):
        raw = github_request(payload['download_url'], None, 'text/plain', timeout)
    else:
        raise RuntimeError('readme metadata carried neither content nor download_url')
    text = raw.decode('utf-8', errors='replace')[:README_CHARS]
    html_url = payload.get('html_url') or f'https://github.com/{full_name}'
    return text, html_url, html_url


def pin_to_commit(html_url: str, sha: str) -> str:
    """Swap the branch in a github.com blob URL for the head commit SHA."""
    match = re.match(r'^(https://github\.com/[^/]+/[^/]+/blob/)([^/]+)/(.*)$', html_url)
    if not match:
        return html_url
    return f'{match.group(1)}{sha}/{match.group(3)}'


def fetch_head_sha(full_name: str, token: str | None, timeout: int) -> str | None:
    raw = github_request(f'{GITHUB_API}/repos/{full_name}/commits?per_page=1', token, 'application/json', timeout)
    commits = json.loads(raw.decode('utf-8'))
    if not commits:
        return None
    return commits[0].get('sha')


def text_errors(value, where: str) -> list[str]:
    """Shared text checks: ASCII apostrophes and zh negative phrasing are rejected."""
    errors = []
    if not isinstance(value, str) or not value.strip():
        return [f'{where}: must be a nonempty string']
    if "'" in value:
        errors.append(f"{where}: contains an ASCII apostrophe; use ’ instead")
    if 'zh' in where and any(negative in value for negative in ZH_NEGATIVES):
        errors.append(f'{where}: negative phrasing {" or ".join(ZH_NEGATIVES)} is not allowed')
    return errors


def validate_record(record, candidate: dict, existing_ids: set[str], run_ids: set[str]) -> tuple[dict, dict, list[str]]:
    """Check one LLM record against the catalog rules; return (clean record, translations entry, errors)."""
    errors: list[str] = []
    if not isinstance(record, dict):
        return {}, {}, ['record: expected an object']
    for field in REQUIRED_FIELDS:
        if field not in record:
            errors.append(f'record.{field}: missing required field')
    if errors:
        return {}, {}, errors
    identifier = record['id']
    if not isinstance(identifier, str) or not KEBAB_RE.fullmatch(identifier):
        errors.append(f'record.id: {identifier!r} is not kebab-case')
    elif identifier in existing_ids:
        errors.append(f'record.id: {identifier!r} already exists in the catalog')
    elif identifier in run_ids:
        errors.append(f'record.id: {identifier!r} was already kept in this run')
    if record['url'] != candidate['url']:
        errors.append(f"record.url: {record['url']!r} does not match the candidate url {candidate['url']!r}")
    if record['category'] not in CATEGORIES:
        errors.append(f"record.category: {record['category']!r} is not one of {', '.join(CATEGORIES)}")
    if record['relationship'] not in RELATIONSHIPS:
        errors.append(f"record.relationship: {record['relationship']!r} is not one of {', '.join(RELATIONSHIPS)}")
    if record['kind'] not in KINDS:
        errors.append(f"record.kind: {record['kind']!r} is not one of {', '.join(KINDS)}")
    if record['class'] not in CLASSES:
        errors.append(f"record.class: {record['class']!r} is not one of {', '.join(CLASSES)}")
    targets = record['targets']
    if not isinstance(targets, list) or not targets or not all(target in TARGETS for target in targets):
        errors.append(f"record.targets: must be a nonempty array from {', '.join(TARGETS)}")
    else:
        if 'game' in targets and (record.get('reconstruction_method') not in RECONSTRUCTION_METHODS):
            errors.append(f"record.reconstruction_method: required when targets contains game; "
                          f"use one of {', '.join(RECONSTRUCTION_METHODS)}")
        elif 'game' not in targets and 'reconstruction_method' in record and record['reconstruction_method'] not in RECONSTRUCTION_METHODS:
            errors.append(f"record.reconstruction_method: use one of {', '.join(RECONSTRUCTION_METHODS)}")
    if not isinstance(record['name'], str) or ': ' not in record['name']:
        errors.append('record.name: must be "<Name>: <short gloss>"')
    errors.extend(text_errors(record['name'], 'record.name'))
    errors.extend(text_errors(record['description_en'], 'record.description_en'))
    errors.extend(text_errors(record['description_zh'], 'record.description_zh'))
    errors.extend(text_errors(record.get('name_zh'), 'record.name_zh'))
    requirements = record['requirements']
    if not (isinstance(requirements, list) and 2 <= len(requirements) <= 4
            and all(isinstance(item, str) and item.strip() for item in requirements)):
        errors.append('record.requirements: must be 2-4 nonempty strings')
    requirements_zh = record.get('requirements_zh')
    if not (isinstance(requirements_zh, list) and requirements_zh
            and all(isinstance(item, str) and item.strip() for item in requirements_zh)):
        errors.append('record.requirements_zh: must be a nonempty list of nonempty strings')
    elif isinstance(requirements, list) and len(requirements_zh) != len(requirements):
        errors.append(f"record.requirements_zh: {len(requirements_zh)} items for {len(requirements)} English ones")
    else:
        for index, item in enumerate(requirements_zh):
            errors.extend(text_errors(item, f'record.requirements_zh[{index}]'))
    facets = record['requirement_facets']
    if not (isinstance(facets, list) and facets and all(facet in FACETS for facet in facets)):
        errors.append(f'record.requirement_facets: must be facet IDs from {", ".join(FACETS)}')
    elif isinstance(requirements, list) and len(facets) != len(requirements):
        errors.append(f"record.requirement_facets: {len(facets)} facets for {len(requirements)} requirements")
    if record.get('verification') != VERIFICATION:
        errors.append(f"record.verification: must be {VERIFICATION!r}")
    if errors:
        return {}, {}, errors
    zh_entry = {'name': record['name_zh'], 'requirements': list(requirements_zh)}
    # make_record_entry rebuilds the stored record from explicit fields, so the LLM-only
    # name_zh/requirements_zh keys never reach the catalog file.
    return record, zh_entry, []


def make_record_entry(record: dict, zh_entry: dict, evidence_url: str, today: str) -> tuple[dict, dict]:
    """Attach evidence and dates to the validated record and drop the LLM-only zh fields."""
    stored = {field: record[field] for field in
              ('id', 'name', 'url', 'category', 'relationship', 'kind', 'class') if field in record}
    if record.get('reconstruction_method') in RECONSTRUCTION_METHODS:
        stored['reconstruction_method'] = record['reconstruction_method']
    stored.update({'description_en': record['description_en'], 'description_zh': record['description_zh'],
                   'evidence_url': evidence_url, 'verified_at': today, 'added_at': today,
                   'verification': VERIFICATION, 'requirements': list(record['requirements']),
                   'requirement_facets': list(record['requirement_facets'])})
    return stored, dict(zh_entry)


def curate_candidate(candidate: dict, provider: dict | None, args, token: str | None,
                     existing_ids: set[str], run_ids: set[str], today: str) -> tuple[dict, dict, list[dict]]:
    """Return (kept entry or {}, skipped entry or {}, skipped entries list) for one candidate."""
    skipped: list[dict] = []
    url = candidate.get('url', '')

    def skip(reason: str) -> tuple[dict, dict, list[dict]]:
        entry = {'url': url, 'reason': reason}
        print(f'  skip {url}: {reason}', file=sys.stderr)
        return {}, {}, [entry]

    if provider is None:
        return skip('no agent credentials configured')

    try:
        readme_text, readme_html, _ = fetch_readme(candidate['full_name'], token, min(args.timeout, 60))
        sha = fetch_head_sha(candidate['full_name'], token, min(args.timeout, 60))
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError) as error:
        return skip(f'github fetch failed: {error}')
    evidence_url = pin_to_commit(readme_html, sha) if sha else readme_html

    metadata = {key: candidate.get(key) for key in ('name', 'description', 'topics', 'stars', 'license')}
    user = (f'Candidate: {json.dumps(metadata, ensure_ascii=False)}\n\n'
            f'README of {candidate["full_name"]}:\n\n{readme_text}')
    answer = None
    last_error = None
    for attempt in range(2):
        try:
            answer = parse_llm_json(call_llm(provider, CURATION_PROMPT, user, args.timeout))
            break
        except (RuntimeError, ValueError, KeyError, IndexError, json.JSONDecodeError) as error:
            last_error = error
            if attempt == 0:
                time.sleep(2)
    if answer is None:
        return skip(f'agent call failed after retry: {last_error}')

    if answer.get('keep') is not True:
        reason = answer.get('reason') if isinstance(answer.get('reason'), str) and answer['reason'].strip() else 'agent did not keep the candidate'
        return skip(reason)
    if 'record' not in answer:
        return skip('agent kept the candidate but returned no record')

    record, zh_entry, errors = validate_record(answer['record'], candidate, existing_ids, run_ids)
    if errors:
        return skip('record validation failed: ' + '; '.join(errors))
    run_ids.add(record['id'])
    stored, translation = make_record_entry(record, zh_entry, evidence_url, today)
    return ({'id': stored['id'], 'url': stored['url']}, {'id': stored['id'], 'record': stored, 'translation': translation}, [])


def write_documents(root: Path, records: list[dict], translations: dict) -> None:
    """Write both data files in the repository's formatting (indent 2, UTF-8, trailing newline)."""
    (root / RESOURCE_FILE).write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (root / TRANSLATIONS_FILE).write_text(json.dumps(translations, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def build_summary(kept: list[dict], skipped: list[dict], provider_name: str | None, model: str | None) -> str:
    """Markdown summary for $GITHUB_STEP_SUMMARY."""
    lines = ['## Agent curation', '']
    if not kept and not skipped:
        lines.append('Nothing to curate this round.')
        return '\n'.join(lines) + '\n'
    lines.append(f'provider: {provider_name or "none"}, model: {model or "none"}')
    if kept:
        lines.append('')
        lines.append('Kept:')
        lines.extend(f'- added [{entry["id"]}]({entry["url"]})' for entry in kept)
    if skipped:
        lines.append('')
        lines.append('Skipped:')
        lines.extend(f'- skipped `{entry["url"]}`: {entry["reason"]}' for entry in skipped)
    return '\n'.join(lines) + '\n'


def write_summary(path: str, text: str) -> None:
    if path == '-':
        sys.stdout.write(text)
    else:
        Path(path).write_text(text, encoding='utf-8')


SELFTEST_CANDIDATES = (
    {'lead_id': 'selftest-1', 'url': 'https://github.com/example/quake-c-port', 'name': 'example/quake-c-port',
     'full_name': 'example/quake-c-port', 'description': 'A C port of the Quake engine', 'stars': 42,
     'license': 'MIT', 'topics': ['quake', 'port'], 'kind_hint': None, 'homepage': None,
     'observed_at': '2026-12-09T00:00:00Z', 'sources': ['selftest']},
    {'lead_id': 'selftest-2', 'url': 'https://github.com/example/bad-tool', 'name': 'example/bad-tool',
     'full_name': 'example/bad-tool', 'description': 'A generic toolkit', 'stars': 7,
     'license': 'MIT', 'topics': [], 'kind_hint': None, 'homepage': None,
     'observed_at': '2026-12-09T00:00:00Z', 'sources': ['selftest']},
)

SELFTEST_ANSWERS = {
    'https://github.com/example/quake-c-port': """{"keep": true,
  "record": {"id": "selftest-quake-c-port-case", "name_zh": "Quake C 移植版", "name": "Quake C Port: a C port of the Quake engine",
    "url": "https://github.com/example/quake-c-port", "category": "reconstruction-cases",
    "relationship": "independent-reconstruction", "kind": "case-study", "class": "game-dev",
    "targets": ["game"], "reconstruction_method": "port",
    "description_en": "Ports the Quake engine to portable C so it builds and runs on modern desktops.",
    "description_zh": "把 Quake 引擎移植为可移植 C 代码，可在现代桌面系统上构建运行。",
    "requirements": ["A C99 toolchain and CMake 3.20 or newer.", "Original Quake game data placed in the id1 directory."],
    "requirement_facets": ["prerequisites", "prerequisites"],
    "requirements_zh": ["需要 C99 工具链与 CMake 3.20 或更新版本。", "需要把原版 Quake 游戏数据放到 id1 目录。"],
    "verification": "source-reviewed"}}""",
    'https://github.com/example/bad-tool': """{"keep": true,
  "record": {"id": "selftest-bad-tool", "name_zh": "坏工具", "name": "Bad Tool: it's a toolkit",
    "url": "https://github.com/example/bad-tool", "category": "reconstruction-cases",
    "relationship": "independent-reconstruction", "kind": "case-study", "class": "game-dev",
    "targets": ["game"], "reconstruction_method": "port",
    "description_en": "A generic toolkit.",
    "description_zh": "这是一个通用工具，并非某个具名对象的复现。",
    "requirements": ["Python 3.12.", "Nothing else."],
    "requirement_facets": ["prerequisites", "prerequisites"],
    "requirements_zh": ["需要 Python 3.12。", "不需要其他依赖。"],
    "verification": "source-reviewed"}}""",
}


def run_selftest(args) -> int:
    """Offline end-to-end pass over canned answers: valid record kept, invalid one skipped, no writes."""
    today = datetime.now(timezone.utc).date().isoformat()
    root = Path(args.root).resolve()
    records = strict_json.load_path(root / RESOURCE_FILE)
    translations = strict_json.load_path(root / TRANSLATIONS_FILE)
    existing_ids = {record['id'] for record in records}
    provider = {'name': 'selftest', 'key_env': 'SELFTEST', 'base': '', 'model': 'selftest-model'}

    failures: list[str] = []
    kept, run_ids = [], set()
    skipped: list[dict] = []
    originals = (call_llm, fetch_readme, fetch_head_sha)

    def fake_readme(full_name, token, timeout):
        html_url = f'https://github.com/{full_name}/blob/main/README.md'
        return f'README of {full_name} (canned selftest text).', html_url, html_url

    def fake_sha(full_name, token, timeout):
        return 'selftestsha0123456789'

    for candidate in SELFTEST_CANDIDATES:
        def fake_call(_provider, _system, _user, _timeout, _candidate=candidate):
            return SELFTEST_ANSWERS[_candidate['url']]

        globals()['call_llm'], globals()['fetch_readme'], globals()['fetch_head_sha'] = fake_call, fake_readme, fake_sha
        try:
            keep, merged, entries = curate_candidate(candidate, provider, args, None, existing_ids, run_ids, today)
        finally:
            globals()['call_llm'], globals()['fetch_readme'], globals()['fetch_head_sha'] = originals
        kept.append(keep)
        skipped.extend(entries)
        if merged:
            existing_ids.add(merged['id'])
            records.append(merged['record'])
            translations[merged['id']] = merged['translation']

    valid_kept = [entry for entry in kept if entry]
    if len(valid_kept) != 1 or valid_kept[0]['id'] != 'selftest-quake-c-port-case':
        failures.append(f'expected exactly the valid candidate kept, got {kept!r}')
    if [entry['url'] for entry in skipped] != ['https://github.com/example/bad-tool']:
        failures.append(f'expected the invalid candidate skipped, got {skipped!r}')
    else:
        reason = skipped[0]['reason']
        for marker in ("apostrophe", 'negative phrasing'):
            if marker not in reason:
                failures.append(f'skip reason does not mention {marker}: {reason}')
    stored = [record for record in records if record['id'] == 'selftest-quake-c-port-case']
    if not stored:
        failures.append('valid record was not appended to the in-memory document')
    elif stored[0].get('evidence_url') != 'https://github.com/example/quake-c-port/blob/selftestsha0123456789/README.md':
        failures.append(f"evidence_url not pinned as expected: {stored[0].get('evidence_url')!r}")
    if 'selftest-quake-c-port-case' not in translations:
        failures.append('zh translation entry missing')
    summary = build_summary([entry for entry in kept if entry], skipped, 'selftest', 'selftest-model')
    expected_line = '- added [selftest-quake-c-port-case](https://github.com/example/quake-c-port)'
    if expected_line not in summary:
        failures.append(f'summary is missing the kept line {expected_line!r}')
    if '- skipped `https://github.com/example/bad-tool`:' not in summary:
        failures.append('summary is missing the skipped line')
    if args.dry_run:
        print('selftest: dry-run, data files untouched')
    else:
        print('selftest: forcing dry-run so the data files stay untouched')
    if failures:
        for failure in failures:
            print(f'selftest FAIL: {failure}', file=sys.stderr)
        return 1
    print('selftest PASS: 1 kept, 1 skipped, merge path exercised without writing')
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--root', help='repository root containing data/ and site/')
    parser.add_argument('--shortlist', help='path to the pipeline shortlist JSON')
    parser.add_argument('--max', type=int, default=4, help='maximum candidates to curate (default 4)')
    parser.add_argument('--min-stars', type=int, default=1, help='drop candidates with fewer stars (default 1)')
    parser.add_argument('--token', default=None, help='GitHub token (default: GITHUB_TOKEN env)')
    parser.add_argument('--dry-run', action='store_true', help='report only; never write the data files')
    parser.add_argument('--report', default=None, help='write a JSON report to this path')
    parser.add_argument('--summary', default=None, help='write a Markdown summary to this path ("-" for stdout)')
    parser.add_argument('--timeout', type=int, default=600, help='per-call timeout in seconds (default 600)')
    parser.add_argument('--selftest', action='store_true', help='offline canned-answer test of parse/validate/merge')
    args = parser.parse_args()

    if args.selftest:
        if not args.root:
            parser.error('--selftest needs --root')
        args.dry_run = True
        return run_selftest(args)

    for required in ('--root', '--shortlist'):
        if not getattr(args, required.lstrip('-').replace('-', '_')):
            parser.error(f'{required} is required')

    root = Path(args.root).resolve()
    shortlist = strict_json.load_path(Path(args.shortlist))
    candidates = [entry for entry in shortlist.get('candidates', []) if entry.get('stars', 0) >= args.min_stars]
    candidates = candidates[:args.max]
    token = args.token or os.environ.get('GITHUB_TOKEN')
    today = datetime.now(timezone.utc).date().isoformat()

    records = strict_json.load_path(root / RESOURCE_FILE)
    translations = strict_json.load_path(root / TRANSLATIONS_FILE)
    existing_ids = {record['id'] for record in records}

    provider = select_provider()
    if provider is None:
        print('no agent credentials configured')
    else:
        print(f'provider={provider["name"]} model={provider["model"]}')

    kept: list[dict] = []
    skipped: list[dict] = []
    run_ids: set[str] = set()
    for candidate in candidates:
        keep, merged, entries = curate_candidate(candidate, provider, args, token, existing_ids, run_ids, today)
        skipped.extend(entries)
        if keep:
            existing_ids.add(keep['id'])
            records.append(merged['record'])
            translations[keep['id']] = merged['translation']
            kept.append(keep)

    report = {'kept': kept, 'skipped': skipped,
              'provider': provider['name'] if provider else None,
              'model': os.environ.get(provider['model_env'], provider['model']) if provider else None}
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if args.summary:
        write_summary(args.summary, build_summary(kept, skipped, report['provider'], report['model']))
    if not args.dry_run and kept:
        write_documents(root, records, translations)
    print(f'agent-curate: kept {len(kept)}, skipped {len(skipped)} of {len(candidates)} candidate(s), '
          f'provider={report["provider"]}, model={report["model"]}, dry_run={args.dry_run}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
