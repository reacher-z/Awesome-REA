"""Compare committed catalogs independently of checkout state and optional evidence."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/maintenance_report.py'


class MaintenanceReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.root = Path(directory.name)
        data = cls.root / 'data'
        data.mkdir()

        def git(*args):
            env = {**os.environ, 'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'}
            return subprocess.run(['git', '-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid', *args],
                                  cwd=cls.root, env=env, capture_output=True, encoding='utf-8', check=True).stdout.strip()

        def snapshot(resources, tools, papers):
            for filename, records in [('rea-resources', resources), ('tool-resources', tools), ('papers', papers)]:
                (data / f'{filename}.json').write_text(json.dumps(records), encoding='utf-8')
            git('add', 'data')
            git('commit', '-qm', 'Update records')
            return git('rev-parse', 'HEAD')

        git('init', '-q')
        (data / 'source-index.json').write_text('{"resources": [{"id":"scan-1"}]}', encoding='utf-8')
        shared = {'id': 'shared', 'targets': ['app', 'game'], 'category': 'tools'}
        old = dict(shared, id='old')
        paper = {'id': 'paper', 'targets': ['app']}
        cls.start = snapshot([old, shared], [dict(shared, id='changed')], [paper, dict(paper, id='gone')])
        git('tag', '-a', 'previous', '-m', 'Earlier release')
        cls.end = snapshot([dict(shared, id='new')], [shared, dict(shared, id='changed', category='core')],
                           [dict(paper, title='Revised'), dict(paper, id='new-paper')])
        snapshot([shared], [shared], [])
        (data / 'rea-resources.json').write_text('invalid working copy', encoding='utf-8')

    def run_report(self, *args, success=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root, capture_output=True,
                                encoding='utf-8')
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('Traceback', result.stderr)
        return result.stderr

    def test_tags_and_ids_across_files(self):
        report = self.run_report('previous', self.end)
        self.assertEqual(report, self.run_report(self.start, self.end))
        self.assertEqual(report['interval'], {'from': self.start, 'to': self.end})
        self.assertEqual(report['curated']['changes'], {'added': ['new'], 'modified': ['changed'], 'removed': ['old']})
        self.assertEqual(report['papers']['changes'], {'added': ['new-paper'], 'modified': ['paper'], 'removed': ['gone']})
        self.assertEqual(report['curated']['to']['records'], 3)
        self.assertEqual(report['curated']['to']['targets'], {'app': 3, 'game': 3})
        self.assertEqual(report['curated']['from']['categories'], {'tools': 3})
        self.assertEqual(report['curated']['to']['categories'], {'core': 1, 'tools': 2})
        self.assertEqual(report['papers']['to']['targets'], {'app': 2})
        self.assertEqual(report['scan_records'], {'from': 1, 'to': 1})

    def test_missing_evidence_differs_from_no_changes(self):
        report = self.run_report(self.end, self.end)
        self.assertEqual(report['papers']['changes'], {'added': [], 'removed': [], 'modified': []})
        for field in ('link_check', 'correction_prs', 'correction_author_accounts'):
            self.assertEqual(report[field], 'unavailable')

    def test_invalid_refs_and_duplicate_ids_fail_without_a_partial_report(self):
        for ref in ('missing-tag', '--help', 'HEAD:data/papers.json', 'HEAD'):
            with self.subTest(ref=ref):
                self.run_report('--', 'previous', ref, success=False)

    def evidence(self, name, value):
        path = self.root / name
        path.write_text(json.dumps(value), encoding='utf-8')
        return str(path)

    def test_dated_link_status_keeps_inconclusive_separate(self):
        counts = {'dead': 0, 'ok': 2, 'inconclusive': 1, 'recorded-missing': 0, 'reported-source-missing': 0}
        status = {'finished_at': '2026-10-15T12:00:00Z', 'checked': 3, 'counts': counts}
        file = self.evidence('links.json', dict(status, results=[{'url': 'ignored'}]))
        self.assertEqual(self.run_report('previous', self.end, '--link-report', file)['link_check'], status)
        for invalid in (dict(status, checked=4), dict(status, finished_at='unknown'), dict(status, counts={})):
            self.run_report('previous', self.end, '--link-report', self.evidence('invalid.json', invalid), success=False)

    def test_corrections_require_merge_evidence_in_the_interval(self):
        url = 'https://github.com/reacher-z/Awesome-REA/pull/10'
        pr = {'url': url, 'state': 'MERGED', 'mergeCommit': {'oid': self.end}, 'author': {'login': 'fixture'}}
        file = self.evidence('prs.json', [pr, pr])
        report = self.run_report('previous', self.end, '--corrections', file)
        self.assertEqual(report['correction_prs'], [url])
        self.assertEqual(report['correction_author_accounts'], 1)
        missing = self.evidence('missing.json', [dict(pr, author=None)])
        self.assertEqual(self.run_report('previous', self.end, '--corrections', missing)['correction_author_accounts'],
                         'unavailable')
        for invalid in (dict(pr, mergeCommit=None), dict(pr, mergeCommit={'oid': self.start}),
                        dict(pr, url='invalid'), dict(pr, state='OPEN')):
            self.run_report('previous', self.end, '--corrections', self.evidence('bad.json', [invalid]), success=False)
