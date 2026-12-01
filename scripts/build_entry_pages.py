"""Render bilingual detail pages for reviewed catalog records, never scan records."""
from __future__ import annotations

from collections import defaultdict
from html import escape
from pathlib import Path
import re
from urllib.parse import quote, urlencode, urlsplit

from artifact_links import github_repository
from build_home import COPY as HOME_COPY, EVIDENCE_DETAIL, PINNED, is_unknown_evidence
from build_discovery_pages import PRIMARY_SOURCE_LABEL, SECTIONS, case_page_path, case_pages, jsonld_script, publication_keys
from build_paper_pages import AUTHORS_OMITTED, STATUS_LABELS, authors_omitted, bibtex_text, formatted_date, scholarly_article
from resource_listing import listing_pages, record_href, section_href
from build_readme import (CATEGORIES, KIND_LABELS, RELATIONSHIPS, REQUIREMENTS_LABEL, TARGETS, collection_section,
                          section_order)
from agent_formats import (MARKDOWN, source_status, RECORD_JSON, alternate_links, json_text, paper_markdown, paper_record,
                           record_json_route, resource_markdown, resource_record)
from evidence_links import evidence_link
from open_graph import THEME_COLOR_META, open_graph_meta
from page_metadata import page_title, paper_description, resource_description
from structured_data import evidence_urls, publisher_reference, resource_entity
from requirement_facets import item_html, ordered_items
from repository_metadata import repository_facts
from repository_stats import REPOSITORY, compact_count, star_count
from site_footer import site_footer

MARKER = '<!-- Generated curated entry page. -->'
REPOSITORY_URL = 'https://github.com/reacher-z/Awesome-REA'
# What the classifier observed, keyed by its reason string in data/evidence-classes.json; tests require every reason in the data to be listed.
EVIDENCE_REASONS = {
    'case study: download and demo exist, scope stays partial': (
        'Download and demo observed; the case covers part of the target software.', '有下载方式和演示；案例覆盖目标软件的一部分。'),
    'complete evidence for a tool, integration, guide or analysis entry': (
        'Code, documentation, download and demo observed for a tool, integration, guide or analysis entry.', '工具、集成、指南或分析条目，有代码、文档、下载方式和演示。'),
    'analysis entry with complete evidence': (
        'Code, documentation, download and demo observed for an analysis entry.', '分析条目，有代码、文档、下载方式和演示。'),
    'full reconstruction candidate: Class 0 requires manual scope review': (
        'Code, documentation, download and demo observed; a full-reconstruction candidate for manual Level 0 review.', '有代码、文档、下载方式和演示；完整复现候选，待人工复核 Level 0。'),
    'full reconstruction candidate: Class 0 requires manual review': (
        'Code, documentation, download and demo observed; a full-reconstruction candidate for manual Level 0 review.', '有代码、文档、下载方式和演示；完整复现候选，待人工复核 Level 0。'),
    'download and demo exist, but docs do not cover the full feature set': (
        'Download and demo observed; the documentation covers part of the feature set.', '有下载方式和演示；文档覆盖部分功能。'),
    'download and demo exist, but the described scope is a partial feature or patch': (
        'Download and demo observed; the described scope is one feature or patch.', '有下载方式和演示；描述的范围是单个功能或补丁。'),
    'case study demo is documented but docs do not cover the full feature set': (
        'Demo documented; the documentation covers part of the feature set.', '有文档记录的演示；文档覆盖部分功能。'),
    'code and docs only: no download method and no demo': (
        'Code and documentation observed; no download method or demo found.', '有代码和文档；未发现下载方式或演示。'),
    'code and docs only: no demo': (
        'Code, documentation and a download method observed; no demo found.', '有代码、文档和下载方式；未发现演示。'),
    'code and docs only: no download method': (
        'Code, documentation and a demo observed; no download method found.', '有代码、文档和演示；未发现下载方式。'),
    'no usable documentation at the code source': (
        'Code observed; no usable documentation found.', '有代码；未发现可用文档。'),
    'no code behind the entry URL': (
        'No code found behind the entry URL.', '条目链接后未发现代码。'),
}
for reason in tuple(EVIDENCE_REASONS):
    if 'Class 0' in reason:
        EVIDENCE_REASONS[reason.replace('Class 0', 'Level 0')] = EVIDENCE_REASONS[reason]

EVIDENCE_SCOPES = {'full': ('Full reconstruction', '完整复现'), 'partial': ('Partial', '部分范围'),
                   'analysis': ('Analysis, tool or guide', '分析、工具或指南'), 'notes': ('Notes', '笔记')}
# Issue forms whose `resource` input (a catalog ID or resource URL) accepts a URL prefill.
FEEDBACK_FORMS = (('broken-resource.yml', 'Correction', 'Report an outdated entry', '报告条目过时'),
                  ('translation.yml', 'Translation', 'Suggest a translation fix', '建议修正翻译'))


def entry_path(kind: str, identifier: str, language: str = 'en') -> str:
    if kind not in {'resource', 'paper'} or language not in {'en', 'zh'}:
        raise ValueError('Unknown entry kind or language')
    if not isinstance(identifier, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', identifier):
        raise ValueError('Entry IDs must be safe lowercase path identifiers')
    if kind == 'paper' and not identifier.startswith('paper-'):
        raise ValueError('Paper IDs must use the paper- prefix')
    return ('/zh' if language == 'zh' else '') + f'/{kind}s/{identifier}/'


def _text(record: dict, key: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{record.get("id")}: missing {key}')
    return value


PLATFORM_ORDER = ('windows', 'macos', 'linux', 'android', 'ios', 'web', 'freebsd', 'source', 'other')
PLATFORM_LABELS = {
    'windows': ('Windows', 'Windows'),
    'macos': ('macOS', 'macOS'),
    'linux': ('Linux', 'Linux'),
    'android': ('Android', 'Android'),
    'ios': ('iOS', 'iOS'),
    'web': ('Web', 'Web'),
    'freebsd': ('FreeBSD', 'FreeBSD'),
    'source': ('Source / package manager', '源码 / 包管理器'),
    'other': ('Other / unclassified', '其他 / 未分类'),
}


def _platform_packages(record: dict, language: str) -> str:
    """Latest-release and README package links, kept separate from requirements."""
    packages = record.get('platform_packages') or {}
    if not packages:
        return ''
    zh = language == 'zh'
    groups = []
    for key in PLATFORM_ORDER:
        items = packages.get(key) or []
        if not items:
            continue
        entries = []
        for item in items[:12]:
            name = str(item.get('name') or '')
            url = item.get('url')
            if url:
                entries.append(f'<li><a href="{escape(url, quote=True)}" target="_blank" rel="noopener">{escape(name)}</a></li>')
            else:
                entries.append(f'<li><code>{escape(name)}</code></li>')
        if len(items) > 12:
            entries.append(f'<li class="entry-platform-more">+{len(items) - 12}</li>')
        groups.append(f'<div class="entry-platform"><h3>{escape(PLATFORM_LABELS[key][int(zh)])}</h3><ul>{"".join(entries)}</ul></div>')
    note = ('Latest release assets and README install commands; the catalog did not install or run them.'
            if not zh else '来自最新 Release 产物与 README 安装命令；本目录未安装或运行。')
    return (f'<section class="entry-section entry-platforms" aria-labelledby="entry-platforms"><h2 id="entry-platforms">'
            f'{"发行包" if zh else "Release packages"}</h2><p class="entry-platform-note">{note}</p>'
            f'<div class="entry-platform-grid">{"".join(groups)}</div></section>')


def _requirements(record: dict, language: str) -> list[str]:
    value = record.get('requirements_zh' if language == 'zh' else 'requirements')
    if not isinstance(value, list) or not value or not all(isinstance(v, str) and v.strip() for v in value):
        raise ValueError(f'{record.get("id")}: missing localized requirements')
    return value


def _public_url(value: str) -> str:
    # Import lazily to keep all pipeline scripts independently importable.
    from validate import public_https_error
    if public_https_error(value):
        raise ValueError('Entry sources must be public HTTPS URLs without credentials')
    return escape(value, quote=True)


def _asset_url(value: str) -> str:
    if isinstance(value, str) and value.startswith('/') and not value.startswith('//'):
        if '\\' not in value and not any(c.isspace() or c in '<>"' for c in value):
            return escape(value, quote=True)
    return _public_url(value)


def _link(url: str, label: str, *, primary: bool = False) -> str:
    cls = 'entry-link entry-link-primary' if primary else 'entry-link'
    return f'<a class="{cls}" href="{_public_url(url)}" target="_blank" rel="noopener">{escape(label)} <span aria-hidden="true">↗</span></a>'


def _sources(urls: list[str], language: str) -> str:
    # Pinned GitHub file/directory links get a compact path label; the full URL stays the target and title.
    links = [f'<li>{evidence_link(url, _public_url(url), language)}</li>' for url in dict.fromkeys(urls)]
    return f'<section class="entry-section" aria-labelledby="entry-sources"><h2 id="entry-sources">{("一手来源" if language == "zh" else "Primary sources")}</h2><ol class="entry-sources">{"".join(links)}</ol></section>'


def feedback_urls(kind: str, record: dict, repository_url: str = REPOSITORY_URL) -> list[str]:
    """Prefilled correction and translation forms; values come only from the record's ID and English name."""
    identifier = record['id']
    entry_path(kind, identifier)
    name = _text(record, 'name' if kind == 'resource' else 'title')
    return [f'{repository_url}/issues/new?' + urlencode({'template': template, 'title': f'{prefix}: {name}', 'resource': identifier}, quote_via=quote)
            for template, prefix, _, _ in FEEDBACK_FORMS]


def _feedback(kind: str, record: dict, language: str, repository_url: str) -> str:
    labels = [form[3 if language == 'zh' else 2] for form in FEEDBACK_FORMS]
    # The collection's own issue forms may receive the site's origin as referrer; noopener isolates the tab.
    links = ''.join(f'<a href="{_public_url(url)}" target="_blank" rel="noopener">{escape(label)} <span aria-hidden="true">↗</span></a>'
                    for url, label in zip(feedback_urls(kind, record, repository_url), labels))
    return f'<p class="entry-feedback">{links}</p>'


def _definitions(items: list[tuple[str, str]]) -> str:
    return '<dl class="entry-facts">' + ''.join(f'<dt>{escape(label)}</dt><dd>{escape(value)}</dd>' for label, value in items) + '</dl>'


def _summary(items: list[tuple[str, str]]) -> str:
    """Compact header facts; values are trusted markup built by the caller."""
    return '<dl class="entry-summary">' + ''.join(f'<div><dt>{escape(label)}</dt><dd>{value}</dd></div>' for label, value in items) + '</dl>'


def evidence_class_badge(record: dict, language: str) -> str:
    """The Level 0/1/2 + Unknown badge and its meaning, as on the catalogue cards; '?' for Unknown."""
    zh = language == 'zh'
    if is_unknown_evidence(record):
        return f'<span class="evidence-class evidence-class-unknown">?</span> {escape(HOME_COPY[language]["unknown_title"])}'
    value = record.get('evidence_class')
    if value is None:
        return ''
    return f'<span class="evidence-class evidence-class-{int(value)}">L{int(value)}</span> {escape(EVIDENCE_DETAIL[int(value)][int(zh)])}'


def _evidence_preview(record: dict, language: str) -> str:
    text = HOME_COPY[language]
    if record.get('preview'):
        video = record.get('preview_kind') == 'video'
        alt = text['preview_video_alt' if video else 'preview_image_alt']
        # The caption names the image, so the image itself is not announced twice.
        return (f'<figure class="entry-preview"><img src="{_asset_url(record["preview"])}" alt="" '
                f'loading="lazy" decoding="async"><figcaption>{escape(alt)}</figcaption></figure>')
    if record.get('preview_kind') == 'demo':
        return f'<p class="entry-preview-demo">{escape(text["demo_note"])}</p>'
    return ''


def _evidence_section(record: dict, language: str, note: dict | None, repository_url: str) -> str:
    """What the evidence level rests on: observations, scope, any manual Level 0 review and the documented demo preview."""
    zh = language == 'zh'
    label = lambda en, cn: cn if zh else en
    if not evidence_class_badge(record, language):
        return ''
    facts = []
    reason = EVIDENCE_REASONS.get((note or {}).get('reason'))
    if reason and record.get('evidence_status') != 'unknown':
        facts.append((label('Observed', '观察到'), escape(reason[int(zh)])))
    scope = EVIDENCE_SCOPES.get(record.get('scope'))
    if scope:
        facts.append((label('Scope', '范围'), escape(scope[int(zh)])))
    review = record.get('evidence_review')
    if record.get('evidence_class') == 0 and review:
        reviewed = escape(str(review['reviewed_at'])[:10])
        version = escape(review['version'])
        facts.append((label('Manual review', '人工复核'),
                      f'{reviewed} · '
                      f'<a href="{_public_url(review["primary_evidence"])}" target="_blank" rel="noopener">{version} <span aria-hidden="true">↗</span></a>'))
    checked = str((note or {}).get('checked_at') or '')[:10]
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', checked):
        facts.append((label('Checked', '检查于'), checked))
    rows = ''.join(f'<dt>{escape(name)}</dt><dd>{value}</dd>' for name, value in facts)
    rows = f'<dl class="entry-facts">{rows}</dl>' if rows else ''
    guide = f'{repository_url}/blob/main/docs/evidence-classes{".zh-CN" if zh else ""}.md'
    return (f'<section class="entry-section entry-evidence" aria-labelledby="entry-evidence"><h2 id="entry-evidence">{label("Evidence", "证据")}</h2>'
            f'{_evidence_preview(record, language)}{rows}'
            f'<p class="entry-evidence-guide"><a href="{_public_url(guide)}" target="_blank" rel="noopener">'
            f'{label("How evidence levels are assigned", "证据档位的判定方法")} <span aria-hidden="true">↗</span></a></p></section>')


def _survey_discussion(sections: list[dict], language: str) -> str:
    if not sections:
        return ''
    prefix = '/zh' if language == 'zh' else ''
    links = []
    for section in sections:
        identifier = section['section']
        if not isinstance(identifier, str) or not re.fullmatch(r'[a-z][a-z0-9-]*', identifier):
            raise ValueError('Survey discussion links require safe section IDs')
        title = section['title'][language]
        if not isinstance(title, str) or not title.strip():
            raise ValueError('Survey discussion links require localized titles')
        links.append(f'<li><a href="{prefix}/survey/#{identifier}">{escape(title)}</a></li>')
    heading = '综述中的讨论' if language == 'zh' else 'Discussed in the survey'
    return (f'<section class="entry-section" aria-labelledby="entry-survey"><h2 id="entry-survey">{heading}</h2>'
            f'<ul class="entry-sources">{"".join(links)}</ul></section>')


def matching_entries(resources: list[dict], papers: list[dict]) -> dict[tuple[str, str], list[tuple[str, dict]]]:
    """Pair a resource and a paper only when both describe the same work.

    A match is the resource URL's exact GitHub repository root equalling a paper's code or
    project repository, or a shared DOI, arXiv ID or URL key. Names and evidence URLs that
    merely cite a paper never match.
    """
    matches = defaultdict(list)
    # Each resource's repository and publication keys, worked out once rather than once per paper.
    candidates = [(resource, github_repository(resource.get('url')), publication_keys(resource))
                  for resource in sorted(resources, key=lambda row: row['id'])]
    for paper in sorted(papers, key=lambda row: row['id']):
        repositories = {github_repository(paper.get(field), artifact=True) for field in ('code_url', 'project_url')} - {None}
        keys = publication_keys(paper)
        for resource, repository, resource_keys in candidates:
            if (repository and repository in repositories) or keys & resource_keys:
                matches[('resource', resource['id'])].append(('paper', paper))
                matches[('paper', paper['id'])].append(('resource', resource))
    return dict(matches)


def _related_entries(entries: list[tuple[str, dict]], language: str) -> str:
    """Link the same work's detail page in the other directory, in the page language."""
    if not entries:
        return ''
    zh = language == 'zh'
    links = []
    for kind, record in entries:
        if kind == 'paper':
            title, context = record['title_zh' if zh else 'title'], ('研究论文' if zh else 'Research paper')
        else:
            title, context = (record.get('name_zh') or record['name']) if zh else record['name'], ('精选资源' if zh else 'Curated resource')
        links.append(f'<li><a href="{entry_path(kind, record["id"], language)}">{escape(title)}</a>'
                     f' <span class="entry-source-context">{context}</span></li>')
    heading = '相关条目' if zh else 'Related entries'
    note = '依据相同的代码仓库或论文标识关联。' if zh else 'Matched by the same code repository or publication identifier.'
    return (f'<section class="entry-section" aria-labelledby="entry-related"><h2 id="entry-related">{heading}</h2>'
            f'<p>{note}</p><ul class="entry-sources">{"".join(links)}</ul></section>')


SIBLING_LIMIT = 6


def section_siblings(resources: list[dict], limit: int = SIBLING_LIMIT) -> dict[str, dict]:
    """Map each resource ID to its README section and up to ``limit`` following entries there.

    Sections list case studies first, then the other entries, in README order (section_order:
    Game case studies by reconstruction method, everything else in catalog order). The selection
    continues from each entry and wraps to the section start, so it is deterministic and every
    entry is linked from its neighbours.
    """
    groups = defaultdict(list)
    for record in resources:
        groups[collection_section(record)].append(record)
    # The /resources/ page that lists each entry and the page where each section starts.
    record_pages, section_pages = listing_pages(groups, SECTIONS)
    # The /cases/ page of each case study and of each subject section's first case.
    case_anchor_pages = case_pages(resources)
    related = {}
    for section, records in groups.items():
        ordered = section_order(section, records)
        cases = sum(record['kind'] == 'case-study' for record in ordered)
        for index, record in enumerate(ordered):
            following = ordered[index + 1:] + ordered[:index]
            related[record['id']] = {'section': section, 'siblings': following[:limit],
                                     'count': len(ordered), 'cases': cases,
                                     'page': record_pages.get(record['id'], 1), 'section_page': section_pages.get(section, 1),
                                     'case_page': case_anchor_pages.get(record['id'], 1),
                                     'case_section_page': case_anchor_pages.get(f'cases-{section}', 1)}
    return related


def _section_links(record: dict, language: str, related: dict) -> str:
    """Link sibling detail pages and the section on the listing pages; nothing for single-entry sections."""
    if not related or not related['siblings']:
        return ''
    zh = language == 'zh'
    prefix = '/zh' if zh else ''
    section = related['section']
    if section not in SECTIONS:
        raise ValueError(f'Unknown curated collection section: {section}')
    name = SECTIONS[section][int(zh)]
    items = ''.join(f'<li><a href="{entry_path("resource", sibling["id"], language)}">'
                    f'{escape((sibling.get("name_zh") or sibling["name"]) if zh else sibling["name"])}</a> '
                    f'<span class="entry-siblings-kind">· {escape(KIND_LABELS[sibling["kind"]][int(zh)])}</span></li>'
                    for sibling in related['siblings'])
    count = related['count']
    links = [f'<a href="{section_href(section, related.get("section_page", 1), language)}">'
             + (f'{name}分区全部 {count} 项资源' if zh else f'All {count} entries in {name}') + '</a>']
    if record['kind'] == 'case-study':
        links.append(f'<a href="{case_page_path(related.get("case_section_page", 1), language)}#cases-{section}">'
                     + (f'{name}案例（{related["cases"]}）' if zh else f'{name} case studies ({related["cases"]})') + '</a>')
    heading = f'同分区更多条目：{name}' if zh else f'More in {name}'
    # Distinct from the "Related entries" section, which pairs the same work across directories.
    return (f'<section class="entry-section entry-siblings" aria-labelledby="entry-siblings"><h2 id="entry-siblings">{escape(heading)}</h2>'
            f'<ul class="entry-sources">{items}</ul><p class="entry-siblings-all">{"".join(links)}</p></section>')


def _output_path(root: Path, relative: str) -> Path:
    current = root
    for part in ('', *Path(relative).parts):
        current /= part
        if current.is_symlink():
            raise ValueError('Entry output paths must not be symlinks')
    return current


def _bibtex_literal(value: str) -> str:
    replacements = {'\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
                    '_': r'\_', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    return ''.join(replacements.get(character, character) for character in value)


def resource_citation(record: dict, entry_url: str, language: str = 'en') -> tuple[str, str]:
    """BibTeX and a plain-text reference for a resource, from its name, URL, review date and entry address only."""
    reviewed = record['verified_at'][:10]
    bibtex = (f"@misc{{{record['id']},\n"
              f"  title = {{{{{_bibtex_literal(record['name'])}}}}},\n"
              f"  howpublished = {{\\url{{{record['url']}}}}},\n"
              f"  url = {{{record['url']}}},\n"
              f"  urldate = {{{reviewed}}},\n"
              f"  note = {{Awesome REA entry: \\url{{{entry_url}}}}}\n"
              '}')
    if language == 'zh':
        plain = f"{record['name']}。{record['url']}（访问于 {reviewed}）。Awesome REA 条目：{entry_url}"
    else:
        plain = f"{record['name']}. {record['url']} (accessed {reviewed}). Awesome REA entry: {entry_url}"
    return bibtex, plain


def _cite(record: dict, language: str, entry_url: str) -> str:
    zh = language == 'zh'
    bibtex, plain = resource_citation(record, entry_url, language)
    copy = '复制' if zh else 'Copy'
    def block(suffix, label, body):
        target = f'cite-{suffix}'
        return (f'<div class="entry-cite-block"><div class="entry-cite-head"><h3 id="{target}-label">{label}</h3>'
                f'<button type="button" class="entry-copy" data-copy="#{target}" aria-describedby="{target}-label">{copy}</button></div>'
                f'{body.replace("{target}", target, 1)}</div>')
    # A title such as {{DAILA}} would read as an unresolved template marker; &#123; keeps the copied text the same.
    code = escape(bibtex).replace('{{', '&#123;{')
    bib = block('bibtex', 'BibTeX', '<pre class="entry-cite-code" id="{target}"><code>' + code + '</code></pre>')
    text = block('text', '纯文本' if zh else 'Plain text', '<p class="entry-cite-text" id="{target}">' + escape(plain) + '</p>')
    return (f'<section class="entry-section entry-cite" id="cite" aria-labelledby="entry-cite"><h2 id="entry-cite">{"引用" if zh else "Cite"}</h2>'
            f'{bib}{text}</section>')


def _star_line(language: str, repository_url: str) -> str:
    """G6: one quiet line per page, after the citation's copy buttons."""
    zh = language == 'zh'
    count = star_count(REPOSITORY, 'entry-star-count')
    text = '有帮助？在 GitHub 上为 Awesome REA 加星' if zh else 'Useful? Star Awesome REA on GitHub'
    return (f'<p class="entry-star"><a href="{_public_url(repository_url)}" rel="noopener">'
            f'<svg class="entry-star-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" '
            f'd="M12 3.2l2.7 5.6 6.1.8-4.5 4.3 1.1 6.1L12 17.1 6.6 20l1.1-6.1-4.5-4.3 6.1-.8z"/></svg>'
            f'<span>{text}</span>{count}</a></p>')


def _repository_row(record: dict, language: str) -> str:
    """Stars, last commit, primary language and GitHub's detected license, dated by the snapshot."""
    facts = repository_facts(record)
    if not facts:
        return ''
    zh = language == 'zh'
    items = []
    if 'stars' in facts:
        items.append(('星标' if zh else 'Stars', f'<data value="{facts["stars"]}">{compact_count(facts["stars"])}</data>'))
    if 'committed_at' in facts:
        day = facts['committed_at'][:10]
        items.append(('最近提交' if zh else 'Last commit', day))
    if 'language' in facts:
        items.append(('主要语言' if zh else 'Language', escape(facts['language'])))
    if 'license' in facts:
        items.append(('许可（GitHub 识别）' if zh else 'License (GitHub)', escape(facts['license'])))
    if facts.get('archived'):
        items.append(('状态' if zh else 'Status', '已归档' if zh else 'Archived'))
    observed = facts['observed_at'][:10]
    # Plain dates: the source review date stays the page's only <time> (validate_site.py).
    caption = f'GitHub 数据，截至 {observed}' if zh else f'GitHub data as of {observed}'
    cells = ''.join(f'<div><dt>{escape(label)}</dt><dd>{value}</dd></div>' for label, value in items)
    return (f'<div class="entry-repo" role="group" aria-label="{"代码仓库" if zh else "Repository"}">'
            f'<dl class="entry-repo-facts">{cells}</dl><p class="entry-repo-date">{caption}</p></div>')


def _tools(record: dict, language: str) -> str:
    """Copy the page's Markdown twin, open its record.json, jump to the citation. Each works as a plain link."""
    zh = language == 'zh'
    copied = '已复制 Markdown' if zh else 'Markdown copied'
    return (f'<div class="entry-tools">'
            f'<a class="entry-tool" href="{MARKDOWN}" type="text/markdown" data-copy-url data-copy-label="{copied}">'
            f'{"复制为 Markdown" if zh else "Copy as Markdown"}</a>'
            f'<a class="entry-tool" href="{record_json_route("resource", record["id"])}" type="application/json">{"查看 JSON" if zh else "View JSON"}</a>'
            f'<a class="entry-tool" href="#cite">{"引用" if zh else "Cite"}</a></div>')


def _resource_content(record: dict, language: str, discussion: str = '', feedback: str = '', *,
                      entry_url: str = '', repository_url: str = REPOSITORY_URL, evidence: str = '') -> tuple[str, str, str]:
    zh = language == 'zh'
    label = lambda en, cn: cn if zh else en
    title = _text(record, 'name_zh' if zh else 'name')
    description = _text(record, f'description_{language}')
    kind = KIND_LABELS[record['kind']][int(zh)]
    # The kind is the eyebrow; the other classification facts and the review date sit under the
    # description so they stay above long requirement lists. Each fact appears only here.
    reviewed = f'<time datetime="{escape(record["verified_at"], quote=True)}">{escape(record["verified_at"][:10])}</time>'
    facts = [(label('Targets', '目标'), escape(' · '.join(TARGETS[t][int(zh)] for t in record['targets']))),
             (label('Category', '类别'), escape(CATEGORIES[record['category']][int(zh)])),
             (label('Relationship', '关联'), escape(RELATIONSHIPS[record['relationship']][int(zh)])),
             (label('Sources reviewed', '来源复核于'), reviewed)]
    if evidence_class_badge(record, language):
        facts.append((label('Evidence level', '证据档位'), f'<a class="entry-class-link" href="#entry-evidence">{evidence_class_badge(record, language)}</a>'))
    # Plain text: the page's one <time> element is the review date, which validate_site.py checks.
    if source_status(record, language):
        facts.append((label('Source status', '来源状态'), escape(source_status(record, language))))
    requirements = ''.join(item_html(facet, item, language) for facet, item in ordered_items(record, _requirements(record, language)))
    links = [_link(record['url'], label('Visit original resource', '访问原始资源'), primary=True)]
    if record['evidence_url'] != record['url']:
        links.append(_link(record['evidence_url'], label(*PRIMARY_SOURCE_LABEL)))
    answer = (f'<p class="entry-answer">{escape(title)}是{escape(kind)}，来源复核于 {escape(record["verified_at"][:10])}。</p>' if zh else '')
    featured = f'<span class="entry-featured">{escape(HOME_COPY[language]["featured"])}</span>' if record['id'] in PINNED else ''
    content = f'''<header class="entry-heading"><p class="entry-eyebrow">{escape(kind)}{featured}</p><h1>{escape(title)}</h1>
  {answer}<p class="entry-description">{escape(description)}</p>{_summary(facts)}{_repository_row(record, language)}</header>
<nav class="entry-actions" aria-label="{label('Resource links', '资源链接')}">{''.join(links)}</nav>{_tools(record, language)}
{evidence}<section class="entry-section" aria-labelledby="entry-requirements"><h2 id="entry-requirements">{escape(REQUIREMENTS_LABEL[zh])}</h2><ul class="entry-requirements">{requirements}</ul></section>
{_platform_packages(record, language)}
{_cite(record, language, entry_url) if entry_url else ''}{_star_line(language, repository_url)}
<section class="entry-section" aria-labelledby="entry-review"><h2 id="entry-review">{label('About this entry', '关于此条目')}</h2>
<p class="entry-review-note">{label('The description was reviewed against primary sources.', '说明已依据一手来源复核。')}</p>{feedback}</section>
{discussion}{_sources([record['evidence_url'], *record.get('additional_evidence_urls', [])], language)}'''
    return title, description, content


def _paper_content(paper: dict, language: str, discussion: str = '', feedback: str = '') -> tuple[str, str, str]:
    zh = language == 'zh'
    label = lambda en, cn: cn if zh else en
    title = _text(paper, 'title_zh' if zh else 'title')
    description = _text(paper, f'description_{language}')
    status = STATUS_LABELS[paper['publication_status']][int(zh)]
    original = f'<p class="entry-original-title" lang="en">{escape(paper["title"])}</p>' if zh else ''
    links = [_link(paper['url'], label('Original paper', '原始论文'), primary=True), _link(paper['pdf_url'], 'PDF')]
    for field, en, cn in (('code_url', 'Code', '代码'), ('project_url', 'Project', '项目')):
        if paper.get(field):
            links.append(_link(paper[field], label(en, cn)))
    links.append(f'<a class="entry-link" href="/papers/citations/{paper["id"]}.bib" download="{paper["id"]}.bib" type="application/x-bibtex">BibTeX ↓</a>')
    facts = [(label('Venue', '发表载体'), paper['venue']),
             (label('Status', '发表状态'), status),
             (label('Publication / posting date', '出版／提交日期'), formatted_date(paper.get('publication_date'), language, paper['year'])),
             (label('Date source', '日期依据'), paper['date_basis_zh' if zh else 'date_basis'])]
    for field, en, cn in (('first_arxiv_date', 'First arXiv submission', 'arXiv 首次提交'),
                           ('arxiv_id', 'arXiv', 'arXiv'), ('arxiv_version_reviewed', 'Reviewed arXiv version', '已复核的 arXiv 版本'), ('doi', 'DOI', 'DOI')):
        if paper.get(field):
            facts.append((label(en, cn), formatted_date(paper[field], language) if field == 'first_arxiv_date' else paper[field]))
    if authors_omitted(paper):
        # The record lists no names; the paper itself does.
        authors = (f'<p class="entry-authors"><a href="{_public_url(paper["url"])}" target="_blank" rel="noopener">'
                   f'{escape(label(*AUTHORS_OMITTED))} <span aria-hidden="true">↗</span></a></p>')
    else:
        authors = f'<p class="entry-authors" lang="en">{escape("; ".join(paper["authors"]))}</p>'
    terminal = (f'<p class="entry-terminal">{label("Read in a terminal", "终端阅读")}: <code>hf papers read {escape(paper["arxiv_id"])}</code></p>'
                if paper.get('arxiv_id') else '')
    bibtex = escape(bibtex_text(paper)).replace('{{', '&#123;{')
    cite = (f'<section class="entry-section entry-cite" id="cite" aria-labelledby="entry-cite"><h2 id="entry-cite">{label("Cite", "引用")}</h2>'
            f'<pre class="entry-cite-code" id="cite-bibtex"><code>{bibtex}</code></pre>{terminal}</section>')
    content = f'''<header class="entry-heading"><p class="entry-eyebrow">{paper['year']} · {escape(status)}</p><h1>{escape(title)}</h1>{original}
{authors}<p class="entry-description">{escape(description)}</p></header>
<nav class="entry-actions" aria-label="{label('Paper and citation links', '论文与引文链接')}">{''.join(links)}</nav>
<section class="entry-section entry-scope" aria-labelledby="entry-scope"><h2 id="entry-scope">{label('Scope and limitations', '研究范围与局限')}</h2><p>{escape(paper[f'scope_limitations_{language}'])}</p></section>
<section class="entry-section" aria-labelledby="entry-relevance"><h2 id="entry-relevance">{label('Why it fits this collection', '与本合集的关联')}</h2><p>{escape(paper[f'why_fits_{language}'])}</p></section>
{cite}<section class="entry-section" aria-labelledby="entry-citation"><h2 id="entry-citation">{label('Publication and review details', '发表与复核详情')}</h2>{_definitions(facts)}
<p>{escape(paper['metadata_notes_zh' if zh else 'metadata_notes'])}</p>
<p class="entry-reviewed">{label('Sources reviewed', '来源复核于')} <time datetime="{escape(paper['verified_at'], quote=True)}">{escape(paper['verified_at'][:10])}</time></p>
<p class="entry-review-note">{label('Reviewed against the paper and its primary sources. Cite the original authors using the linked paper or BibTeX.', '已依据论文及一手来源复核。请通过原始论文或 BibTeX 引用原作者。')}</p>{feedback}</section>
{discussion}{_sources(paper['evidence_urls'], language)}'''
    return title, description, content


def _document(record, kind, language, *, site_url, repository_url, styles_href, entry_styles_href,
              favicon_href, social_image_href, icon_stylesheet_href, survey_discussions, related_entries, siblings=None,
              repository_export, evidence_notes=None):
    zh = language == 'zh'
    label = lambda en, cn: cn if zh else en
    locale, prefix = ('zh-CN', '/zh') if zh else ('en', '')
    path = entry_path(kind, record['id'], language)
    english, chinese = (site_url + entry_path(kind, record['id'], lang) for lang in ('en', 'zh'))
    canonical = site_url + path
    counterpart = entry_path(kind, record['id'], 'en' if zh else 'zh')
    listing = f'{prefix}/{kind}s/'
    list_name = label('Curated resources', '精选资源') if kind == 'resource' else label('Research papers', '研究论文')
    extra_return = ''
    if kind == 'resource' and record['kind'] == 'case-study':
        # /cases/ groups case studies by subject with scope and evidence; /resources/ stays one link away.
        extra_return = f'<a href="{listing}">{list_name}</a>'
        listing, list_name = f'{prefix}/cases/', label('Case studies', '案例合集')
    # Resources link to the static /resources/ page that lists them; case studies to their /cases/ row.
    directory_link = (record_href(record['id'], (siblings or {}).get('page', 1), language)
                      if kind == 'resource' and record['kind'] != 'case-study'
                      else f"{case_page_path((siblings or {}).get('case_page', 1), language)}#{record['id']}" if kind == 'resource'
                      else f"{listing}#{record['id']}")
    discussion = (_related_entries(related_entries.get((kind, record['id']), []), language)
                  + _survey_discussion(survey_discussions.get(record['id'], []), language))
    feedback = _feedback(kind, record, language, repository_url)
    if kind == 'resource':
        evidence = _evidence_section(record, language, (evidence_notes or {}).get(record['id']), repository_url)
        title, description, content = _resource_content(record, language, discussion, feedback,
                                                         entry_url=site_url + path, repository_url=repository_url, evidence=evidence)
    else:
        title, description, content = _paper_content(record, language, discussion, feedback)
    # Resource names such as rr or GDB are often identical in both languages; the localized
    # category gives each <title> topic and language context. H1, og:title and JSON-LD keep the name.
    # A Chinese page whose resource keeps its English name relies on the category for Chinese text.
    category = CATEGORIES[record['category']][int(zh)] if kind == 'resource' else None
    document_title = page_title(title, category, keep_context=zh)
    head_description = resource_description(record, language, category) if kind == 'resource' else paper_description(record, language)
    entity_id = canonical + ('#resource' if kind == 'resource' else '#paper')
    entity = (resource_entity(record, entity_id, title, description)
              if kind == 'resource' else {**scholarly_article(record, language), '@id': entity_id})
    schema = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': canonical + '#webpage', 'url': canonical, 'name': title,
         'description': description, 'inLanguage': locale, 'isPartOf': {'@id': site_url + '/#website'},
         'mainEntity': {'@id': entity_id}, 'breadcrumb': {'@id': canonical + '#breadcrumb'},
         'lastReviewed': record['verified_at'][:10], 'publisher': publisher_reference(site_url), 'isBasedOn': evidence_urls(record)},
        {'@type': 'BreadcrumbList', '@id': canonical + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': label('Home', '首页'), 'item': site_url + prefix + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': list_name, 'item': site_url + listing},
            {'@type': 'ListItem', 'position': 3, 'name': title, 'item': canonical}]}, entity]}
    _public_url(social_image_href)  # The shared social block escapes but does not vet the URL.
    icon_css = f'<link rel="stylesheet" href="{_asset_url(icon_stylesheet_href)}">' if icon_stylesheet_href else ''
    github_icon = ('<span class="icon fa-symbol fa-github" aria-hidden="true"></span>' if icon_stylesheet_href
                   else '<span class="icon entry-github-fallback" aria-hidden="true">GH</span>')
    return f'''<!doctype html>
{MARKER}
<html lang="{locale}"{(' data-icon-set="fontawesome"' if icon_stylesheet_href else '')}>
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{THEME_COLOR_META}
  <title>{escape(document_title)}</title><meta name="description" content="{escape(head_description, quote=True)}">
  <link rel="canonical" href="{_public_url(canonical)}">
  <link rel="alternate" hreflang="en" href="{_public_url(english)}"><link rel="alternate" hreflang="zh-CN" href="{_public_url(chinese)}"><link rel="alternate" hreflang="x-default" href="{_public_url(english)}">
  {alternate_links(markdown=path + MARKDOWN, json_href=record_json_route(kind, record['id']))}
  {open_graph_meta(language=language, title=title, description=head_description, image_url=social_image_href, url=canonical, og_type='article')}
  <link rel="icon" href="{_asset_url(favicon_href)}" type="image/svg+xml"><link rel="stylesheet" href="{_asset_url(styles_href)}"><link rel="stylesheet" href="{_asset_url(entry_styles_href)}">{icon_css}
  {jsonld_script(schema)}
</head><body>
<a class="skip-link" href="#entry-content">{label('Skip to content', '跳到内容')}</a>
<header class="site-header"><div class="shell header-inner"><a class="wordmark" href="{prefix}/" aria-label="{label('AwesomeREA.org home', 'AwesomeREA.org 首页')}"><img class="brand-mark" src="{_asset_url(favicon_href)}" alt="" width="33" height="33" aria-hidden="true"><span>Awesome<span class="wordmark-rea">REA</span><span class="wordmark-domain">.org</span></span></a>
<nav class="header-nav" aria-label="{label('Main navigation', '主导航')}"><a class="entry-language" href="{counterpart}" lang="{('en' if zh else 'zh-CN')}" hreflang="{('en' if zh else 'zh-CN')}">{label('简体中文', 'English')}</a><a class="github-link" href="{_public_url(repository_url)}" target="_blank" rel="noopener" aria-label="GitHub">{github_icon}<span>GitHub</span></a></nav></div></header>
<main class="shell entry-main" id="entry-content"><nav class="entry-breadcrumbs" aria-label="{label('Breadcrumb', '当前位置')}"><a href="{prefix}/">{label('Home', '首页')}</a><span aria-hidden="true">/</span><a href="{listing}">{list_name}</a><span aria-hidden="true">/</span><span aria-current="page">{escape(title)}</span></nav>
<article class="entry-article" data-entry-kind="{kind}" data-entry-id="{record['id']}">{content}</article>
{_section_links(record, language, siblings) if kind == 'resource' else ''}<nav class="entry-return" aria-label="{label('Collection navigation', '合集导航')}"><a href="{directory_link}">← {label('View in the directory', '在目录中查看')}</a><a href="{listing}">{list_name}</a>{extra_return}<a href="{prefix}/">{label('Search the collection', '搜索合集')}</a></nav></main>
{site_footer(language, note=escape(label('Original editorial content: MIT. Linked projects, papers and assets retain their own rights and licenses.', '原创说明采用 MIT 许可；外部项目、论文与素材保留各自的权利和许可。')), repository_url=repository_url, repository_export=repository_export)}
</body></html>
'''


def build_entry_pages(site_dir: Path, resources: list[dict], papers: list[dict], *,
                      site_url: str = 'https://awesomerea.org',
                      repository_url: str = 'https://github.com/reacher-z/Awesome-REA',
                      styles_href: str = '/styles.css', entry_styles_href: str = '/entry.css',
                      favicon_href: str = '/favicon.svg', social_image_href: str = 'https://awesomerea.org/social-card.png',
                      icon_stylesheet_href: str | None = None,
                      survey_discussions: dict | None = None,
                      repository_export: str = 'source-index.json',
                      evidence_notes: dict | None = None) -> list[str]:
    """Write only curated /resources/<id>/ and /papers/<id>/ pairs; return sitemap URLs.

    ``evidence_notes`` maps resource IDs to their data/evidence-classes.json entry (reason, checked_at).
    """
    site_dir = Path(site_dir)
    site_url = site_url.rstrip('/')
    _public_url(site_url)
    if urlsplit(site_url).query or urlsplit(site_url).fragment or urlsplit(site_url).path:
        raise ValueError('The public site URL must be an HTTPS origin')
    options = dict(site_url=site_url, repository_url=repository_url, styles_href=styles_href,
                   entry_styles_href=entry_styles_href, favicon_href=favicon_href,
                   social_image_href=social_image_href, icon_stylesheet_href=icon_stylesheet_href,
                   survey_discussions=survey_discussions or {},
                   related_entries=matching_entries(resources, papers), repository_export=repository_export,
                   evidence_notes=evidence_notes or {})
    rendered, twins, records_json = {}, {}, {}
    siblings = section_siblings(resources)
    for kind, records in (('resource', resources), ('paper', papers)):
        identifiers = set()
        for record in records:
            if not isinstance(record, dict) or record.get('verification') != 'source-reviewed':
                raise ValueError('Only source-reviewed curated entries have detail pages')
            identifier = record.get('id')
            entry_path(kind, identifier)
            if identifier in identifiers:
                raise ValueError('Duplicate detail-page identifier')
            identifiers.add(identifier)
            if kind == 'paper' and record.get('runtime_tested') is not False:
                raise ValueError('Paper pages describe source review, not runtime reproduction')
            for language in ('en', 'zh'):
                path = entry_path(kind, identifier, language)
                rendered[path] = _document(record, kind, language, **options,
                                           siblings=siblings.get(identifier) if kind == 'resource' else None)
                # The Markdown twin in the page language; one bilingual record.json per entry.
                related = options['related_entries'].get((kind, identifier), [])
                twins[path] = (resource_markdown(record, language, site_url=site_url, siblings=siblings.get(identifier), related=related)
                               if kind == 'resource' else paper_markdown(record, language, site_url=site_url, related=related))
            records_json[record_json_route(kind, identifier)] = json_text(
                resource_record(record, site_url) if kind == 'resource' else paper_record(record, site_url))
    # Remove only obsolete pages carrying this builder's marker, never listing pages or citations.
    destinations = {path: _output_path(site_dir, path.lstrip('/') + 'index.html') for path in rendered}
    for prefix in ('resources', 'zh/resources', 'papers', 'zh/papers'):
        directory = _output_path(site_dir, prefix)
        for stale in directory.glob('*/index.html'):
            if stale.is_symlink() or stale.parent.is_symlink():
                raise ValueError('Entry output paths must not be symlinks')
            path = '/' + stale.parent.relative_to(site_dir).as_posix() + '/'
            if path not in rendered and MARKER in stale.read_text(encoding='utf-8'):
                stale.unlink()
                # The page's own Markdown and JSON twins go with it.
                for twin in (MARKDOWN, RECORD_JSON):
                    if (stale.parent / twin).is_symlink():
                        raise ValueError('Entry output paths must not be symlinks')
                    (stale.parent / twin).unlink(missing_ok=True)
                if not any(stale.parent.iterdir()):
                    stale.parent.rmdir()
    for path, content in rendered.items():
        destination = destinations[path]
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding='utf-8')
        _output_path(site_dir, path.lstrip('/') + MARKDOWN).write_text(twins[path], encoding='utf-8')
    for route, content in records_json.items():
        _output_path(site_dir, route.lstrip('/')).write_text(content, encoding='utf-8')
    return [site_url + path for path in rendered]
