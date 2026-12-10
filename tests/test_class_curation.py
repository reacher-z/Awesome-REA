"""Regression checks for screening, agent curation, incremental merges and the workflow contract."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import agent_curate
import build_evidence_previews
import collect_platform_packages
import screen_leads
import strict_json


def github_lead(repo, identifier, stars, *, description='Project repository', kind_hint=None):
    return {
        'id': f'lead-{identifier}',
        'identity': f'github:{identifier}',
        'aliases': [f'gh:{repo.lower()}'],
        'name': repo,
        'url': f'https://github.com/{repo}',
        'kind_hint': kind_hint,
        'listings': [{'source_id': 'case-source'}],
        'github': {
            'full_name': repo,
            'stars': stars,
            'license': 'MIT',
            'description': description,
            'topics': [],
        },
    }


def make_candidate_answer(url='https://github.com/example/sample-case', *, identifier='sample-case',
                          targets=None, method='port', description_en=None, description_zh=None):
    record = {
        'id': identifier,
        'name_zh': '示例案例',
        'name': 'Sample Case: reconstructed sample target',
        'url': url,
        'category': 'reconstruction-cases',
        'relationship': 'independent-reconstruction',
        'kind': 'case-study',
        'class': 'game-dev',
        'targets': ['game'] if targets is None else targets,
        'description_en': description_en or 'Reconstructs the sample binary cleanly in C so it builds on modern desktops.',
        'description_zh': description_zh or '使用 C 语言干净重构示例程序，可在现代桌面系统上构建运行。',
        'requirements': ['A C compiler.', 'User-supplied data files.'],
        'requirement_facets': ['prerequisites', 'prerequisites'],
        'requirements_zh': ['需要 C 编译器。', '需要用户自备数据文件。'],
        'verification': 'source-reviewed',
    }
    if method is not None:
        record['reconstruction_method'] = method
    return {'keep': True, 'record': record}


class ClassCurationTests(unittest.TestCase):
    def test_screen_promotes_discovered_leads_but_skips_curated_and_excluded(self):
        queued = github_lead('example/queued', 1, 50)
        indexed = github_lead('example/indexed', 2, 70)
        curated = github_lead('example/curated', 3, 80)
        excluded = github_lead('example/excluded', 4, 90)
        known = {'github:1': 'already-lead', 'github:2': 'already-indexed',
                 'gh:example/curated': 'already-curated', 'github:4': 'already-indexed'}

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / '.cache' / 'shortlist.json'
            with (
                patch.object(sys, 'argv', ['screen_leads.py', '--root', str(root), '--output', str(output),
                                           '--round-number', '2', '--review-limit', '1']),
                patch.object(screen_leads.dl, 'load_batches',
                             return_value=([{'leads': [queued, indexed, curated, excluded]}], [])),
                patch.object(screen_leads.dl, 'existing_keys', return_value={'known': known}),
                patch.object(screen_leads, 'read_scope', return_value={'scan-4': {}}),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(screen_leads.main(), 0)
            result = json.loads(output.read_text(encoding='utf-8'))

        self.assertEqual([row['lead_id'] for row in result['candidates']], ['lead-1', 'lead-2'])
        self.assertEqual(result['rejected'], {'already-curated': 1, 'scope-excluded': 1})

    def test_screen_filters_reviews_outside_classes_and_prioritizes_cases(self):
        excluded_review = github_lead('example/rev-exclude', 10, 9999)
        held_scan = github_lead('example/scan-hold', 11, 8888)
        outside_lead = github_lead('example/outside-data', 12, 7777)
        plain_tool = github_lead('example/plain-tool', 13, 5000, description='Generic utility framework', kind_hint='tool')
        strong_cue = github_lead('example/strong-cue', 14, 5, description='Decompilation of Demo Engine', kind_hint='tool')
        case_hint = github_lead('example/case-hint', 15, 3, description='Clean engine rebuild', kind_hint='case-study')
        data_marked = github_lead('example/data-marked', 16, 2, description='Low star marked lead', kind_hint='project')

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            (root / 'data/discovery-reviews.json').write_text(json.dumps({
                'lead-10': {'decision': 'exclude'},
                'scan-11': {'decision': 'hold'},
                'lead-99': {'decision': 'promote'},
            }), encoding='utf-8')
            (root / 'data/discovery-classes.json').write_text(json.dumps({
                'lead-12': {'decision': 'outside'},
                'lead-16': {'decision': 'data', 'class': 'game-dev', 'reproduced': 'Sample'},
            }), encoding='utf-8')
            output = root / '.cache/shortlist.json'
            leads = [excluded_review, held_scan, outside_lead, plain_tool, strong_cue, case_hint, data_marked]
            with (
                patch.object(sys, 'argv', ['screen_leads.py', '--root', str(root), '--output', str(output)]),
                patch.object(screen_leads.dl, 'load_batches', return_value=([{'leads': leads}], [])),
                patch.object(screen_leads.dl, 'existing_keys', return_value={'known': {}}),
                patch.object(screen_leads, 'read_scope', return_value={}),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(screen_leads.main(), 0)
            result = json.loads(output.read_text(encoding='utf-8'))

        self.assertEqual([row['lead_id'] for row in result['candidates']],
                         ['lead-16', 'lead-15', 'lead-14', 'lead-13'])
        self.assertEqual(result['rejected'], {'review-excluded': 2, 'outside-data': 1})

    def test_curation_validates_written_records(self):
        root = Path(__file__).resolve().parents[1]
        with (
            patch.object(sys, 'argv', ['agent_curate.py', '--root', str(root), '--selftest']),
            redirect_stdout(io.StringIO()) as stdout,
            redirect_stderr(io.StringIO()) as stderr,
        ):
            status = agent_curate.main()
        self.assertEqual(status, 0, stdout.getvalue() + stderr.getvalue())
        self.assertIn('written record passed catalog validation', stdout.getvalue())

    def test_validate_record_and_catalog_checks_reject_invalid_fields(self):
        candidate = {
            'lead_id': 'lead-1',
            'url': 'https://github.com/example/sample-case',
            'full_name': 'example/sample-case',
            'name': 'example/sample-case',
            'description': 'Sample',
            'stars': 10,
            'license': 'MIT',
            'topics': [],
            'source_class': 'game-dev',
        }
        # Duplicate canonical URL against existing catalog (ignoring case/trailing slash).
        _, _, errors = agent_curate.validate_record(
            make_candidate_answer()['record'],
            candidate,
            existing_ids=set(),
            run_ids=set(),
            existing_urls={agent_curate.normalized_url('https://github.com/Example/Sample-Case/')},
        )
        self.assertTrue(any('canonical URL' in err for err in errors))

        # Duplicate targets.
        _, _, errors = agent_curate.validate_record(
            make_candidate_answer(targets=['game', 'game'])['record'],
            candidate,
            existing_ids=set(),
            run_ids=set(),
        )
        self.assertTrue(any('unique labels' in err for err in errors))

        # Mixed website + game targets route to Website section, which forbids reconstruction_method.
        _, _, errors = agent_curate.validate_record(
            make_candidate_answer(targets=['website', 'game'], method='port')['record'],
            candidate,
            existing_ids=set(),
            run_ids=set(),
        )
        self.assertTrue(any('Game' in err for err in errors))

        # Mixed website + game targets without reconstruction_method pass cleanly.
        clean, zh, errors = agent_curate.validate_record(
            make_candidate_answer(targets=['website', 'game'], method=None)['record'],
            candidate,
            existing_ids=set(),
            run_ids=set(),
        )
        self.assertEqual(errors, [])
        stored, _ = agent_curate.make_record_entry(clean, zh, candidate['url'] + '/blob/' + '1' * 40 + '/README.md', '2026-12-10')
        self.assertEqual(stored['targets'], ['website', 'game'])
        self.assertNotIn('reconstruction_method', stored)
        self.assertNotIn('added_at', stored)

        # Defensive phrasing in English description is rejected by curate_candidate.
        args = type('Args', (), {'timeout': 30})()
        defensive = json.dumps(make_candidate_answer(description_en='Reconstructs the game; this does not imply runtime verification.'))
        with (
            patch.object(agent_curate, 'fetch_readme', return_value=('README text', candidate['url'] + '/blob/' + 'a' * 40 + '/README.md')),
            patch.object(agent_curate, 'call_llm', return_value=defensive),
            redirect_stderr(io.StringIO()),
        ):
            keep, _, skipped = agent_curate.curate_candidate(
                candidate, {'name': 'openai', 'key_env': 'OPENAI_API_KEY', 'base': '', 'model': 'm'},
                args, None, set(), set(), '2026-12-10',
            )
        self.assertEqual(keep, {})
        self.assertEqual(len(skipped), 1)
        self.assertIn('defensive or disclaimer phrasing', skipped[0]['reason'])

    def test_main_continues_past_skipped_candidates_until_max(self):
        shortlist = {
            'candidates': [
                {'lead_id': f'lead-{i}', 'url': f'https://github.com/example/repo-{i}',
                 'name': f'example/repo-{i}', 'full_name': f'example/repo-{i}',
                 'description': 'desc', 'stars': 100 - i, 'license': 'MIT', 'topics': [], 'source_class': 'game-dev'}
                for i in range(1, 5)
            ]
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            (root / 'site').mkdir()
            (root / 'data/tool-resources.json').write_text('[]\n', encoding='utf-8')
            (root / 'data/rea-resources.json').write_text('[]\n', encoding='utf-8')
            (root / 'site/translations.zh-CN.json').write_text('{}\n', encoding='utf-8')
            shortlist_path = root / 'shortlist.json'
            shortlist_path.write_text(json.dumps(shortlist), encoding='utf-8')
            report_path = root / '.cache/nested/report.json'

            def fake_call(_provider, _system, user, _timeout):
                for idx in (1, 2):
                    if f'example/repo-{idx}' in user:
                        return json.dumps({'keep': False, 'reason': 'Generic tool.'})
                for idx in (3, 4):
                    if f'example/repo-{idx}' in user:
                        return json.dumps(make_candidate_answer(
                            url=f'https://github.com/example/repo-{idx}',
                            identifier=f'repo-{idx}-case',
                        ))
                raise AssertionError(user)

            with (
                patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}, clear=False),
                patch.object(agent_curate, 'fetch_readme', side_effect=lambda repo, *_: ('README', f'https://github.com/{repo}/blob/' + '2' * 40 + '/README.md')),
                patch.object(agent_curate, 'call_llm', side_effect=fake_call),
                patch.object(sys, 'argv', ['agent_curate.py', '--root', str(root), '--shortlist', str(shortlist_path),
                                           '--max', '2', '--report', str(report_path)]),
                redirect_stdout(io.StringIO()),
                redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(agent_curate.main(), 0)

            report = json.loads(report_path.read_text(encoding='utf-8'))
            written = strict_json.load_path(root / 'data/tool-resources.json')
            translations = strict_json.load_path(root / 'site/translations.zh-CN.json')

        self.assertEqual([item['id'] for item in report['kept']], ['repo-3-case', 'repo-4-case'])
        self.assertEqual(len(report['skipped']), 2)
        self.assertEqual([item['id'] for item in written], ['repo-3-case', 'repo-4-case'])
        self.assertEqual(sorted(translations), ['repo-3-case', 'repo-4-case'])

    def test_platform_packages_incremental_merge(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            rea_records = [{
                'id': 'old-app', 'name': 'Old App', 'url': 'https://github.com/example/old-app',
                'class': 'software', 'category': 'reconstruction-cases',
                'relationship': 'independent-reconstruction', 'kind': 'case-study',
            }]
            tool_records = [{
                'id': 'new-game', 'name': 'New Game', 'url': 'https://github.com/example/new-game',
                'class': 'game-dev', 'category': 'reconstruction-cases',
                'relationship': 'independent-reconstruction', 'kind': 'case-study',
            }]
            (root / 'data/rea-resources.json').write_text(json.dumps(rea_records), encoding='utf-8')
            (root / 'data/tool-resources.json').write_text(json.dumps(tool_records), encoding='utf-8')
            output = root / 'data/platform-packages.json'
            output.write_text(json.dumps({
                'schema_version': 1,
                'meta': {'spec_version': collect_platform_packages.SPEC_VERSION},
                'entries': [{
                    'id': 'old-app', 'name': 'Old App', 'url': 'https://github.com/example/old-app',
                    'class': 'software', 'repo': 'example/old-app', 'source': 'github-releases+readme',
                    'checked_at': '2026-12-01T00:00:00+00:00',
                    'platforms': {'windows': [{'label': 'old.zip', 'kind': 'release-asset', 'url': 'https://github.com/example/old-app/releases/download/v1/old.zip'}]},
                    'platform_keys': ['windows'], 'reason': 'ok',
                }],
            }), encoding='utf-8')

            fetched = []

            def fake_fetch(_client, slug, include_readme=False):
                fetched.append((slug, include_readme))
                return {
                    'fetched_at': '2026-12-10T00:00:00+00:00',
                    'release_scope': 'latest-stable',
                    'releases': [{'tag_name': 'v1.0', 'published_at': '2026-12-10T00:00:00Z', 'prerelease': False,
                                  'assets': [{'name': 'new-game-linux-x86_64.tar.gz',
                                              'url': 'https://github.com/example/new-game/releases/download/v1.0/new-game-linux-x86_64.tar.gz',
                                              'size': 50000}]}],
                }

            with (
                patch.object(collect_platform_packages, 'ROOT', root),
                patch.object(collect_platform_packages, 'CACHE_DIR', root / '.cache/platform-packages'),
                patch.object(collect_platform_packages, 'fetch_repo', side_effect=fake_fetch),
                patch.object(sys, 'argv', ['collect_platform_packages.py', '--ids', 'new-game',
                                           '--merge', '--output', str(output), '--token', 'test-token']),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(collect_platform_packages.main(), 0)

            doc = json.loads(output.read_text(encoding='utf-8'))

        self.assertEqual(fetched, [('example/new-game', False)])
        self.assertEqual(doc['meta']['entry_count'], 2)
        self.assertEqual([e['id'] for e in doc['entries']], ['old-app', 'new-game'])
        self.assertEqual(doc['meta']['platform_entry_counts']['windows'], 1)
        self.assertEqual(doc['meta']['platform_entry_counts']['linux'], 1)

    def test_evidence_previews_incremental_merge(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            classes_path = root / 'data/evidence-classes.json'
            classes_path.write_text(json.dumps({
                'entries': [
                    {'id': 'existing-preview', 'url': 'https://github.com/example/existing', 'evidence_class': 1},
                    {'id': 'added-preview', 'url': 'https://github.com/example/added', 'evidence_class': 1},
                    {'id': 'added-missing', 'url': 'https://github.com/example/missing', 'evidence_class': 0},
                    {'id': 'level-2-ignored', 'url': 'https://github.com/example/level2', 'evidence_class': 2},
                ]
            }), encoding='utf-8')
            output = root / 'data/evidence-previews.json'
            output.write_text(json.dumps({
                'schema_version': 1,
                'meta': {'missing': ['stale-removed-id']},
                'entries': [{
                    'id': 'existing-preview',
                    'image_url': 'https://example.com/existing.png',
                    'kind': 'image',
                    'basis': 'readme-image',
                    'source_url': 'https://github.com/example/existing/blob/' + '1' * 40 + '/README.md',
                    'checked_at': '2026-12-01T00:00:00+00:00',
                }],
            }), encoding='utf-8')

            collected = []

            def fake_collect(entry, _client, _fresh):
                collected.append(entry['id'])
                if entry['id'] == 'added-preview':
                    return {
                        'image_url': 'https://example.com/added.png',
                        'kind': 'image',
                        'basis': 'readme-image',
                        'source_url': 'https://github.com/example/added/blob/' + '2' * 40 + '/README.md',
                    }
                return None

            with (
                patch.object(build_evidence_previews, 'ROOT', root),
                patch.object(build_evidence_previews, 'CLASSES_PATH', classes_path),
                patch.object(build_evidence_previews, 'CACHE_DIR', root / '.cache/previews'),
                patch.object(build_evidence_previews, 'collect', side_effect=fake_collect),
                patch.object(sys, 'argv', ['build_evidence_previews.py', '--ids', 'added-preview,added-missing',
                                           '--merge', '--output', str(output), '--token', 'test-token']),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(build_evidence_previews.main(), 0)

            doc = json.loads(output.read_text(encoding='utf-8'))

        self.assertEqual(collected, ['added-preview', 'added-missing'])
        self.assertEqual(doc['meta']['class_entry_count'], 3)
        self.assertEqual(doc['meta']['entry_count'], 2)
        self.assertEqual(doc['meta']['missing'], ['added-missing'])
        self.assertEqual([e['id'] for e in doc['entries']], ['added-preview', 'existing-preview'])

    def test_class_curation_workflow_contract(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / '.github/workflows/class-curation.yml').read_text(encoding='utf-8')
        self.assertIn('CURATION_BRANCH: automation/class-curation', text)
        self.assertIn("':!data/platform-packages.json'", text)
        self.assertIn('git rebase "$base"', text)
        self.assertIn('git push --force-with-lease="refs/heads/$CURATION_BRANCH:$PENDING_SHA"', text)
        self.assertIn('python3 scripts/classify_evidence_classes.py --ids "$CURATED_IDS" --merge', text)
        self.assertIn('python3 scripts/collect_platform_packages.py --ids "$CURATED_IDS" --merge', text)
        self.assertIn('python3 scripts/build_evidence_previews.py --ids "$CURATED_IDS" --merge', text)
        self.assertIn('path: .cache/previews', text)
        self.assertIn('python3 scripts/build_production.py', text)
        self.assertIn('python3 -m compileall -q scripts tests', text)
        self.assertIn('data/platform-packages.json', text.split('git add -A --', 1)[1].split('git commit', 1)[0])
        self.assertIn('gh workflow run validate.yml --ref "$CURATION_BRANCH"', text)
        self.assertIn('gh workflow run review.yml --ref "$DEFAULT_BRANCH" -f "pr_number=$number" -f "head_sha=$head"', text)
        # Keep inputs/secrets out of shell interpolation inside run: blocks.
        in_run = False
        for line in text.splitlines():
            stripped = line.lstrip()
            if stripped.startswith('run:'):
                in_run = stripped == 'run: |' or stripped == 'run: >-'
                self.assertNotIn('${{', line)
            elif in_run:
                if line and len(line) - len(stripped) <= 8:
                    in_run = False
                else:
                    self.assertNotIn('${{', line)
