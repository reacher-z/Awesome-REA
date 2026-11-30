"""The All-view overview: class totals, evidence splits and selectable rows."""
import re
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'tests'))
from build_home import _overview, evidence_bucket
from test_case_pages import resource


class OverviewTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            resource('game-full', **{'class': 'game'}, evidence_class=0, evidence_status='observed'),
            resource('game-partial', **{'class': 'game'}, evidence_class=1, evidence_status='observed'),
            resource('game-notes', **{'class': 'game'}, evidence_class=None, evidence_status='observed'),
            resource('website-docs', targets=['website'], **{'class': 'website'}, evidence_class=2, evidence_status='observed'),
            resource('software-gone', **{'class': 'software'}, evidence_class=None, evidence_status='unknown'),
        ]
        # A benchmark paper is a classed record that is not a catalog resource.
        self.papers = [
            {'id': 'paper-game-benchmark', 'name': 'Benchmark', 'name_zh': '基准', 'class': 'game', 'kind': 'research',
             'targets': ['game'], 'url': 'https://example.org/benchmark', 'verified_at': '2026-10-17'},
        ]

    def test_evidence_bucket_separates_unreadable_and_unclassified_records(self):
        self.assertEqual(evidence_bucket(self.records[0]), '0')
        self.assertEqual(evidence_bucket(self.records[3]), '2')
        self.assertEqual(evidence_bucket(self.records[2]), 'unknown')
        self.assertEqual(evidence_bucket(self.records[4]), 'unknown')
        self.assertEqual(evidence_bucket(self.papers[0]), 'unclassified')

    def test_overview_counts_classes_and_evidence_splits(self):
        html = _overview(self.records, self.papers, 'en')
        self.assertEqual(re.findall(r'data-overview-row="(\w+)"', html), ['website', 'software', 'game'])
        self.assertEqual(re.findall(r'class="ov-share">([^<]+)</span><span class="ov-count">(\d+)', html),
                         [('16.7%', '1'), ('16.7%', '1'), ('66.7%', '4')])
        self.assertEqual(re.findall(r'aria-label="([^"]+data points[^"]*)"', html), [
            'Website: 1 data points. L0 0, L1 0, L2 1, ? 0',
            'Software: 1 data points. L0 0, L1 0, L2 0, ? 1',
            'Game: 4 data points. L0 1, L1 1, L2 0, ? 1',
        ])
        widths = re.findall(r'ov-seg-(\w+)" data-w="([^"]+)" data-class="(\w+)"', html)
        self.assertEqual([(bucket, float(width), key) for bucket, width, key in widths], [
            ('2', 25.0, 'website'), ('unknown', 25.0, 'software'), ('0', 25.0, 'game'), ('1', 25.0, 'game'),
            ('unknown', 25.0, 'game'), ('unclassified', 25.0, 'game'),
        ])
        self.assertNotIn(' style=', html)

    def test_details_show_every_evidence_bucket(self):
        html = _overview(self.records, self.papers, 'en')
        self.assertEqual(re.findall(r'data-overview-detail="(\w+)"( hidden)?>', html),
                         [('website', ''), ('software', ' hidden'), ('game', ' hidden')])
        for label in ('full computer-use environment for long-horizon tasks', 'reinforcement-learning environment',
                      'reproduction without a usable environment', 'notes only or source unreadable',
                      'benchmark &amp; dataset papers'):
            self.assertIn(f'<span class="od-label">{label}</span>', html)
        self.assertIn(
            '<span class="od-name">–</span><span class="od-label">benchmark &amp; dataset papers</span>'
            '<span class="od-count">1</span><span class="od-pct">25.0%</span>', html,
        )

    def test_first_class_is_selected_and_chinese_copy_is_localized(self):
        html = _overview(self.records, self.papers, 'zh')
        self.assertEqual(re.findall(r'data-overview-tile="(\w+)" aria-controls="overview-detail-\w+" aria-pressed="(true|false)"', html),
                         [('website', 'true'), ('software', 'false'), ('game', 'false')])
        self.assertIn('<span class="ov-label">软件</span>', html)
        self.assertIn('数据点', html)
        self.assertIn('基准与数据集论文', html)

    def test_classes_at_two_percent_fold_into_one_final_row(self):
        html = _overview([self.records[4]] * 2 + [self.records[1]] * 97 + [self.records[3]], [], 'en')
        self.assertEqual(re.findall(r'data-overview-row="(\w+)"', html), ['game', 'other'])
        self.assertIn('<span class="ov-label">Other classes</span>', html)
        self.assertIn('aria-label="Other classes: 3 data points. L0 0, L1 0, L2 1, ? 2"', html)
        self.assertIn('ov-seg-2" data-w="2.000000" data-class="other"', html)

    def test_one_of_sixty_records_folds(self):
        html = _overview([self.records[0]] * 59 + [self.records[3]], [], 'zh')
        self.assertEqual(re.findall(r'data-overview-row="(\w+)"', html), ['game', 'other'])
        self.assertIn('<span class="ov-label">其他类别</span>', html)
        self.assertIn('<span class="ov-share">1.7%</span><span class="ov-count">1</span>', html)

    def test_no_classed_records_render_nothing(self):
        self.assertEqual(_overview([], [], 'en'), '')
        self.assertEqual(_overview([resource('utility', kind='tool', targets=['binary'])], [], 'en'), '')


if __name__ == '__main__':
    unittest.main()
