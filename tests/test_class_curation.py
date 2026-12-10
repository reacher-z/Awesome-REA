"""Regression checks for screening the committed discovery queue."""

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
import screen_leads


def github_lead(repo, identifier, stars):
    return {
        'id': f'lead-{identifier}',
        'identity': f'github:{identifier}',
        'aliases': [f'gh:{repo}'],
        'name': repo,
        'url': f'https://github.com/{repo}',
        'listings': [{'source_id': 'case-source'}],
        'github': {'full_name': repo, 'stars': stars, 'license': 'MIT'},
    }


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
