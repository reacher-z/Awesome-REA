"""Build public, script-free collection, provenance, and navigation pages."""
from __future__ import annotations

from collections import defaultdict
import hashlib
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
from urllib.parse import unquote, urlsplit

from asset_paths import FINGERPRINTED_SUFFIXES, fingerprinted_href
from build_home import is_unknown_evidence
from build_readme import (KIND_LABELS, METHOD_HEADINGS, METHOD_SECTIONS, RELATIONSHIPS, TARGETS, UNASSIGNED_METHOD,
                          collection_section, method_groups)
from agent_formats import MARKDOWN, alternate_links, collection_markdown
from contribution_pages import TITLES as CONTRIBUTION_TITLES, contribution_content
from open_graph import THEME_COLOR_META, open_graph_meta, website_reference
from resource_listing import PER_PAGE, TEXT as RESOURCE_TEXT, in_listing_order, listing_pages, page_count, page_path, resource_listing, resource_page_head
from page_metadata import meta_description, page_title
from sitemaps import latest, record_date
from structured_data import dataset_node, publisher_reference
from site_footer import SECTION_LINKS, download_link, site_footer
from source_scope import exclusion_counts, unavailable_clause


# The upstream project that the collection's name echoes.
REA_REPOSITORY_URL = 'https://github.com/morluto/rea'
# Collection pages share one link pattern: the title opens the original resource, “Full entry” the detail page,
# and this label marks the link to a record's evidence_url (homepage strings in site/app.js repeat it).
PRIMARY_SOURCE_LABEL = ('Primary source', '一手来源')
# The arrow after a title that opens the original resource. A WORD JOINER (U+2060) forbids a line break before
# it, so a wrapping title keeps the arrow beside its last word instead of alone on a line (browse.css keeps
# the span inline, because a joiner cannot reach across an inline-block's edge).
EXTERNAL_TITLE_ARROW = '<span class="browse-text-arrow" aria-hidden="true">&#8288;↗</span>'
SECTIONS = {
    'website': ('Websites', '网站'),
    'game': ('Games', '游戏'),
    'app': ('Apps', '应用'),
    'native-binary': ('Native binaries', '原生二进制'),
    'firmware': ('Firmware and hardware', '固件与硬件'),
    'protocol': ('Protocols', '协议'),
    'agents-and-mcp': ('Agents and MCP', '智能体与 MCP'),
    'related-collections': ('Related collections', '相关资源合集'),
    'references-and-learning': ('References and learning', '文档与学习资源'),
}
# Target sections and the target tag each one corresponds to; the other sections are not target-based.
SECTION_TARGETS = {'website': 'website', 'game': 'game', 'app': 'app', 'native-binary': 'binary',
                   'firmware': 'firmware', 'protocol': 'protocol'}


def jsonld_script(value: dict) -> str:
    """Serialize JSON-LD without allowing upstream strings to close the script."""
    payload = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    for character, encoded in (('&', '\\u0026'), ('<', '\\u003c'), ('>', '\\u003e'),
                               ('\u2028', '\\u2028'), ('\u2029', '\\u2029')):
        payload = payload.replace(character, encoded)
    return f'<script type="application/ld+json">{payload}</script>'


def collection_page_schema(canonical: str, name: str, description: str,
                           language: str, items: list[dict], site_url: str) -> dict:
    """Describe precisely the rendered main list; positions follow DOM order."""
    return {
        '@context': 'https://schema.org',
        '@type': 'CollectionPage',
        '@id': canonical + '#collection',
        'url': canonical,
        'name': name,
        'description': description,
        'inLanguage': language,
        'isPartOf': website_reference(site_url),
        'publisher': publisher_reference(site_url),
        'mainEntity': {
            '@type': 'ItemList',
            'numberOfItems': len(items),
            'itemListElement': [
                {'@type': 'ListItem', 'position': position, **item}
                for position, item in enumerate(items, 1)
            ],
        },
    }


def breadcrumb_schema(canonical: str, trail: list[tuple[str, str]]) -> dict:
    """Mirror a visible breadcrumb as (name, absolute URL) pairs ending with the page itself."""
    return {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        '@id': canonical + '#breadcrumb',
        'itemListElement': [
            {'@type': 'ListItem', 'position': position, 'name': name, 'item': url}
            for position, (name, url) in enumerate(trail, 1)
        ],
    }


def _collection_twin(site_url: str, path: str, language: str, title: str, description: str,
                     groups: dict[str, list[dict]], note: str | None, json_url: str | None = None) -> str:
    """The Markdown twin of /resources/ or /cases/: every entry, by section, linking its own Markdown twin."""
    zh = language == 'zh'
    prefix = '/zh' if zh else ''
    sections = []
    for key, labels in SECTIONS.items():
        entries = [{'name': (record.get('name_zh') or record['name']) if zh else record['name'],
                    'url': f"{site_url}{prefix}/resources/{record['id']}/{MARKDOWN}",
                    'meta': KIND_LABELS[record['kind']][int(zh)], 'description': record[f'description_{language}']}
                   for record in groups.get(key, [])]
        if entries:
            sections.append((f'{labels[int(zh)]} ({len(entries):,})', entries))
    english = path.removeprefix('/zh') if zh else path
    counterpart = site_url + (english if zh else '/zh' + english) + MARKDOWN
    return collection_markdown(title=title, description=description, language=language, canonical=site_url + path,
                               items=[], groups=sections, notes=[note] if note else [], json_url=json_url,
                               counterpart=counterpart)


def _url(value: str) -> str:
    parsed = urlsplit(value)
    if parsed.scheme not in {'http', 'https'} or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError('Discovery pages require public web URLs without embedded credentials')
    return escape(value, quote=True)


# /about/ and the 404 pages list every footer section except /about/ and the contribution page, which has its own header link.
ABOUT_EXCLUDED_SECTIONS = ('/about/', '/contribute/')
# The /tools/ starting list: curated tool IDs grouped by the task they serve. Each link opens the
# reviewed entry page; the page is intentionally short and links into the full catalog for depth.
TOOL_HUB = (
    ('Disassemblers and decompilers', '反汇编与反编译', (
        'ghidra', 'radare2', 'hex-rays-ida-mcp', 'binary-ninja-official-mcp')),
    ('Debugging and instrumentation', '调试与插桩', (
        'frida', 'x64dbg', 'renderdoc')),
    ('Android, managed code and games', 'Android、托管代码与游戏', (
        'jadx', 'il2cppdumper', 'assetstudio')),
    ('Firmware, web and protocols', '固件、网站与协议', (
        'binwalk', 'unblob', 'mitmproxy', 'chrome-devtools-mcp')),
)



def file_size_label(size: int) -> str:
    """Decimal megabytes with one place (2.3 MB); whole kilobytes below 0.1 MB."""
    return f'{size / 1_000_000:.1f} MB' if size >= 100_000 else f'{max(1, round(size / 1000))} KB'


def _about_link_groups(site_dir: Path, language: str, repository_url: str, source_index: dict | None,
                       source_export: str, published: bool, withdrawals: dict | None = None) -> str:
    """Group the /about/ links by purpose: site pages, sized downloads, and GitHub documents.

    Site pages and site-wide downloads keep the footer's names from site_footer.py; each download adds its built size."""
    zh = language == 'zh'
    prefix = '/zh' if zh else ''
    browse_items = ''.join(f'<li><a href="{prefix}{path}">{(chinese if zh else english)}</a></li>'
                           for path, english, chinese in SECTION_LINKS if path not in ABOUT_EXCLUDED_SECTIONS)
    downloads = [(path, download_link(path, language)) for path in ('/catalog.json', '/' + source_export, '/papers.json')]
    if published:
        # The original baseline and capture archive are offered only here, so they have their own names.
        baseline = '原始扫描基线 JSON ↓' if zh else 'Original scan baseline JSON ↓'
        downloads.append(('/source-index.json', '<a href="/source-index.json" download="awesomerea-repository-scan-baseline.json" '
                                                f'type="application/json">{baseline}</a>'))
        for entry in source_index['meta']['capture_sources']:
            # The archive keeps its run-specific filename; the name says what it holds. A withdrawn one is listed
            # below from its registry entry instead.
            if entry.get('archive_withdrawal'):
                continue
            run = entry['run']['id']
            name = f'原始扫描证据（运行 {run}）ZIP ↓' if zh else f'Original scan evidence (run {run}) ZIP ↓'
            downloads.append((entry['archive_url'], f'<a href="{escape(entry["archive_url"], quote=True)}" download '
                                                    f'type="application/zip">{escape(name)}</a>'))
    for _, entry in sorted((withdrawals or {}).items()):
        # A withdrawn archive is listed, not linked: its run, date and reason stay visible here, and the old archive
        # address redirects to this item.
        run = entry['run_id']
        text = (f'原始扫描证据（运行 {run}）已于 {entry["withdrawn_at"]} 撤回：{entry["reason_zh"]}' if zh
                else f'Original scan evidence (run {run}) was withdrawn on {entry["withdrawn_at"]}: {entry["reason"]}')
        # One anchor per run attempt, the target of that archive's redirect.
        anchor = f'scan-evidence-{run}-{entry["run_attempt"]}'
        downloads.append((None, f'<span id="{anchor}" class="about-withdrawn">{escape(text)}</span>'))
    download_items = []
    for url, link in downloads:
        # Sizes describe the files already written to site_dir; a fixture without them shows the name only.
        local = site_dir / unquote(urlsplit(url).path).lstrip('/') if url else None
        size = f'<span class="about-file-meta">{file_size_label(local.stat().st_size)}</span>' if local and local.is_file() else ''
        download_items.append(f'<li>{link}{size}</li>')
    documents = [('README.zh-CN.md' if zh else 'README.md', 'GitHub README', 'GitHub README'),
                 ('docs/source-scan.md', '扫描方法（英文）', 'Scan methodology'),
                 ('data/source-scope.json', '范围排除记录', 'Scope exclusion records'),
                 ('data/README.md', '数据格式与维护（英文）', 'Data format and maintenance'),
                 ('LICENSE', 'MIT 许可证', 'MIT license'),
                 ('CONTRIBUTING.zh-CN.md' if zh else 'CONTRIBUTING.md', '贡献指南', 'Contribution guide')]
    document_items = ''.join(f'<li><a href="{_url(repository_url + "/blob/main/" + path)}" target="_blank" rel="noopener">'
                             f'{escape(cn if zh else en)}<span aria-hidden="true"> ↗</span></a></li>' for path, cn, en in documents)
    groups = [('browse', '浏览', 'Browse', browse_items), ('download', '下载', 'Download', ''.join(download_items)),
              ('methods', 'GitHub 上的方法与规则', 'Methods and policy on GitHub', document_items)]
    return '<div class="about-link-groups">' + ''.join(
        f'<section class="about-link-group" aria-labelledby="about-links-{key}"><h3 id="about-links-{key}">{(cn if zh else en)}</h3><ul>{items}</ul></section>'
        for key, cn, en, items in groups) + '</div>'


def _asset(site_dir: Path, filename: str) -> str:
    if filename.endswith(FINGERPRINTED_SUFFIXES):
        return fingerprinted_href(site_dir, filename)
    path = site_dir / filename
    revision = hashlib.sha256(path.read_bytes()).hexdigest()[:16] if path.is_file() else ''
    return '/' + filename + ('?v=' + revision if revision else '')


def publication_keys(record: dict) -> set[tuple[str, str]]:
    """Match a paper's own canonical URL/DOI, never a tool's evidence links."""
    keys = set()
    doi = record.get('doi')
    if isinstance(doi, str) and doi.strip():
        doi = re.sub(r'^https?://(?:dx\.)?doi\.org/', '', doi.strip(), flags=re.I)
        keys.add(('doi', unquote(doi).casefold()))
    parsed = urlsplit(record.get('url') or '')
    host = (parsed.hostname or '').casefold()
    path = unquote(parsed.path).rstrip('/')
    if host in {'doi.org', 'dx.doi.org'}:
        keys.add(('doi', path.lstrip('/').casefold()))
    elif host in {'arxiv.org', 'www.arxiv.org'} and re.match(r'^/(?:abs|pdf)/', path):
        identifier = re.sub(r'^/(?:abs|pdf)/', '', path).removesuffix('.pdf')
        keys.add(('arxiv', re.sub(r'v\d+$', '', identifier).casefold()))
    elif host:
        keys.add(('url', host + path))
    return keys


class _IconStylesheet(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        href = attrs.get('href', '')
        if tag == 'link' and attrs.get('rel') == 'stylesheet' and urlsplit(href).path.endswith('fontawesome.css'):
            self.href = href if urlsplit(href).scheme or href.startswith('/') else '/' + href


def _requirements(record: dict, language: str) -> list[str]:
    key = 'requirements_zh' if language == 'zh' else 'requirements'
    value = record.get(key)
    if not isinstance(value, list) or not value or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f"{record.get('id')}: missing {key} for the static curated page")
    return value


def _requirements_link(record: dict, language: str, name: str, css: str) -> str:
    """Listings link to the entry page's requirements instead of repeating them; the label counts what is there.

    Sources are counted as the entry page lists them: the primary source and every distinct additional source."""
    zh = language == 'zh'
    requirements = len(_requirements(record, language))
    sources = len(dict.fromkeys([record['evidence_url'], *record.get('additional_evidence_urls', [])]))
    href = f"{'/zh' if zh else ''}/resources/{escape(record['id'], quote=True)}/#entry-requirements"
    if zh:
        text = f'{requirements} 项使用条件 · {sources} 个来源'
        label = f'{name}：完整条目中的 {requirements} 项使用条件与 {sources} 个来源'
    else:
        text = f'{requirements} requirement{"" if requirements == 1 else "s"} · {sources} source{"" if sources == 1 else "s"}'
        label = f'{name}: {text.replace(" · ", " and ")} on the full entry'
    return f'<a class="{css}" href="{href}" aria-label="{escape(label, quote=True)}">{text}<span aria-hidden="true">&nbsp;→</span></a>'


CLASS_DETAIL = {
    0: ('面向长程任务的完整计算机操作环境', 'full computer-use environment for long-horizon tasks'),
    1: ('强化学习环境', 'reinforcement-learning environment'),
    2: ('无法用作环境的复现', 'reproduction without a usable environment'),
}


def evidence_badge(record: dict, language: str) -> str:
    """The curated Level 0/1/2 + Unknown badge on collection cards; the homepage and search render the same class."""
    if is_unknown_evidence(record):
        title = '未知 · 仅有笔记或来源不可读' if language == 'zh' else 'Unknown · notes only or source unreadable'
        return f'<span class="evidence-class evidence-class-unknown" title="{escape(title, quote=True)}">?</span>'
    value = record.get('evidence_class')
    if value is None:
        return ''
    detail = CLASS_DETAIL[int(value)][1 if language == 'zh' else 0]
    label = '证据档位' if language == 'zh' else 'Evidence level'
    return (f'<span class="evidence-class evidence-class-{int(value)}" '
            f'title="{escape(f"{label} {int(value)} · {detail}", quote=True)}">L{int(value)}</span>')


def _resource_card(record: dict, language: str, heading: str = 'h3') -> str:
    zh = language == 'zh'
    detail_path = f"{'/zh' if zh else ''}/resources/{record['id']}/"
    name = (record.get('name_zh') or record['name']) if zh else record['name']
    detail_label = f'完整条目：{name}' if zh else f'Full entry: {name}'
    description = record[f'description_{language}']
    kind = KIND_LABELS[record['kind']][1 if zh else 0]
    targets = ' · '.join(TARGETS[target][1 if zh else 0] for target in record['targets'])
    reviewed = str(record['verified_at'])
    return f'''<article class="resource-card browse-repository" id="{escape(record['id'], quote=True)}" data-record-id="{escape(record['id'], quote=True)}" data-resource-id="{escape(record['id'], quote=True)}">
  <div class="card-heading"><{heading}><a class="card-title-link" href="{_url(record['url'])}" target="_blank" rel="noopener">{escape(name)}{EXTERNAL_TITLE_ARROW}</a>{evidence_badge(record, language)}</{heading}><span class="resource-kind">{escape(kind)}</span></div>
  <p class="card-description">{escape(description)}</p>
  <div class="card-meta"><span>{escape(targets)}</span><a class="entry-detail-link" data-entry-link="{escape(record['id'], quote=True)}" href="{escape(detail_path, quote=True)}" aria-label="{escape(detail_label, quote=True)}">{('完整条目' if zh else 'Full entry')}</a></div>
  <div class="resource-detail-meta"><a class="resource-evidence-link" href="{_url(record['evidence_url'])}" target="_blank" rel="noopener">{PRIMARY_SOURCE_LABEL[zh]} ↗</a>{_requirements_link(record, language, name, 'resource-requirements-link')}<time datetime="{escape(reviewed, quote=True)}">{('来源复核于' if zh else 'Source-reviewed')} {escape(reviewed[:10])}</time></div>
</article>'''


def _target_coverage(section: str, records: list[dict], language: str, *, cases: bool = False) -> str:
    """State how many listed entries carry a target section's tag and link the homepage filter for all of them.

    The filter link uses the homepage's own target (and case-study) filter, which counts the same records. The
    data attributes keep the section arithmetic: tagged, minus filed elsewhere, plus listed here without the tag.
    """
    target = SECTION_TARGETS.get(section)
    if target is None:
        return ''
    zh = language == 'zh'
    tagged = [record for record in records if target in record['targets']]
    elsewhere = [record for record in tagged if collection_section(record) != section]
    untagged = [record for record in records if target not in record['targets'] and collection_section(record) == section]
    label, count = TARGETS[target][int(zh)], len(tagged)

    if zh:
        unit, noun = ('个', '案例') if cases else ('项', '条目')
        parts = [escape(f'{count} {unit}{"案例" if cases else ""}带“{label}”标签')]
        show = f'查看全部 {count} {unit}'
        accessible = f'在搜索中查看带“{label}”标签的全部 {count} {unit}{noun}'
    else:
        noun = ('case' if count == 1 else 'cases') if cases else ('entry' if count == 1 else 'entries')
        parts = [escape(f'{count} {noun} tagged {label}')]
        show = 'Show in search' if count == 1 else f'Show all {count}'
        accessible = f'Show all {count} {noun} tagged {label} in search'
    text = ' · '.join(parts)
    if tagged:
        query = f'view=curated{"&amp;kind=case-study" if cases else ""}&amp;target={target}'
        href = f'/zh/?{query}#catalog' if zh else f'/?{query}&amp;lang=en#catalog'
        text += f' · <a href="{href}" aria-label="{escape(accessible, quote=True)}">{escape(show)} →</a>'
    return (f'<p class="section-target-count" data-section-target="{target}" data-target-tagged="{count}"'
            f' data-target-elsewhere="{len(elsewhere)}" data-target-untagged-here="{len(untagged)}">{text}</p>')


METHOD_NOTES = {
    'matching-decompilation': ('Source or a full disassembly that the original toolchain rebuilds byte for byte, '
                               'checked per function or against hashes of the original binaries.',
                               '原始工具链能逐字节重建原始二进制的源码或完整反汇编，按函数或用原始文件的哈希核对。'),
    'decompilation': ('Recovered source checked by behavior or not at all, rather than rebuilt byte for byte.',
                      '恢复出的源码以行为对照或未经核对，不追求逐字节重建。'),
    'static-recompilation': ('Original machine code or bytecode translated ahead of time into compilable code '
                             'that runs natively on a replacement runtime.',
                             '将原始机器码或字节码预先翻译成可编译代码，在替代运行时上原生运行。'),
    'port': ('A native or web build that compiles an existing decompilation or reconstruction on a new platform layer.',
             '在新的平台层上编译既有反编译或重建源码，得到原生或网页版本。'),
    'engine-reimplementation': ('New code that recreates an engine or its rules from file formats and observed '
                                'behavior, usually running the original game data.',
                                '依据文件格式与观察到的行为重新编写引擎或规则，通常读取原始游戏数据运行。'),
    'other': ('Rehosting runtimes, analyses, experiments and cases whose evidence does not establish one of the '
              'methods above.',
              '重托管运行时、分析、实验，以及证据不足以归入以上方法的案例。'),
    UNASSIGNED_METHOD: ('Cases whose record does not name a reconstruction method yet.',
                        '记录中尚未注明重建方法的案例。'),
}


def _case_row(record: dict, language: str, section: str, heading: str = 'h3') -> str:
    """Keep reported scope visible; link the original, the full entry, its primary source and its requirements as /resources/ does."""
    zh = language == 'zh'
    name = (record.get('name_zh') or record['name']) if zh else record['name']
    identifier = escape(record['id'], quote=True)
    detail_path = f"{'/zh' if zh else ''}/resources/{identifier}/"
    detail_label = ('完整条目：' if zh else 'Full entry: ') + name
    relationship = RELATIONSHIPS[record['relationship']][int(zh)]
    targets = ' · '.join(TARGETS[target][int(zh)] for target in record['targets'])
    reviewed = str(record['verified_at'])
    return f'''<article class="case-row" id="{identifier}" data-case-id="{identifier}" data-resource-id="{identifier}" data-case-section="{escape(section, quote=True)}">
  <div class="case-heading"><{heading}><a href="{_url(record['url'])}" target="_blank" rel="noopener">{escape(name)}{EXTERNAL_TITLE_ARROW}</a></{heading}><span class="case-relationship">{escape(relationship)}</span></div>
  <p class="case-description">{escape(record[f'description_{language}'])}</p>
  <div class="case-footer"><div class="case-meta"><span class="case-targets">{escape(targets)}</span><a class="entry-detail-link" data-entry-link="{identifier}" href="{detail_path}" aria-label="{escape(detail_label, quote=True)}">{('完整条目' if zh else 'Full entry')}</a><a class="case-source" href="{_url(record['evidence_url'])}" target="_blank" rel="noopener">{PRIMARY_SOURCE_LABEL[zh]} <span aria-hidden="true">↗</span></a></div>
  <p class="case-evidence">{_requirements_link(record, language, name, 'case-requirements-link')}<time class="case-review-date" datetime="{escape(reviewed, quote=True)}">{('来源复核日期：' if zh else 'Source review: ')}{escape(reviewed[:10])}</time></p>
  </div>
</article>'''


def _suggest_link(repository_url: str, template: str, label: str) -> str:
    """Open an existing issue form, styled like the papers page's suggestion button."""
    return (f'<a class="button button-outline" href="{_url(repository_url + "/issues/new?template=" + template)}" '
            f'target="_blank" rel="noopener">{escape(label)} <span aria-hidden="true">↗</span></a>')


def _section_index_link(index: str, zh: bool) -> str:
    """Long sections repeat a plain link back to the chip index above the first section."""
    label = ('全部主题' if index == 'case-subjects' else '全部分类') if zh else 'All sections'
    return f'<a class="section-index-link" href="#{index}">{label}<span aria-hidden="true"> ↑</span></a>'


CASE_PER_PAGE = 100
CASE_PAGE_TEXT = {'en': ('Page {n}', 'Pages', 'Previous', 'Next', 'Cases {a}–{b} of {n}'),
                  'zh': ('第 {n} 页', '分页', '上一页', '下一页', '第 {a}–{b} 个案例，共 {n} 个')}


def case_order(resources: list[dict]) -> list[tuple[str, str | None, dict]]:
    """Every case study in page order: by subject section, and by reconstruction method where a section has methods."""
    groups = defaultdict(list)
    for record in resources:
        if record['kind'] == 'case-study':
            groups[collection_section(record)].append(record)
    ordered = []
    for key in SECTIONS:
        if key in METHOD_SECTIONS:
            ordered += [(key, method, record) for method, records in method_groups(groups[key]) for record in records]
        else:
            ordered += [(key, None, record) for record in groups[key]]
    return ordered


def case_page_path(page: int, language: str = 'en') -> str:
    """/cases/ is page 1; later pages live at /cases/page/<n>/."""
    prefix = '/zh' if language == 'zh' else ''
    return f'{prefix}/cases/' if page == 1 else f'{prefix}/cases/page/{page}/'


def case_pages(resources: list[dict]) -> dict[str, int]:
    """The static page of each case, and of the first row of each section and method group, keyed by fragment."""
    pages = {}
    for position, (key, method, record) in enumerate(case_order(resources)):
        page = position // CASE_PER_PAGE + 1
        pages[record['id']] = page
        pages.setdefault(f'cases-{key}', page)
        if method:
            pages.setdefault(f'cases-{key}-{method}', page)
    return pages


def case_href(fragment: str, pages: dict[str, int], language: str, current: int | None = None) -> str:
    page = pages.get(fragment, 1)
    return f'#{fragment}' if page == current else f'{case_page_path(page, language)}#{fragment}'


def _case_pager(page: int, pages: int, language: str) -> str:
    if pages == 1:
        return ''
    _, label, previous, following, _ = CASE_PAGE_TEXT[language]
    shown = sorted({1, 2, page - 1, page, page + 1, pages - 1, pages} & set(range(1, pages + 1)))
    items, last = '', 0
    for number in shown:
        if number - last > 1:
            items += '<li class="gap" aria-hidden="true">…</li>'
        current = ' aria-current="page"' if number == page else ''
        items += f'<li><a href="{case_page_path(number, language)}"{current}>{number}</a></li>'
        last = number
    step = lambda number, text, rel: (f'<a class="case-pager-step" href="{case_page_path(number, language)}" rel="{rel}">{text}</a>'
                                      if 1 <= number <= pages else f'<span class="case-pager-step" aria-disabled="true">{text}</span>')
    return (f'<nav class="case-pager" aria-label="{label}">{step(page - 1, previous, "prev")}<ol>{items}</ol>'
            f'{step(page + 1, following, "next")}</nav>')


def _case_collection(resources: list[dict], language: str, site_url: str,
                     repository_url: str = 'https://github.com/reacher-z/Awesome-REA', page: int = 1) -> tuple[str, list[dict]]:
    """One static page of at most CASE_PER_PAGE case rows. The subject navigation leads to every section, and a section's
    method navigation, on each page holding part of it, leads to every method group.

    A section or method group keeps its anchor on each page it appears on; the target count line sits on the page
    where its section starts. Sections absent from a page keep their old fragment on their navigation link.
    """
    zh = language == 'zh'
    prefix = '/zh' if zh else ''
    cases = [record for record in resources if record['kind'] == 'case-study']
    ordered = case_order(resources)
    anchors = case_pages(resources)
    total_pages = max(1, -(-len(ordered) // CASE_PER_PAGE))
    if not 1 <= page <= total_pages:
        raise ValueError(f'No case page {page}')
    start, end = (page - 1) * CASE_PER_PAGE, page * CASE_PER_PAGE
    rows = ordered[start:end]
    on_page = {key for key, _, _ in rows}
    methods_on_page = {(key, method) for key, method, _ in rows if method}
    totals = defaultdict(int)
    method_totals = defaultdict(int)
    for key, method, _ in ordered:
        totals[key] += 1
        if method:
            method_totals[(key, method)] += 1
    count = lambda number: f'{number} ' + ('个案例' if zh else ('case' if number == 1 else 'cases'))
    navigation, sections, items = [], [], []
    for key, labels in SECTIONS.items():
        if not totals[key]:
            continue
        label = labels[int(zh)]
        fragment = f'cases-{key}'
        # A section listed on another page keeps its old fragment here, on the link that leads to it.
        held = '' if key in on_page else f' id="{fragment}"'
        navigation.append(f'<a href="{case_href(fragment, anchors, language, page)}"{held}>{escape(label)}<span>{totals[key]}</span></a>')
    for key in SECTIONS:
        section_rows = [(method, record) for row_key, method, record in rows if row_key == key]
        if not section_rows:
            continue
        label = SECTIONS[key][int(zh)]
        starts_here = anchors[f'cases-{key}'] == page
        if key not in METHOD_SECTIONS:
            body = '<div class="case-list">' + '\n'.join(_case_row(record, language, key) for _, record in section_rows) + '</div>'
        else:
            # Same groups and order as this section's README case studies; each group is one level below the section.
            method_order = list(dict.fromkeys(method for row_key, method, _ in ordered if row_key == key))
            method_nav = ''.join(
                f'<a href="{case_href(f"cases-{key}-{method}", anchors, language, page)}"'
                f'{"" if (key, method) in methods_on_page else f' id="cases-{key}-{method}"'}>'
                f'{escape(METHOD_HEADINGS[method][int(zh)])}<span>{method_totals[(key, method)]}</span></a>'
                for method in method_order)
            nav_html = (f'<nav class="browse-category-nav case-method-nav" aria-label="{("重建方法" if zh else "Reconstruction methods")}">{method_nav}</nav>'
                        if method_nav else '')
            body = nav_html + ''.join(
                f'<section class="case-method" id="cases-{key}-{method}" data-case-method="{method}" aria-labelledby="case-method-heading-{key}-{method}">'
                f'<div class="case-method-topline"><h3 id="case-method-heading-{key}-{method}">{escape(METHOD_HEADINGS[method][int(zh)])}</h3><p>{count(method_totals[(key, method)])}</p></div>'
                + (f'<p class="case-method-note">{escape(METHOD_NOTES[method][int(zh)])}</p>' if anchors[f'cases-{key}-{method}'] == page else '')
                + '<div class="case-list">' + '\n'.join(_case_row(record, language, key, 'h4') for row_method, record in section_rows if row_method == method)
                + '</div></section>'
                for method in method_order if (key, method) in methods_on_page)
        coverage = _target_coverage(key, cases, language, cases=True) if starts_here else ''
        sections.append(f'<section class="case-section" id="cases-{key}" data-case-section="{key}" data-section-count="{totals[key]}" aria-labelledby="case-heading-{key}">'
                        f'<div class="browse-topline"><h2 id="case-heading-{key}">{escape(label)}</h2><p>{count(totals[key])}</p>{_section_index_link("case-subjects", zh)}</div>'
                        f'{coverage}{body}</section>')
        for _, record in section_rows:
            name = (record.get('name_zh') or record['name']) if zh else record['name']
            items.append({'name': name, 'url': f"{site_url}{prefix}/resources/{record['id']}/", 'description': record[f'description_{language}']})
    search = '/zh/?view=curated&amp;kind=case-study#catalog' if zh else '/?view=curated&amp;kind=case-study&amp;lang=en#catalog'
    note = ('每个案例按主要用途出现一次，并保留所有目标标签。'
            if zh else 'Each case appears once under its primary subject, with all its target labels.')
    nav = f'<nav class="browse-category-nav cases-nav" id="case-subjects" aria-label="{("案例主题" if zh else "Case subjects")}">{"".join(navigation)}</nav>' if navigation else ''
    empty = '' if ordered else f'<p class="cases-empty">{("当前目录还没有案例条目。" if zh else "No case studies are currently listed.")}</p>'
    review_title = '软件重建产物评审' if zh else 'Software reconstruction artifact reviews'
    review_intro = ('核查 REA 工作流与独立重建的实际产物，每项保留原始来源和已知局限。'
                    if zh else 'Review artifacts from REA workflows and independent reconstructions. Each entry retains its original sources and known limits.')
    review_dimensions = ([('复现范围', '已实现功能、已知缺口及必需的原始素材。'),
                          ('产物入口', '原始代码、发布包或演示。'),
                          ('证据与归因', '固定来源、复核日期与 REA 的实际角色。')]
                         if zh else [('Reconstruction scope', 'Implemented features, known gaps and required original assets.'),
                                     ('Available artifacts', 'Original code, releases or demos.'),
                                     ('Evidence and attribution', 'Pinned sources, review dates and documented REA roles.')])
    criteria = ''.join(f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>' for label, value in review_dimensions)
    review = (f'<section class="case-review-method" id="review-method" aria-labelledby="review-method-title">'
              f'<h2 id="review-method-title">{review_title}</h2>'
              f'<details><summary>{"评审标准" if zh else "Review criteria"}</summary>'
              f'<p>{review_intro}</p><dl>{criteria}</dl></details></section>')
    shown = f'<p class="case-range">{CASE_PAGE_TEXT[language][4].format(a=f"{start + 1:,}", b=f"{start + len(rows):,}", n=f"{len(ordered):,}")}</p>' if total_pages > 1 else ''
    pager = _case_pager(page, total_pages, language)
    content = f'''<div class="cases-collection" data-case-count="{len(ordered)}" data-curated-count="{len(resources)}" data-case-page="{page}">
{review}
<div class="browse-actions"><a class="button button-primary" href="{search}">{('搜索案例' if zh else 'Search cases')}</a><a class="button button-outline" href="{prefix}/resources/">{('全部精选资源' if zh else 'All resources')}</a>{_suggest_link(repository_url, 'case-study.yml', '推荐重建案例' if zh else 'Suggest a case study')}</div>
<details class="cases-note"><summary>{('关于这些案例' if zh else 'About these cases')}</summary><p>{escape(note)}</p></details>{nav}{shown}{''.join(sections)}{empty}{pager}
</div>'''
    return content, items


def _document(*, site_url: str, repository_url: str, path: str, language: str,
              title: str, description: str, content: str, schema: dict | None,
              assets: dict, icon_stylesheet: str | None, noindex: bool = False,
              main_class: str = '', extra_styles: tuple[str, ...] = (),
              source_export: str = 'source-index.json', alternates: str = '', page_head: str = '',
              trail: list[tuple[str, str]] | None = None, heading: str | None = None) -> str:
    if source_export not in ('source-index.json', 'source-published.json'):
        raise ValueError('Unsupported repository export route')
    zh = language == 'zh'
    locale = 'zh-CN' if zh else 'en'
    root = '/zh/' if zh else '/'
    english_path = path.removeprefix('/zh') if zh else path
    chinese_path = '/zh' + english_path
    counterpart = english_path if zh else chinese_path
    canonical = site_url + path
    metadata = '<meta name="robots" content="noindex">' if noindex else f'''<link rel="canonical" href="{_url(canonical)}">
  <link rel="alternate" hreflang="en" href="{_url(site_url + english_path)}">
  <link rel="alternate" hreflang="zh-CN" href="{_url(site_url + chinese_path)}">
  <link rel="alternate" hreflang="x-default" href="{_url(site_url + english_path)}">''' + (f'\n  {alternates}' if alternates else '')
    globe_icon = '<span class="icon fa-symbol fa-globe" aria-hidden="true"></span>' if icon_stylesheet else ''
    github_icon = ('<span class="icon fa-symbol fa-github" aria-hidden="true"></span>' if icon_stylesheet
                   else '<span class="icon browse-github-fallback" aria-hidden="true">GH</span>')
    # A 404 page answers any missing path, so its language link opens the other homepage.
    counterpart = ('/' if zh else '/zh/') if english_path == '/404.html' else counterpart
    language_link = f'<a class="browse-language" href="{counterpart}" lang="{("en" if zh else "zh-CN")}" hreflang="{("en" if zh else "zh-CN")}">{globe_icon}<span>{("English" if zh else "简体中文")}</span></a>'
    prefix = '/zh' if zh else ''
    # The 404 templates have no canonical address or language counterpart.
    document_title = page_title(title)
    head_description = meta_description(description)
    social = open_graph_meta(language=language, title=document_title, description=head_description,
                             image_url=site_url + assets['social'],
                             url=None if noindex else canonical, paired=not noindex)
    footer = ('原创说明和代码采用 MIT 许可；上游描述与链接项目保留各自的许可。' if zh
              else 'Original editorial content and code: MIT. Upstream descriptions and linked projects retain their own licenses.')
    extra_css = ''.join(f'\n  <link rel="stylesheet" href="{escape(href, quote=True)}">' for href in extra_styles)
    page_class = ' ' + escape(main_class, quote=True) if main_class else ''
    # The visible trail matches the BreadcrumbList: earlier steps link, the last names this page.
    steps = trail or [(title, canonical)]
    crumbs = ''.join(f'<span aria-hidden="true">/</span><a href="{escape(url.removeprefix(site_url), quote=True)}">{escape(name)}</a>' for name, url in steps[:-1])
    crumbs += f'<span aria-hidden="true">/</span><span aria-current="page">{escape(steps[-1][0])}</span>'
    main_open = (f'<main id="discovery-content" class="{page_class.strip()}">{page_head}' if page_head else f'''<main id="discovery-content" class="shell browse-main{page_class}">
  <nav class="browse-breadcrumbs" aria-label="{('当前位置' if zh else 'Breadcrumb')}"><a href="{root}">{('首页' if zh else 'Home')}</a>{crumbs}</nav>
  <section class="collection-intro browse-intro"><p class="eyebrow">{('逆向工程资源集合' if zh else 'THE REVERSE ENGINEERING COLLECTION')}</p><h1>{escape(heading or title)}<span class="title-dot" aria-hidden="true">.</span></h1><p>{escape(description)}</p></section>''')
    return f'''<!doctype html>
<html lang="{locale}"{(' data-icon-set="fontawesome"' if icon_stylesheet else '')}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {THEME_COLOR_META}
  <title>{escape(document_title)}</title>
  <meta name="description" content="{escape(head_description, quote=True)}">
  {metadata}
  {social}
  <link rel="icon" href="{assets['favicon']}" type="image/svg+xml">
  <link rel="stylesheet" href="{assets['styles']}">
  <link rel="stylesheet" href="{assets['browse']}">{extra_css}
  {('<link rel="stylesheet" href="' + escape(icon_stylesheet, quote=True) + '">' if icon_stylesheet else '')}
  {jsonld_script(schema) if schema else ''}
  {'' if noindex else jsonld_script(breadcrumb_schema(canonical, [('首页' if zh else 'Home', site_url + root), *(trail or [(title, canonical)])]))}
</head>
<body>
<a class="skip-link" href="#discovery-content">{('跳到内容' if zh else 'Skip to content')}</a>
<header class="site-header"><div class="shell header-inner">
  <a class="wordmark" href="{root}" aria-label="{('AwesomeREA.org 首页' if zh else 'AwesomeREA.org home')}"><img class="brand-mark" src="{assets['favicon']}" alt="" width="33" height="33" aria-hidden="true"><span>Awesome<span class="wordmark-rea">REA</span><span class="wordmark-domain">.org</span></span></a>
  <nav class="header-nav" aria-label="{('主导航' if zh else 'Main navigation')}">{language_link}<a class="github-link" href="{_url(repository_url)}" target="_blank" rel="noopener" aria-label="GitHub">{github_icon}<span>GitHub</span></a></nav>
</div></header>
{main_open}
  {content}
</main>
{site_footer(language, note=escape(footer), repository_url=repository_url, repository_export=source_export)}
</body>
</html>
'''


def build_discovery_pages(site_dir: Path, catalog: dict, source_index: dict | None, *,
                          withdrawals: dict | None = None) -> list[str]:
    """Write discovery assets and return their root-relative HTML sitemap paths, every static listing page included.

    ``catalog`` is the built catalog object with localized names and requirements.
    ``source_index`` is the full localized/scoped scan, including excluded records.
    Copy papers.json and the normal site assets into site_dir before this call.
    """
    site_dir = Path(site_dir)
    metadata = catalog.get('meta', {})
    site_url = metadata.get('site_url', 'https://awesomerea.org').rstrip('/')
    repository_url = metadata.get('repository_url', 'https://github.com/reacher-z/Awesome-REA').rstrip('/')
    _url(site_url)
    _url(repository_url)
    resources = catalog['resources']
    case_count = sum(record['kind'] == 'case-study' for record in resources)
    if len({record['id'] for record in resources}) != len(resources):
        raise ValueError('Duplicate curated IDs in discovery pages')
    scanned = [record for record in (source_index or {}).get('resources', []) if record.get('scan_status') == 'readme-scanned']
    excluded = sum(record.get('scope_status') == 'excluded' for record in scanned)
    out_of_scope, unavailable = exclusion_counts(scanned)
    browse_count = len(scanned) - excluded
    published = (source_index or {}).get('meta', {}).get('kind') == 'published-repository-selection'
    source_export = 'source-published.json' if published else 'source-index.json'
    paper_path = site_dir / 'papers.json'
    papers = json.loads(paper_path.read_text(encoding='utf-8')) if paper_path.is_file() else []
    if not isinstance(papers, list):
        raise ValueError('papers.json must contain a separate array of paper records')
    scan_date = str((source_index or {}).get('meta', {}).get('published_at' if published else 'completed_at') or '')[:10]
    assets = {key: _asset(site_dir, filename) for key, filename in (
        ('rea', 'rea.css'),
        ('styles', 'styles.css'), ('browse', 'browse.css'), ('favicon', 'favicon.svg'), ('social', 'social-card.png'))}
    icons = _IconStylesheet()
    index = site_dir / 'index.html'
    if index.is_file():
        icons.feed(index.read_text(encoding='utf-8'))
    groups = defaultdict(list)
    for record in resources:
        section = collection_section(record)
        if section not in SECTIONS:
            raise ValueError(f'Unknown curated collection section: {section}')
        for language in ('en', 'zh'):
            if not isinstance(record.get(f'description_{language}'), str):
                raise ValueError(f"{record['id']}: missing localized description")
            _requirements(record, language)
        groups[section].append(record)

    rendered, twins = {}, {}
    paths = []
    for language in ('en', 'zh'):
        zh = language == 'zh'
        locale = 'zh-CN' if zh else 'en'
        prefix = '/zh' if zh else ''
        path = prefix + '/resources/'
        title = RESOURCE_TEXT[language]['title']
        description = (f'{len(resources):,} 项工具、项目、集成、案例与参考资源，覆盖网站、游戏、应用、原生二进制、固件及通信协议。每个条目都保留一手来源链接、使用要求与复核日期。'
                       if zh else f'{len(resources):,} tools, projects, integrations, case studies, and references for websites, games, apps, native binaries, firmware, and communication protocols.')
        note = ('“来源已复核”表示说明已依据一手文档核对。完整的使用条件与来源列在各条目页面，本页显示其数量和复核日期。'
                if zh else 'Source-reviewed means descriptions were checked against primary documentation. Each entry page lists the full requirements and sources; this page shows their counts and the review date.')
        # Items identify the site's own entry pages, in the order the rows appear.
        # Each static page is indexed with its own canonical address, language pair and Markdown twin. The twin of
        # /resources/ lists the whole collection; a later page's twin lists that page's rows.
        pages = page_count(len(resources))
        for page in range(1, pages + 1):
            page_route = page_path(page, language)
            page_records = in_listing_order(groups, SECTIONS, page)
            page_title_text = title if page == 1 else f"{title} · {RESOURCE_TEXT[language]['page_title'].format(n=page).capitalize()}"
            first, last = (page - 1) * PER_PAGE + 1, (page - 1) * PER_PAGE + len(page_records)
            page_description = description if page == 1 else (f'第 {page}/{pages} 页，第 {first:,}–{last:,} 项。{description}' if zh
                                                               else f'Page {page} of {pages}, entries {first:,}–{last:,}. {description}')
            items = [{'name': (record.get('name_zh') or record['name']) if zh else record['name'], 'url': f"{site_url}{prefix}/resources/{record['id']}/"}
                     for record in page_records]
            content = resource_listing(resources, groups, SECTIONS, language, repository_url, page)
            rendered[page_route] = _document(site_url=site_url, repository_url=repository_url, path=page_route, language=language, title=page_title_text, description=page_description, content=content,
                                             schema=collection_page_schema(site_url + page_route, page_title_text, page_description, locale, items, site_url), assets=assets, icon_stylesheet=icons.href,
                                             source_export=source_export, main_class='page-resources', page_head=resource_page_head(resources, language, page), extra_styles=(assets['rea'],),
                                             trail=None if page == 1 else [(title, site_url + path), (RESOURCE_TEXT[language]['page_title'].format(n=page).capitalize(), site_url + page_route)],
                                             alternates=alternate_links(markdown=page_route + MARKDOWN, json_href='/api/v1/resources.json'))
            if page > 1:
                section_of = {record['id']: key for key, records in groups.items() for record in records}
                page_groups = defaultdict(list)
                for record in page_records:
                    page_groups[section_of[record['id']]].append(record)
                twins[page_route] = _collection_twin(site_url, page_route, language, page_title_text, page_description, page_groups, note,
                                                     json_url=site_url + '/api/v1/resources.json')
                paths.append(page_route)
        twins[path] = _collection_twin(site_url, path, language, title, description, groups, note, json_url=site_url + '/api/v1/resources.json')
        paths.append(path)

        path = prefix + '/cases/'
        title = '逆向工程案例合集' if zh else 'Reverse-engineering case studies'
        # Pages, counts and twins all count the rows case_order places, so they cannot drift apart.
        case_rows = case_order(resources)
        case_total = len(case_rows)
        description = (f'从 {len(resources):,} 项精选资源中筛选出的 {case_total:,} 个案例，保留重建方法、成果边界与原始证据，并按网站、游戏、应用等目标分组，可逐条打开条目查看来源与复核日期。'
                       if zh else f'{case_total:,} case studies from {len(resources):,} curated resources, with documented reconstruction methods, scope, and original evidence.')
        # Each static page is indexed like the /resources/ pages; /cases/index.md lists every case, a later page's twin its rows.
        case_page_total = max(1, -(-case_total // CASE_PER_PAGE))
        for page in range(1, case_page_total + 1):
            page_route = case_page_path(page, language)
            page_label = CASE_PAGE_TEXT[language][0].format(n=page)
            page_title_text = title if page == 1 else f'{title} · {page_label}'
            first, last = (page - 1) * CASE_PER_PAGE + 1, min(page * CASE_PER_PAGE, case_total)
            page_description = description if page == 1 else (f'第 {page}/{case_page_total} 页，第 {first:,}–{last:,} 个案例。{description}' if zh
                                                               else f'Page {page} of {case_page_total}, cases {first:,}–{last:,}. {description}')
            content, items = _case_collection(resources, language, site_url, repository_url, page)
            rendered[page_route] = _document(site_url=site_url, repository_url=repository_url, path=page_route, language=language, title=page_title_text, description=page_description, content=content,
                                             schema=collection_page_schema(site_url + page_route, page_title_text, page_description, locale, items, site_url), assets=assets, icon_stylesheet=icons.href,
                                             source_export=source_export, main_class='cases-main', extra_styles=(_asset(site_dir, 'cases.css'),),
                                             alternates=alternate_links(markdown=page_route + MARKDOWN), heading=title,
                                             trail=None if page == 1 else [(title, site_url + path), (page_label, site_url + page_route)])
            if page > 1:
                page_groups = defaultdict(list)
                for key, _, record in case_rows[first - 1:last]:
                    page_groups[key].append(record)
                twins[page_route] = _collection_twin(site_url, page_route, language, page_title_text, page_description, page_groups, None)
                paths.append(page_route)
        cases = {key: [record for record in records if record['kind'] == 'case-study'] for key, records in groups.items()}
        twins[path] = _collection_twin(site_url, path, language, title, description, cases, None)
        paths.append(path)

        path = prefix + '/about/'
        title = '关于合集与数据来源' if zh else 'About the collection and its sources'
        description = ('AwesomeREA.org 是逆向工程资源合集，收录工具、项目、案例和参考资料。本页说明它与上游 REA 项目的关系，并提供浏览入口、数据下载和来源索引。' if zh else 'AwesomeREA.org is a collection of reverse-engineering tools, projects, case studies, and references.')
        summary = (f'{len(resources):,} 项精选资源；{len(scanned):,} 个实际读取 README 的仓库；{browse_count:,} 个可浏览条目。{out_of_scope} 个超出范围的条目{unavailable_clause(unavailable, zh)}保留在完整扫描数据中。'
                   if zh else f'{len(resources):,} curated resources; {len(scanned):,} repositories whose READMEs were fetched; {browse_count:,} browsable entries. The {out_of_scope} out-of-scope entries{unavailable_clause(unavailable, zh)} remain in the complete scan data.')
        if published:
            summary = (f'{len(resources):,} 项精选资源；仓库发布选集包含 {len(scanned):,} 条已采集记录，其中 {browse_count:,} 条可浏览。{out_of_scope} 个范围排除条目{unavailable_clause(unavailable, zh)}保留在发布 JSON 中。'
                       if zh else f'{len(resources):,} curated resources; the published repository selection contains {len(scanned):,} captured records, including {browse_count:,} browsable entries. The {out_of_scope} scope-excluded entries{unavailable_clause(unavailable, zh)} remain in the published JSON.')
        if papers:
            summary += (f' 研究论文目录单独整理 {len(papers):,} 篇论文。'
                        if zh else f' The paper bibliography lists {len(papers):,} papers.')
        evidence = ('精选说明依据一手来源核对，并保留使用条件和复核日期。自动扫描记录来源、时间、README 字节数、Git blob 标识和 SHA-256。'
                    if zh else 'Curated descriptions are checked against primary sources, with requirements and review dates retained. Automated scans record sources, timestamps, README byte counts, Git blob identifiers, and SHA-256 hashes.')
        if scan_date:
            evidence += ((f' 选集发布日期：{scan_date} UTC。' if zh else f' Selection published: {scan_date} UTC.')
                         if published else (f' 最新扫描快照：{scan_date} UTC。' if zh else f' Latest scan snapshot: {scan_date} UTC.'))
        scope = ('自动发现与精选资源分开维护。范围排除决定绑定具体 README 哈希，并保留双语原因。分类来自元数据。'
                 if zh else 'Automatic discovery and curation are kept apart. Scope exclusions are tied to recorded README hashes and include bilingual reasons. Categories derive from metadata.')
        licensing = ('本仓库原创说明和代码采用 MIT 许可。上游项目及其描述保留各自许可；许可证标识仅是采集时元数据。生成的双语索引保留 description_original 上游原文，翻译由 AI 辅助完成。'
                     if zh else 'Original editorial content and code in this repository use the MIT license. Upstream projects and their descriptions retain their own licenses; license identifiers are metadata snapshots. The generated bilingual index preserves upstream text as description_original, and translations are AI-assisted.')
        maintenance = ('合集在公开的 reacher-z/Awesome-REA 仓库中维护。每个条目都通过评审后的 pull request 进入目录；复核者会检查一手链接、描述、使用条件与日期，再决定合并。评审流程与投稿表单均公开。'
                       if zh else 'The catalog is maintained in the public reacher-z/Awesome-REA repository. Every entry arrives through a reviewed pull request; reviewers check the primary link, description, requirements and dates before merge. The review process and contribution forms are public.')
        selection = ('当一个条目记录逆向工程工具、重建项目、案例、论文或数据集，并附一手来源时，才会进入合集。本站不对项目做质量排名，不售卖展示位置，也不声称与被收录项目存在隶属关系。'
                     if zh else 'An entry joins the catalog when it documents a reverse-engineering tool, reconstruction, case study, paper or dataset with a primary source. The site does not rank projects by quality, sell placement or claim affiliation with the projects it lists.')
        cadence = ('系统每 12 小时扫描一次 README。精选条目的新增与修正随审核通过的 PR 合并。每次生产部署后都会重建 sitemap、Atom feed 和 IndexNow 通知，让搜索引擎看到变化页面。'
                   if zh else 'Automated README scans run every 12 hours. Curated additions and corrections land through reviewed pull requests. Sitemaps, Atom feeds and IndexNow notifications are rebuilt after each production deployment, so search engines see changed pages without a manual submission.')
        corrections = ('纠错、移除请求和新资源建议都通过 /contribute/ 链接的公开 GitHub 表单提交。修改条目会保留证据链接与复核日期；移除决定与目录分开记录。'
                       if zh else 'Corrections, removal requests and new suggestions use the public GitHub forms linked from /contribute/. A correction keeps the record evidence link and review date; removal decisions are recorded separately from the catalog.')
        facts = [('收录范围' if zh else 'What is collected', summary), ('来源与更新' if zh else 'Evidence and updates', evidence), ('范围与复核' if zh else 'Scope and review', scope), ('语言与许可' if zh else 'Languages and licenses', licensing), ('维护与评审' if zh else 'Maintenance and review', maintenance), ('收录标准与独立性' if zh else 'Selection and independence', selection), ('更新频率' if zh else 'Update cadence', cadence), ('纠错与联系' if zh else 'Corrections and contact', corrections)]
        # Same wording as the README About sections; the label comes from the shared relationship vocabulary.
        documentation_label = RELATIONSHIPS['official-documentation'][1 if zh else 0]
        rea_text = (f'是单独维护的上游 CLI 与 MCP 项目，本合集因其得名。条目标签及“{documentation_label}”等关系标注中的 REA 均指该项目。'
                    if zh else f"is a separate upstream CLI and MCP project, and this collection takes its name from it. “REA” in entry tags and labels such as “{documentation_label}” refers to that project.")
        rea = f'<a href="{_url(REA_REPOSITORY_URL)}">{("REA（Reverse Engineer Anything）" if zh else "REA (Reverse Engineer Anything)")}</a> {escape(rea_text)}'
        fact_cards = f'<section class="source-card browse-repository"><h2>{("与 REA 的关系" if zh else "REA and this collection")}</h2><p class="card-description">{rea}</p></section>'
        fact_cards += ''.join(f'<section class="source-card browse-repository"><h2>{escape(heading)}</h2><p class="card-description">{escape(text)}</p></section>' for heading, text in facts)
        companion_url = 'https://aicanwhat.com/zh/' if zh else 'https://aicanwhat.com/'
        companion_description = ('收录 AI 参与开发的游戏、网站与应用，以及智能体训练和评测使用的环境、基准和数据集。每个项目保留原始来源、开发方式说明和使用限制。'
                                 if zh else 'A directory of games, websites, and apps made with AI, plus environments, benchmarks, and datasets for training and evaluating agents. Each project retains original sources, development evidence, and practical limits.')
        fact_cards += f'<section class="source-card browse-repository"><h2>{("相关目录" if zh else "Companion directory")}</h2><p class="card-description"><a href="{companion_url}">AI Can What?</a> — {companion_description}</p></section>'
        links = _about_link_groups(site_dir, language, repository_url, source_index, source_export, published, withdrawals)
        content = f'<div class="source-results">{fact_cards}</div><section class="about-links" aria-labelledby="about-links-heading"><div class="browse-topline"><h2 id="about-links-heading">{("浏览、下载与来源" if zh else "Browse, download, and inspect sources")}</h2></div>{links}</section>'
        catalog_date = latest(record_date(record) for record in [*resources, *papers])
        schema = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'AboutPage', 'url': site_url + path, 'name': title, 'description': description, 'inLanguage': locale,
             'about': website_reference(site_url), 'publisher': publisher_reference(site_url), 'mainEntity': {'@id': site_url + path + '#dataset'}},
            dataset_node(site_url, language, catalog_date)]}
        rendered[path] = _document(site_url=site_url, repository_url=repository_url, path=path, language=language, title=title, description=description, content=content, schema=schema, assets=assets, icon_stylesheet=icons.href, source_export=source_export)
        paths.append(path)

        path = prefix + '/tools/'
        title = '逆向工程工具：实用起步清单' if zh else 'Reverse Engineering Tools: A Practical Starting List'
        description = ('按任务分组的逆向工程工具起步清单，覆盖反汇编、调试、Android、游戏、固件、网站与协议；每个工具链接到带使用条件、一手来源和复核日期的精选条目。'
                       if zh else 'A practical starting list of reverse-engineering tools grouped by task, each linking to the curated entry with requirements, primary source and review date.')
        by_id = {record['id']: record for record in resources}
        groups_html, schema_items = [], []
        for heading_en, heading_zh, identifiers in TOOL_HUB:
            rows = [by_id[identifier] for identifier in identifiers if identifier in by_id]
            if not rows:
                continue
            cards = []
            for record in rows:
                name = (record.get('name_zh') or record['name']) if zh else record['name']
                href = f"{prefix}/resources/{record['id']}/" if not zh else f"/zh/resources/{record['id']}/"
                text = record.get(f'description_{language}') or ''
                first = text.split('. ')[0].strip()
                if zh:
                    first = text.split('。')[0].strip() + '。'
                cards.append(f'<li><a href="{escape(href, quote=True)}"><strong>{escape(name)}</strong></a> — {escape(first)}</li>')
                schema_items.append({'name': name, 'url': site_url + href, 'description': first})
            groups_html.append(f'<section class="source-card browse-repository"><h2>{escape(heading_zh if zh else heading_en)}</h2>'
                               f'<ul class="card-description">{"".join(cards)}</ul></section>')
        intro = ('这份清单按任务而不是按星标排列，目标是给第一次接触逆向工程的人一个可执行的起点。每个工具都链接到精选条目，条目里记录了平台、输入、许可和复核日期；完整目录按目标领域和证据等级组织。'
                 if zh else 'This list is grouped by task, not ranked by stars. Each tool links to its curated entry with platforms, inputs, license and review date. The full catalog organizes the same material by target domain and evidence level.')
        content = (f'<div class="source-results">{ "".join(groups_html) }</div>'
                   f'<section class="about-links"><div class="browse-topline"><h2>{("继续浏览" if zh else "Where to go next")}</h2></div>'
                   f'<p>{escape(intro)}</p><p><a href="{prefix}/browse/reverse-engineering/">{("通用工具与资源合集" if zh else "General tools and collections")}</a> · '
                   f'<a href="{prefix}/resources/">{("完整精选目录" if zh else "Full curated catalog")}</a> · '
                   f'<a href="{prefix}/papers/">{("研究论文" if zh else "Research papers")}</a> · '
                   f'<a href="{prefix}/contribute/">{("提交工具" if zh else "Suggest a tool")}</a></p></section>')
        schema = collection_page_schema(site_url + path, title, description, 'zh-CN' if zh else 'en', schema_items, site_url)
        rendered[path] = _document(site_url=site_url, repository_url=repository_url, path=path, language=language,
                                   title=title, description=description, content=content, schema=schema,
                                   assets=assets, icon_stylesheet=icons.href, source_export=source_export)
        paths.append(path)

        path = prefix + '/contribute/'
        title = CONTRIBUTION_TITLES[int(zh)]
        description = ('向 Awesome REA 推荐逆向工程工具、重建案例和论文：GitHub 表单、Agent 贡献指南、一手证据、双语字段、校验和 PR 提交流程。'
                       if zh else 'Submit reverse-engineering tools, reconstruction cases and papers to Awesome REA: GitHub forms, agent guidance, primary evidence and validation.')
        schema = {'@context': 'https://schema.org', '@type': 'WebPage', 'url': site_url + path,
                  'name': title, 'description': description, 'inLanguage': locale,
                  'isPartOf': website_reference(site_url), 'publisher': publisher_reference(site_url)}
        rendered[path] = _document(site_url=site_url, repository_url=repository_url, path=path,
            language=language, title=title, description=description,
            content=contribution_content(repository_url, language), schema=schema,
            assets=assets, icon_stylesheet=icons.href, source_export=source_export)
        paths.append(path)

    # Remove only this generator's former route outputs; redirects belong to the site build.
    for legacy in ('curated', 'zh/curated'):
        directory = site_dir / legacy
        if directory.is_dir():
            shutil.rmtree(directory)
    # Older links name a row or section of the single-page listing; site.js looks up its static page here.
    record_pages, section_pages = listing_pages(groups, SECTIONS)
    page_index = {**record_pages, **{f'heading-{key}': page for key, page in section_pages.items()}, **section_pages}
    (site_dir / 'resources').mkdir(parents=True, exist_ok=True)
    (site_dir / 'cases').mkdir(parents=True, exist_ok=True)
    (site_dir / 'cases' / 'pages.json').write_text(json.dumps(case_pages(resources), separators=(',', ':'), sort_keys=True) + '\n', encoding='utf-8')
    (site_dir / 'resources' / 'pages.json').write_text(json.dumps(page_index, separators=(',', ':'), sort_keys=True) + '\n', encoding='utf-8')
    for path, document in rendered.items():
        destination = site_dir / path.lstrip('/') / 'index.html'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(document, encoding='utf-8')
        if path in twins:
            (destination.parent / MARKDOWN).write_text(twins[path], encoding='utf-8')

    paper_summary = (f' The bibliography lists {len(papers)} research papers.' if papers else '')
    from build_repository_index import CATEGORIES as REPOSITORY_CATEGORIES
    browsable = [record for record in scanned if record.get('scope_status') != 'excluded']
    category_lines = '\n'.join(
        f'- [{labels[0]}]({site_url}/browse/{slug}/{MARKDOWN}): {sum(record.get("category") == slug for record in browsable):,} automatically discovered repositories (unreviewed); Chinese: {site_url}/zh/browse/{slug}/{MARKDOWN}'
        for slug, labels in REPOSITORY_CATEGORIES.items())
    categories = f'''## Repository categories

{category_lines}

''' if browsable else ''
    llms = f'''# Awesome REA (Awesome Reverse Engineering Anything)

> Awesome REA (AwesomeREA.org) is a bilingual (English, Simplified Chinese) catalog of {len(resources):,} source-reviewed reverse-engineering tools, projects, integrations and case studies, plus {len(papers):,} research papers, for websites, games, apps, native binaries, firmware and communication protocols. Fetch any entry as Markdown with `curl -sL {site_url}/<resources|papers>/<id>/index.md`.

The collection contains {len(resources):,} source-reviewed curated resources and {len(papers):,} research papers. Repository records from automated README scans are listed by category below.

Source review checks descriptions against primary documentation. Repository descriptions have AI-assisted English and Simplified Chinese translations; description_original retains available upstream text. New oversized descriptions are omitted with length and SHA-256 evidence in description_omission. Upstream content keeps its own license.

Every listing, category and entry page has a Markdown version named `index.md` beside it, linked from the page with `<link rel="alternate" type="text/markdown">`. Entry pages also have a bilingual `record.json`, and category pages an `index.json`. The links below point to the Markdown versions.

## Collections

- [Curated resources]({site_url}/resources/{MARKDOWN}): All curated entries by section, each linking its own Markdown page with requirements, evidence links and review dates.
- [Case studies]({site_url}/cases/{MARKDOWN}): {case_count} documented cases, a subset of the curated resources, with full descriptions and source evidence.
- [API guide]({site_url}/api/{MARKDOWN}): Endpoints, fields, update frequency and versioning of the static JSON and CSV API.
- [Research papers]({site_url}/papers/{MARKDOWN}): A separate research bibliography, each paper linking its own Markdown page.
- [Repository directory]({site_url}/browse/{MARKDOWN}): Static categories of automatically discovered public repositories (unreviewed).
- [Editorial survey]({site_url}/survey/{MARKDOWN}): A bilingual, separately versioned synthesis of the collection’s evidence, methods and limits.
- [About and provenance]({site_url}/about/{MARKDOWN}): Scope, source methods, counts, translations, and licenses.
- [Contribute to Awesome REA]({site_url}/contribute/{MARKDOWN}): Submission forms, primary-evidence requirements and the PR workflow for humans and agents.

{categories}## 简体中文

- [精选资源]({site_url}/zh/resources/{MARKDOWN}): 精选条目、使用条件、来源链接与复核日期。
- [案例合集]({site_url}/zh/cases/{MARKDOWN}): {case_count} 个案例，是精选资源的子集，保留完整说明与来源证据。
- [研究论文]({site_url}/zh/papers/{MARKDOWN}): 单独维护的研究文献目录。
- [仓库目录]({site_url}/zh/browse/{MARKDOWN}): 自动发现的公开仓库分类（未审核）。
- [专题综述]({site_url}/zh/survey/{MARKDOWN}): 综合比较证据、方法与边界的双语编辑性综述，单独版本化。
- [关于与来源]({site_url}/zh/about/{MARKDOWN}): 收录范围、来源方法、数量、翻译与许可。
- [投稿与参与贡献]({site_url}/zh/contribute/{MARKDOWN}): 人工与 Agent 的提交表单、一手证据要求和 PR 流程。
- [静态 API 说明]({site_url}/zh/api/{MARKDOWN}): 端点、字段与更新频率。

## Read with a command

- [Agent guide]({site_url}/AGENTS.md): Copy-paste commands for the pages, JSON API, search, full-text file, sitemap, dataset and BibTeX. The same file is at {site_url}/agents.md and {site_url}/agents.txt.
- Read any entry by ID: `curl -sL {site_url}/resources/<id>/index.md` or `curl -sL {site_url}/papers/<id>/index.md`; Chinese under `/zh/`. Each file starts with YAML front matter (title, url, updated, type).
- Read a paper from a terminal with its arXiv ID: `hf papers read <arxiv-id>`.

## Contribute with an agent

- [Repository agent instructions]({repository_url}/blob/main/AGENTS.md): Start here before editing the repository.
- [Agent contribution guide]({repository_url}/blob/main/docs/agent-contributing.md): Deduplicate, review primary sources, edit the right data, run checks and submit an authenticated GitHub PR.
- [Agent 投稿指南]({repository_url}/blob/main/docs/agent-contributing.zh-CN.md): 中文提交、证据和校验说明。
- [Catalog schema]({repository_url}/blob/main/data/README.md): Authoritative resource and paper fields and classification vocabulary.

## Optional

- [Full catalog in Markdown]({site_url}/llms-full.txt): Index of the parts that together hold every curated resource and paper, with requirements, limits and sources.
- [完整目录（Markdown）]({site_url}/zh/llms-full.txt): 全部精选资源与论文的中文版，按分卷列出。
- [Sitemap index]({site_url}/sitemap.xml): Every canonical page, with its languages and data-derived modification dates.

### API and feeds

- [Resources JSON]({site_url}/api/v1/resources.json): Every curated resource with stable IDs, bilingual text, requirements, evidence, evidence level (Level 0/1/2 + Unknown), demo preview and review dates; CSV at {site_url}/api/v1/resources.csv.
- [Papers JSON]({site_url}/api/v1/papers.json): The bibliography with identifiers, dates and limits; CSV at {site_url}/api/v1/papers.csv.
- [Categories JSON]({site_url}/api/v1/categories.json): Curated categories, sections, kinds and targets with counts, plus the repository categories.
- [Candidates JSON]({site_url}/api/v1/candidates.json): Unreviewed automated discoveries and followed-source leads.
- [Changes JSON]({site_url}/api/v1/changes.json): Additions, source reviews and discovery batches of the last 30 days.
- [JSON Schema]({site_url}/api/v1/schema.json): The schema every API file declares.
- [Atom feed]({site_url}/feed.xml) and [JSON Feed]({site_url}/feed.json): Newly added entries; Chinese at {site_url}/zh/feed.xml and {site_url}/zh/feed.json.

### Public data and sources

- [Data manifest]({site_url}/data-manifest.json): Curated resources and papers only, with separate counts, file URLs, sizes and SHA-256 checksums; repository-discovery exports are listed separately below.
- [Clone the public catalog]({repository_url}): Run `git clone {repository_url}.git`, then read `data/README.md` for the curated JSON source files and Chinese translations. No installation or build is required to read the data.
- [Curated records JSONL]({site_url}/downloads/records.jsonl): One resource or paper per line; preserves source evidence, bilingual descriptions and limitations.
- [Curated catalog JSON]({site_url}/catalog.json): Curated descriptions and source evidence.
- [Full repository index JSON]({site_url}/source-index.json): All scan records, original descriptions, translations, hashes, and exclusions; omit scope_status=excluded when reconstructing the browse list.
- [Browsable repository JSON]({site_url}/source-browser.json): Compact visible records. Follow `meta.full_export` for the complete companion and verify `meta.full_export_sha256`; the metadata selects the preserved baseline or a ready published selection.
- [Paper metadata JSON]({site_url}/papers.json): The separate research bibliography.
- [Hugging Face dataset mirror](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA): Parquet and JSONL exports for resources, papers, cases, repositories, discoveries and leads, refreshed every 2 hours.
- [Public source repository]({repository_url}): Bilingual READMEs, contribution rules, code, and data definitions.
- [Choose an issue form]({repository_url}/issues/new/choose): Suggest a resource, case, paper or correction.
- [Scan methodology]({repository_url}/blob/main/docs/source-scan.md): Collection and scope-review methods.

This file is a navigation aid. Crawl policy is published in [robots.txt]({site_url}/robots.txt).
'''
    if published:
        llms = llms.replace(f'- [Full repository index JSON]({site_url}/source-index.json): All scan records, original descriptions, translations, hashes, and exclusions; omit scope_status=excluded when reconstructing the browse list.',
            f'- [Published repository selection JSON]({site_url}/source-published.json): Published records, original descriptions, translations, hashes, exclusions and per-source capture totals; omit scope_status=excluded when reconstructing the browse list.\n- [Canonical capture baseline JSON]({site_url}/source-index.json): The preserved original complete canonical scan export.')
    (site_dir / 'llms.txt').write_text(llms, encoding='utf-8')
    # Cloudflare Pages answers a miss with the nearest 404.html up the path, so /zh/ misses get zh/404.html.
    for language in ('en', 'zh'):
        zh = language == 'zh'
        prefix = '/zh' if zh else ''
        # The footer's section names; /about/ and /contribute/ stay in the footer below.
        sections = ''.join(f'<li><a href="{prefix}{path}">{(chinese if zh else english)}</a></li>'
                           for path, english, chinese in SECTION_LINKS if path not in ABOUT_EXCLUDED_SECTIONS)
        # A plain GET form: the homepage reads ?q= into its curated search, so no script is needed here.
        content = f'''<div class="not-found"><form class="not-found-search" action="{prefix}/#catalog" method="get" role="search">
  <label for="not-found-query">{('搜索精选资源' if zh else 'Search the curated collection')}</label>
  <div class="not-found-field"><input id="not-found-query" name="q" type="search" maxlength="240" autocomplete="off" placeholder="{('工具、项目、案例……' if zh else 'Tools, projects, cases…')}"><button class="button button-primary" type="submit">{('搜索' if zh else 'Search')}</button></div>
</form>
<nav class="not-found-sections" aria-label="{('合集栏目' if zh else 'Collection sections')}"><h2>{('或打开栏目' if zh else 'Or open a section')}</h2><ul>{sections}</ul></nav></div>'''
        title = '页面不存在' if zh else 'Page not found'
        description = '这个地址没有对应的合集页面。可以搜索精选资源，或从下方栏目继续浏览。' if zh else 'This address does not match a page in the collection. Search the curated resources or continue from a section below.'
        destination = site_dir / prefix.lstrip('/') / '404.html'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(_document(site_url=site_url, repository_url=repository_url, path=prefix + '/404.html', language=language, title=title, description=description, content=content, schema=None, assets=assets, icon_stylesheet=icons.href, source_export=source_export, noindex=True), encoding='utf-8')
    return paths
