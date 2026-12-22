"""Tests for the scheduled evidence-class refresh, preview sync, and failure tracking."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build_evidence_previews as previews  # noqa: E402
import classify_evidence_classes as ce  # noqa: E402
import ingest_discoveries  # noqa: E402


class SelectionTests(unittest.TestCase):
    def test_selects_missing_and_oldest_unreadable_while_preserving_level_zero_and_notes(self):
        catalog = [
            {'id': 'lvl0-unreadable'},
            {'id': 'notes-only'},
            {'id': 'unreadable-new'},
            {'id': 'unreadable-old'},
            {'id': 'missing-id'},
            {'id': 'already-ok'},
        ]
        c0_reviews = {'lvl0-unreadable': {'id': 'lvl0-unreadable', 'scope': 'full'}}
        document = {
            'entries': [
                {'id': 'lvl0-unreadable', 'evidence_class': 0, 'unknown_reason': None, 'checked_at': '2026-01-01T00:00:00Z'},
                {'id': 'notes-only', 'evidence_class': None, 'unknown_reason': 'notes', 'checked_at': '2026-01-01T00:00:00Z'},
                {'id': 'unreadable-new', 'evidence_class': None, 'unknown_reason': 'unreadable', 'checked_at': '2026-11-20T00:00:00Z'},
                {'id': 'unreadable-old', 'evidence_class': None, 'unknown_reason': 'unreadable', 'checked_at': '2026-10-01T00:00:00Z'},
                {'id': 'already-ok', 'evidence_class': 1, 'unknown_reason': None, 'checked_at': '2026-01-01T00:00:00Z'},
            ]
        }
        selected = ce.select_refresh_ids(document, catalog, c0_reviews, limit=2)
        self.assertEqual(selected, ['missing-id', 'unreadable-old'])

    def test_equivalent_levels_ignores_timestamps_but_detects_class_change(self):
        base = {'meta': {'generated_at': '2026-12-01T00:00:00Z'}, 'entries': [
            {'id': 'a', 'evidence_class': None, 'unknown_reason': 'unreadable', 'checked_at': '2026-12-01T00:00:00Z'}
        ]}
        same_level = {'meta': {'generated_at': '2026-12-10T00:00:00Z'}, 'entries': [
            {'id': 'a', 'evidence_class': None, 'unknown_reason': 'unreadable', 'checked_at': '2026-12-10T00:00:00Z'}
        ]}
        upgraded = {'meta': {'generated_at': '2026-12-10T00:00:00Z'}, 'entries': [
            {'id': 'a', 'evidence_class': 1, 'unknown_reason': None, 'checked_at': '2026-12-10T00:00:00Z'}
        ]}
        self.assertTrue(ce.equivalent_levels(json.dumps(same_level).encode(), json.dumps(base).encode()))
        self.assertFalse(ce.equivalent_levels(json.dumps(upgraded).encode(), json.dumps(base).encode()))


class PublishAndPreviewSyncTests(unittest.TestCase):
    ENVIRONMENT = {'GITHUB_REPOSITORY': 'o/r', 'GH_TOKEN': 'token', 'GITHUB_TOKEN': 'token',
                   'DEFAULT_BRANCH': 'main', 'GITHUB_REF': 'refs/heads/main', 'GITHUB_RUN_ID': '42'}

    def test_publish_nonempty_unreadable_workload_syncs_previews_and_dispatches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            old_doc = {
                'schema_version': 1,
                'meta': {'spec_version': 'evidence-level-v1', 'generated_at': '2026-12-01T00:00:00Z',
                         'entry_count': 2, 'class_counts': {'0': 1, '1': 0, '2': 0}, 'unknown_count': 1,
                         'c0_review_count': 1},
                'entries': [
                    {'id': 'lvl0-case', 'url': 'https://github.com/o/lvl0', 'evidence_class': 0,
                     'unknown_reason': None, 'checked_at': '2026-12-01T00:00:00Z'},
                    {'id': 'unreadable-case', 'url': 'https://github.com/o/unreadable', 'evidence_class': None,
                     'unknown_reason': 'unreadable', 'checked_at': '2026-12-01T00:00:00Z'},
                ],
            }
            new_doc = {
                'schema_version': 1,
                'meta': {'spec_version': 'evidence-level-v1', 'generated_at': '2026-12-10T00:00:00Z',
                         'entry_count': 2, 'class_counts': {'0': 1, '1': 1, '2': 0}, 'unknown_count': 0,
                         'c0_review_count': 1},
                'entries': [
                    {'id': 'lvl0-case', 'url': 'https://github.com/o/lvl0', 'evidence_class': 0,
                     'unknown_reason': None, 'checked_at': '2026-12-01T00:00:00Z'},
                    {'id': 'unreadable-case', 'url': 'https://github.com/o/unreadable', 'evidence_class': 1,
                     'unknown_reason': None, 'checked_at': '2026-12-10T00:00:00Z'},
                ],
            }
            ev_path = root / 'data/evidence-classes.json'
            prev_path = root / 'data/evidence-previews.json'
            ev_path.write_text(json.dumps(old_doc), encoding='utf-8')
            prev_path.write_text(json.dumps({
                'schema_version': 1,
                'meta': {'spec_version': 'evidence-preview-v1', 'entry_count': 1, 'class_entry_count': 1,
                         'class_counts': {'image': 1, 'video': 0}, 'missing_count': 0, 'missing': []},
                'entries': [{
                    'id': 'lvl0-case', 'image_url': 'https://example.com/a.png', 'kind': 'image',
                    'basis': 'readme-image', 'source_url': 'https://github.com/o/lvl0/blob/' + '1' * 40 + '/README.md',
                    'checked_at': '2026-12-01T00:00:00Z',
                }],
            }), encoding='utf-8')

            def fake_main():
                ev_path.write_text(json.dumps(new_doc), encoding='utf-8')

            def fake_collect(entry, _client, _fresh):
                if entry['id'] == 'unreadable-case':
                    return {
                        'image_url': 'https://example.com/b.png',
                        'kind': 'image',
                        'basis': 'readme-image',
                        'source_url': 'https://github.com/o/unreadable/blob/' + '2' * 40 + '/README.md',
                    }
                raise AssertionError(f'Unexpected preview collect for {entry["id"]}')

            fake_github = mock.MagicMock()
            fake_github.get.return_value = [{'number': 99}]
            fake_subprocess = mock.MagicMock()

            with (
                mock.patch.dict('os.environ', self.ENVIRONMENT),
                mock.patch.object(ce, 'ROOT', root),
                mock.patch.object(ce, 'OUTPUT_PATH', ev_path),
                mock.patch.object(previews, 'OUTPUT_PATH', prev_path),
                mock.patch.object(previews, 'collect', side_effect=fake_collect),
                mock.patch.object(ce, 'load_catalog', return_value=[{'id': 'lvl0-case'}, {'id': 'unreadable-case'}]),
                mock.patch.object(ce, 'load_c0_reviews', return_value={'lvl0-case': {'scope': 'full'}}),
                mock.patch.object(ce, 'main', side_effect=fake_main),
                mock.patch.object(ce, 'commit_evidence', return_value='deadbeef' * 5) as commit_mock,
                mock.patch.object(ingest_discoveries, 'refresh_tree', return_value='base' * 10),
                mock.patch.object(ingest_discoveries, 'run_validators') as run_val,
                mock.patch.object(ingest_discoveries, 'GitHub', return_value=fake_github),
                mock.patch.object(ingest_discoveries, 'wait_for_checks', return_value={'validate': ('completed', 'success'), 'review': ('completed', 'success')}),
                mock.patch.object(ingest_discoveries, 'wait_until_mergeable', return_value='clean'),
                mock.patch.object(ingest_discoveries, 'merge', return_value='merged123456'),
                mock.patch.object(ingest_discoveries, 'output') as out_mock,
                mock.patch.object(ingest_discoveries, 'step_summary'),
                mock.patch('subprocess.run', fake_subprocess),
            ):
                self.assertEqual(ce.publish(), 0)

            run_val.assert_called_once_with(root)
            committed_files = commit_mock.call_args[0][2]
            self.assertEqual(sorted(committed_files), ['data/evidence-classes.json', 'data/evidence-previews.json'])
            synced_prev = json.loads(committed_files['data/evidence-previews.json'].decode('utf-8'))
            self.assertEqual(synced_prev['meta']['class_entry_count'], 2)
            self.assertEqual([e['id'] for e in synced_prev['entries']], ['lvl0-case', 'unreadable-case'])
            out_mock.assert_any_call('status', 'merged')


class TrackerAndWorkflowTests(unittest.TestCase):
    def test_report_cli_accepts_evidence_classes_tracker(self):
        state = {'first_failure_at': 'a', 'first_run_url': 'u', 'last_failure_at': 'b', 'count': 1, 'failed_jobs': ['refresh']}
        body = ingest_discoveries.tracker_body('evidence-classes', state, {'refresh': 'failure'}, 'u', '2026-12-01T00:00:00Z', 'o/r')
        self.assertIn('| Evidence classes on main generated at | 2026-12-01T00:00:00Z |', body)
        self.assertIn('docs/automation.md#evidence-class-refresh', body)
        with (
            mock.patch.object(sys, 'argv', ['ingest_discoveries.py', 'report', '--tracker', 'evidence-classes', '--result', 'refresh=failure']),
            mock.patch.object(ingest_discoveries, 'report', return_value=0) as report_mock,
        ):
            self.assertEqual(ingest_discoveries.main(), 0)
        report_mock.assert_called_once_with('evidence-classes', {'refresh': 'failure'})

    def test_workflow_contract(self):
        text = (ROOT / '.github/workflows/evidence-classes.yml').read_text(encoding='utf-8')
        self.assertRegex(text, r"(?m)^    - cron: '\d+ \d+ \* \* 1'$")
        self.assertIn('run: python3 scripts/classify_evidence_classes.py publish', text)
        self.assertIn('--tracker evidence-classes --result "refresh=$REFRESH_RESULT"', text)
        self.assertIn('evidence-classes', ingest_discoveries.TRACKERS)
        minutes = int(re.search(r'(?m)^    timeout-minutes: (\d+)$', text)[1])
        self.assertGreaterEqual(minutes * 60, ingest_discoveries.JOB_SECONDS)
