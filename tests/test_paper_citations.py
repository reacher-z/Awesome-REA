"""Export verified container metadata and classic-style arXiv locators in paper BibTeX."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_paper_pages import AUTHORS_OMITTED, bibtex_text
from validate import public_https_error
from validate_papers import validate_papers

PAPERS = {paper['id']: paper for paper in json.loads((ROOT / 'data/papers.json').read_text(encoding='utf-8'))}


def fields(entry):
    """Return the field lines of one generated entry as a name-to-value mapping."""
    result = {}
    for line in entry.splitlines()[1:-1]:
        name, _, value = line.strip().rstrip(',').partition(' = ')
        result[name] = value
    return result


def errors_for(record):
    errors = []
    validate_papers([record], errors, url_check=public_https_error)
    return errors


def paper(status='conference-paper', **updates):
    record = deepcopy(PAPERS['paper-llm4decompile'])
    record.pop('citation', None)
    record.update(publication_status=status, **updates)
    return record


SOURCE = 'https://aclanthology.org/2024.emnlp-main.203/'


class ContainerMetadataTests(unittest.TestCase):
    def test_journal_articles_export_volume_issue_pages_and_article_number(self):
        record = paper('journal-article', venue='Example J.', citation={
            'container_title': 'Example Transactions on Software', 'volume': '46', 'issue': 'FSE',
            'pages': '196-221', 'article_number': 'FSE011', 'publisher': 'Example Society', 'sources': [SOURCE]})
        self.assertEqual(errors_for(record), [])
        entry = fields(bibtex_text(record))
        self.assertEqual((entry['journal'], entry['volume'], entry['number'], entry['pages'], entry['eid'], entry['publisher']),
                         ('{Example Transactions on Software}', '{46}', '{FSE}', '{196--221}', '{FSE011}', '{Example Society}'))
        # Identifier fields, including the biblatex eprint pair, are unchanged.
        self.assertEqual((entry['doi'], entry['eprint'], entry['archivePrefix']),
                         ('{10.18653/v1/2024.emnlp-main.203}', '{2403.05286}', '{arXiv}'))
        self.assertNotIn('series', entry)

    def test_proceedings_use_the_full_container_title_and_series(self):
        record = paper(venue='EX 2026', citation={
            'container_title': 'Proceedings of the 1st Example Conference & Workshop', 'volume': '306',
            'series': 'Proceedings of Example Research', 'pages': '41393-41415', 'publisher': 'EXR', 'sources': [SOURCE]})
        self.assertEqual(errors_for(record), [])
        entry = fields(bibtex_text(record))
        self.assertEqual(entry['booktitle'], r'{Proceedings of the 1st Example Conference \& Workshop}')
        self.assertEqual((entry['volume'], entry['series'], entry['pages'], entry['publisher']),
                         ('{306}', '{Proceedings of Example Research}', '{41393--41415}', '{EXR}'))
        self.assertFalse({'number', 'eid', 'howpublished'} & set(entry))
        # A single page exports unchanged, and an object with only a title still replaces the venue label.
        single = fields(bibtex_text(paper(citation={'container_title': 'Example Proceedings', 'pages': '7', 'sources': [SOURCE]})))
        self.assertEqual((single['booktitle'], single['pages']), ('{Example Proceedings}', '{7}'))

    def test_records_without_container_metadata_export_as_before(self):
        record = paper(publication_date='2024-11')
        self.assertEqual(bibtex_text(record), (
            '@inproceedings{paper-llm4decompile,\n'
            '  title = {{LLM4Decompile: Decompiling Binary Code with Large Language Models}},\n'
            '  author = {{Hanzhuo Tan} and {Qi Luo} and {Jing Li} and {Yuqun Zhang}},\n'
            '  year = {2024},\n'
            '  url = {https://aclanthology.org/2024.emnlp-main.203/},\n'
            '  booktitle = {EMNLP 2024},\n'
            '  doi = {10.18653/v1/2024.emnlp-main.203},\n'
            '  eprint = {2403.05286},\n'
            '  archivePrefix = {arXiv},\n'
            '  month = nov\n'
            '}\n'))
        journal = fields(bibtex_text(paper('journal-article', venue='Example Journal')))
        self.assertEqual(journal['journal'], '{Example Journal}')
        self.assertFalse({'volume', 'number', 'pages', 'eid', 'publisher', 'series'} & set(journal))


class ReviewedContainerRecordTests(unittest.TestCase):
    def test_reviewed_records_export_their_cited_containers(self):
        fingerprinting = fields(bibtex_text(PAPERS['paper-a-survey-of-binary-code-fingerprinting']))
        self.assertEqual((fingerprinting['journal'], fingerprinting['volume'], fingerprinting['number'],
                          fingerprinting['pages'], fingerprinting['publisher']),
                         ('{ACM Computing Surveys}', '{55}', '{1}', '{1--41}',
                          '{Association for Computing Machinery (ACM)}'))
        self.assertEqual((fingerprinting['year'], fingerprinting['month']), ('{2022}', 'jan'))
        redraw = fields(bibtex_text(PAPERS['paper-redraw']))
        self.assertEqual((redraw['journal'], redraw['volume'], redraw['number'], redraw['pages']),
                         ('{IEEE Transactions on Software Engineering}', '{46}', '{2}', '{196--221}'))
        declarui = fields(bibtex_text(PAPERS['paper-declarui']))
        self.assertEqual((declarui['journal'], declarui['volume'], declarui['number'], declarui['pages'], declarui['eid']),
                         ('{Proceedings of the ACM on Software Engineering}', '{2}', '{FSE}', '{219--241}', '{FSE011}'))
        self.assertEqual((declarui['doi'], declarui['eprint'], declarui['archivePrefix']),
                         ('{10.1145/3715726}', '{2409.11667}', '{arXiv}'))
        web2code = fields(bibtex_text(PAPERS['paper-web2code']))
        self.assertEqual((web2code['booktitle'], web2code['volume'], web2code['pages'], web2code['doi']),
                         ('{Advances in Neural Information Processing Systems}', '{37}',
                          '{112134--112157}', '{10.52202/079017-3560}'))

        degpt = fields(bibtex_text(PAPERS['paper-degpt']))
        self.assertEqual((degpt['booktitle'], degpt['publisher'], degpt['doi']),
                         ('{Proceedings 2024 Network and Distributed System Security Symposium}',
                          '{Internet Society}', '{10.14722/ndss.2024.24401}'))
        self.assertFalse({'volume', 'number', 'pages', 'eid', 'eprint'} & set(degpt))

        binpre = fields(bibtex_text(PAPERS['paper-binpre']))
        self.assertEqual((binpre['booktitle'], binpre['pages'], binpre['doi'], binpre['eprint']),
                         ('{Proceedings of the 2024 on ACM SIGSAC Conference on Computer and Communications Security}',
                          '{3689--3703}', '{10.1145/3658644.3690299}', '{2409.01994}'))
        binaryinferno = fields(bibtex_text(PAPERS['paper-binaryinferno']))
        self.assertEqual((binaryinferno['booktitle'], binaryinferno['publisher'], binaryinferno['doi']),
                         ('{Proceedings 2023 Network and Distributed System Security Symposium}',
                          '{Internet Society}', '{10.14722/ndss.2023.23131}'))
        self.assertFalse({'pages', 'month', 'eprint'} & set(binaryinferno))
        icepre = fields(bibtex_text(PAPERS['paper-icepre']))
        self.assertEqual((icepre['journal'], icepre['volume'], icepre['number'], icepre['pages'], icepre['eid']),
                         ('{Proceedings of the ACM on Software Engineering}', '{2}', '{ISSTA}',
                          '{2384--2406}', '{ISSTA105}'))
        self.assertEqual(icepre['doi'], '{10.1145/3728982}')
        self.assertNotIn('booktitle', icepre)
        netlifter = fields(bibtex_text(PAPERS['paper-netlifter']))
        self.assertEqual((netlifter['booktitle'], netlifter['pages'], netlifter['doi'], netlifter['eprint']),
                         ('{Proceedings of the 2023 ACM SIGSAC Conference on Computer and Communications Security}',
                          '{1287--1301}', '{10.1145/3576915.3616614}', '{2305.11781}'))
        codeinverter = fields(bibtex_text(PAPERS['paper-codeinverter-suite']))
        self.assertEqual((codeinverter['booktitle'], codeinverter['pages'], codeinverter['doi'],
                          codeinverter['year'], codeinverter['month'], codeinverter['eprint']),
                         ('{Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering}',
                          '{3278--3289}', '{10.1145/3832783.3837554}', '{2026}', 'oct', '{2503.07215}'))
        # The published v3 order differs from the earlier preprint and repository citation.
        self.assertEqual(codeinverter['author'],
                         '{{Peipei Liu} and {Jian Sun} and {Rongkang Sun} and {Li Chen} and {Zhaoteng Yan} '
                         'and {Xiaoling Zhang} and {Dawei Wang} and {Dapeng Sun} and {Peizheng Zhang} and {Dan Li}}')
        notdec = fields(bibtex_text(PAPERS['paper-notdec']))
        self.assertEqual((notdec['booktitle'], notdec['pages'], notdec['doi'], notdec['month']),
                         ('{Proceedings of the 2026 IEEE/ACM 48th International Conference on Software Engineering}',
                          '{3813--3824}', '{10.1145/3744916.3787762}', 'apr'))
        binjudge = fields(bibtex_text(PAPERS['paper-binjudge']))
        self.assertEqual((binjudge['booktitle'], binjudge['pages'], binjudge['doi'], binjudge['month']),
                         ('{Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering}',
                          '{106--118}', '{10.1145/3832783.3834339}', 'oct'))
        viability = fields(bibtex_text(PAPERS['paper-requirements-generation-viability']))
        self.assertEqual((viability['booktitle'], viability['pages'], viability['doi'],
                          viability['month'], viability['eprint']),
                         ('{2026 IEEE 34th International Requirements Engineering Conference Workshops (REW)}',
                          '{94--103}', '{10.1109/rew72749.2026.00023}', 'aug', '{2606.25550}'))
        khost = fields(bibtex_text(PAPERS['paper-khost']))
        self.assertEqual((khost['booktitle'], khost['publisher'], khost['pages'], khost['month']),
                         ('{35th USENIX Security Symposium (USENIX Security 26)}',
                          '{USENIX Association}', '{573--592}', 'aug'))
        self.assertFalse({'doi', 'eprint', 'howpublished'} & set(khost))
        transre = fields(bibtex_text(PAPERS['paper-transre']))
        self.assertEqual((transre['journal'], transre['volume'], transre['number'],
                          transre['pages'], transre['doi'], transre['year'], transre['month']),
                         ('{Proceedings of the ACM on Software Engineering}', '{3}', '{FSE}',
                          '{636--656}', '{10.1145/3797124}', '{2026}', 'jun'))
        self.assertFalse({'booktitle', 'eid', 'eprint'} & set(transre))
        satbleed = fields(bibtex_text(PAPERS['paper-satbleed']))
        self.assertEqual((satbleed['booktitle'], satbleed['pages'], satbleed['doi'],
                          satbleed['year'], satbleed['month'], satbleed['eprint']),
                         ('{2026 IEEE Symposium on Security and Privacy (SP)}', '{2904--2921}',
                          '{10.1109/SP63933.2026.00213}', '{2026}', 'may', '{2610.06258}'))
        self.assertEqual(satbleed['author'],
                         '{{Ulysse Planta} and {Julian Rederlechner} and {Martin Strohmeier} '
                         'and {Mathias Fischer} and {Ali Abbasi}}')

    def test_only_reviewed_records_carry_container_metadata(self):
        expected = {'paper-dire', 'paper-resym', 'paper-redraw', 'paper-declarui', 'paper-fuzzware',
                    'paper-firmae', 'paper-vision2web', 'paper-ui2code', 'paper-worldcoder',
                    'paper-jsdeobsbench', 'paper-cascade', 'paper-dcgen', 'paper-code-world-models',
                    'paper-stateinspector', 'paper-halucinator', 'paper-web2code', 'paper-degpt',
                    'paper-binpre', 'paper-binaryinferno', 'paper-icepre', 'paper-netlifter', 'paper-uiorchestra', 'paper-slade',
                    'paper-debin',
                    'paper-typeforge',
                    'paper-decllm',
                    'paper-idioms',
                    'paper-deguard',
                    'paper-symgen',
                    'paper-webcode2m',
                    'paper-xfl',
                    'paper-wadec',
                    'paper-latcoder',
                    'paper-symlm', 'paper-codeinverter-suite', 'paper-notdec', 'paper-binjudge',
                    'paper-requirements-generation-viability', 'paper-khost', 'paper-transre', 'paper-satbleed',
                    'paper-clematis',
                    'paper-wasm-decompiler-study',
                    'paper-binkit',
                    'paper-btd',
                    'paper-rico',
                    'paper-llm-binary-understanding',
                    'paper-cross-inlining-bfsd',
                    'paper-binary-function-similarity',
                    'paper-poe-world',
                    'paper-swifthand',
                    'paper-waffle',
                    'paper-d-helix',
                    'paper-assemblage',
                    'paper-nes-jump-mechanics',
                    'paper-sketch2code',
                    'paper-decomperson',
                    'paper-protocolgpt',
                    'paper-elipmoc',
                    'paper-mappyland',
                    'paper-dice',
                    'paper-deepdi',
                    'paper-dikeue',
                    'paper-librecan',
                    'paper-uemu',
                    'paper-semu',
                    'paper-conware',
                    'paper-decompiler-fidelity-taxonomy',
                'paper-p2im',
                'paper-sok-x86-x64-disassembly',
                'paper-a-survey-of-binary-code-fingerprinting'}
        self.assertEqual({identifier for identifier, record in PAPERS.items() if 'citation' in record}, expected)
        for identifier in sorted(PAPERS.keys() - expected):
            # Records without verified container metadata keep the short venue label.
            with self.subTest(paper=identifier):
                entry = fields(bibtex_text(PAPERS[identifier]))
                self.assertFalse({'volume', 'number', 'series', 'pages', 'eid', 'publisher'} & set(entry))


class ArxivLocatorTests(unittest.TestCase):
    def test_preprints_print_their_arxiv_identifier_in_classic_styles(self):
        for identifier, record in PAPERS.items():
            if record['publication_status'] != 'preprint':
                continue
            with self.subTest(paper=identifier):
                entry = fields(bibtex_text(record))
                self.assertEqual(entry['howpublished'], '{arXiv:' + record['arxiv_id'] + '}')
                # A record without its author list adds the pointer to the paper to the same note.
                note = 'Preprint' + ('. ' + AUTHORS_OMITTED[0] if record.get('authors_omitted') else '')
                self.assertEqual((entry['note'], entry['eprint'], entry['archivePrefix']),
                                 ('{' + note + '}', '{' + record['arxiv_id'] + '}', '{arXiv}'))

    def test_accepted_papers_read_as_accepted_without_review_wording(self):
        entry = bibtex_text(paper('conference-accepted', venue='NeurIPS 2026', publication_date=None, date_precision='year'))
        self.assertTrue(entry.startswith('@misc{'))
        self.assertIn('  howpublished = {arXiv:2403.05286},\n', entry)
        self.assertIn('  note = {Accepted to NeurIPS 2026},\n', entry)
        for record in PAPERS.values():
            if record['publication_status'] == 'conference-accepted':
                with self.subTest(paper=record['id']):
                    entry = bibtex_text(record)
                    self.assertIn('  note = {Accepted to ' + record['venue'] + '},\n', entry)
                    self.assertNotIn('verified', entry)
                    self.assertNotIn('proceedings', entry)

    def test_published_entries_do_not_gain_a_locator(self):
        for identifier, record in PAPERS.items():
            if record['publication_status'] in {'conference-paper', 'journal-article'}:
                with self.subTest(paper=identifier):
                    self.assertNotIn('howpublished', fields(bibtex_text(record)))

    def test_preprints_without_arxiv_keep_the_plain_note(self):
        entry = fields(bibtex_text(paper('preprint', arxiv_id=None, arxiv_version_reviewed=None, first_arxiv_date=None)))
        self.assertNotIn('howpublished', entry)
        self.assertEqual(entry['note'], '{Preprint}')


class CitationValidationTests(unittest.TestCase):
    def test_real_records_validate(self):
        errors = []
        validate_papers(list(PAPERS.values()), errors, url_check=public_https_error)
        self.assertEqual(errors, [])

    def test_invalid_container_metadata_is_rejected(self):
        source = 'https://aclanthology.org/2024.emnlp-main.203/'
        valid = {'container_title': 'Proceedings of an Example Conference', 'pages': '1-9', 'sources': [source]}
        self.assertEqual(errors_for(paper(citation=valid)), [])
        cases = {
            'empty object': {},
            'preprint': None,
            'unknown field': valid | {'editor': 'Someone'},
            'missing sources': {key: value for key, value in valid.items() if key != 'sources'},
            'unreviewed source': valid | {'sources': ['https://example.org/metadata']},
            'duplicate source': valid | {'sources': [source, source]},
            'reversed pages': valid | {'pages': '9-1'},
            'en dash pages': valid | {'pages': '1–9'},
            'padded title': valid | {'container_title': ' Proceedings '},
            'issue without volume': valid | {'issue': '2'},
            'non-numeric volume': valid | {'volume': 'two'},
        }
        for name, citation in cases.items():
            record = paper('preprint', citation=valid) if citation is None else paper(citation=citation)
            with self.subTest(case=name):
                self.assertTrue([error for error in errors_for(record) if '.citation' in error], name)


if __name__ == '__main__':
    unittest.main()
