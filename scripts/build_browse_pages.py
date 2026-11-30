#!/usr/bin/env python3
"""Render the repository directory as dependency-free, bilingual HTML pages."""
from __future__ import annotations

from collections import defaultdict
from html import escape
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

from agent_formats import COLLECTION_JSON, MARKDOWN, alternate_links, collection_markdown, json_text
from build_discovery_pages import EXTERNAL_TITLE_ARROW, breadcrumb_schema, collection_page_schema, jsonld_script
from open_graph import THEME_COLOR_META, open_graph_meta
from page_metadata import page_title
from site_footer import download_link, site_footer
from build_repository_index import CATEGORIES
import browse_guides
from source_descriptions import description_fallback
from source_scope import exclusion_counts, unavailable_clause

# Query-facing names for category hubs. Navigation keeps the short CATEGORIES labels; the
# page title and H1 use the phrase people search for.
CATEGORY_SEO_TITLES = {
    'web-analysis': ('Web Reverse Engineering Tools', '网站逆向工程工具'),
    'game-analysis': ('Game Reverse Engineering Tools', '游戏逆向工程工具'),
    'android': ('Android Reverse Engineering Tools', 'Android 逆向工程工具'),
    'managed-code': ('.NET Reverse Engineering Tools', '.NET 逆向工程工具'),
    'native-analysis': ('Native Binary Reverse Engineering Tools', '原生二进制逆向工具'),
    'dynamic-analysis': ('Dynamic Analysis & Debugging Tools', '动态分析与调试工具'),
    'firmware': ('Firmware Reverse Engineering Tools', '固件逆向工程工具'),
    'protocol-analysis': ('Protocol Reverse Engineering Tools', '协议逆向工程工具'),
    'reverse-engineering': ('Reverse Engineering Tools & Resources', '逆向工程工具与资源'),
}

CATEGORY_ICONS = {
    'web-analysis': 'globe', 'game-analysis': 'gamepad', 'android': 'phone',
    'managed-code': 'code', 'native-analysis': 'chip', 'dynamic-analysis': 'terminal',
    'firmware': 'layers', 'protocol-analysis': 'network', 'reverse-engineering': 'book',
}


def browse_path(language: str, category: str | None = None) -> str:
    prefix = '/zh/browse/' if language == 'zh' else '/browse/'
    return prefix + (category + '/' if category else '')


def external_url(value: str) -> str:
    """Keep upstream URLs literal while rejecting non-web destinations."""
    parsed = urlsplit(value)
    if parsed.scheme not in {'http', 'https'} or not parsed.netloc:
        raise ValueError('Repository browse links must be absolute HTTP(S) URLs')
    return escape(value, quote=True)


def icon(name: str, use_pro: bool) -> str:
    if use_pro:
        return f'<span class="icon fa-symbol fa-{name}" aria-hidden="true"></span>'
    if name == 'github':
        return '<span class="icon browse-github-fallback" aria-hidden="true">GH</span>'
    if name == 'external':
        return EXTERNAL_TITLE_ARROW
    return ''


def related_links(record: dict, language: str) -> str:
    groups = []
    for kind, labels, route in (('paper', ('Related research', '相关研究'), 'papers'),
                                 ('curated', ('Curated details', '精选资料'), 'resources')):
        links = []
        for entry in record.get('related_entries', []):
            if entry.get('kind') != kind:
                continue
            identifier = entry['id']
            href = ('/zh' if language == 'zh' else '') + f'/{route}/{identifier}/'
            if entry[f'href_{language}'] != href:
                raise ValueError('Related entry must use its internal detail page')
            links.append(f'<li><a class="source-related-link" href="{escape(href, quote=True)}">'
                         f'{escape(entry[f"title_{language}"])}</a></li>')
        if links:
            label = labels[language == 'zh']
            groups.append(f'<div class="source-related-group"><span class="source-related-label">'
                          f'{label}</span><ul class="source-related-links" aria-label="{label}">'
                          + ''.join(links) + '</ul></div>')
    return '<div class="source-related">' + ''.join(groups) + '</div>' if groups else ''


def title_end(text: str, use_pro: bool) -> str:
    """The escaped end of a repository title; with the Font Awesome icon, its last character and the icon share a no-wrap span.

    The icon is an inline-block. Chrome may still break before it after a word joiner, because the title's
    overflow-wrap allows a break between any two characters. Keeping the icon with the title's last character stops it
    sitting alone on a line. The text-arrow fallback is placed after the title and already starts with a word joiner."""
    if not use_pro or not text:
        return escape(text)
    return f'{escape(text[:-1])}<span class="title-icon-tail">{escape(text[-1])}{icon("external", use_pro)}</span>'


SCAN_CLASS_DETAIL = {
    1: ("README 记录安装与用法", "installation and usage documented"),
    2: ("README 文档缺安装或用法", "installation or usage not documented"),
}


def scan_class_badge(record: dict, scan_classes: dict[str, object], language: str) -> str:
    """The badge for a scanned repository with an evidence level or Unknown."""
    value = scan_classes.get(record['id'])
    if value is None and record['id'] in scan_classes:
        title = '扫描证据未知 · 仅有笔记或来源不可读' if language == 'zh' else 'Unknown scan evidence · notes only or source unreadable'
        return f'<span class="evidence-class evidence-class-unknown" title="{escape(title, quote=True)}">?</span>'
    if value not in SCAN_CLASS_DETAIL:
        return ''
    detail = SCAN_CLASS_DETAIL[value][0 if language == 'zh' else 1]
    title = (f'扫描证据档位 Level {value}：{detail}。'
             if language == 'zh' else
             f'Scan evidence level {value}: {detail}.')
    return f'<span class="evidence-class evidence-class-{value}" title="{escape(title, quote=True)}">L{value}</span>'


def repository_card(record: dict, language: str, use_pro: bool, scan_classes: dict[str, object] | None = None) -> str:
    zh = language == 'zh'
    name = record.get('full_name') or record['name']
    owner, separator, project = name.partition('/')
    title = (f'<span class="source-owner">{escape(owner)}/</span>'
             f'<span class="source-project">{title_end(project, use_pro)}</span>' if separator else title_end(name, use_pro))
    description = record[f'description_{language}'] or description_fallback(record, language)
    stars = record.get('stars')
    star_html = (f'<span class="source-stars" title="{("采集时的星标快照" if zh else "Stars at collection time")}">'
                 f'{stars:,} {("星标" if zh else "stars")}</span>' if isinstance(stars, int) else '')
    # Hundreds of cards share the visible “README” text; the name keeps it first and adds the repository.
    readme_label = f'README：{name}' if zh else f'README: {name}'
    license_name = record.get('license')
    if not isinstance(license_name, str) or not license_name.strip() or license_name.upper() == 'NOASSERTION':
        license_name = '许可证未识别' if zh else 'License not identified'
    # The recorded GitHub push time is a collection-time snapshot, shown to the month without a maintenance judgement.
    # Phones hide the label visually (the month alone keeps the meta line on one row); it stays in the accessible name.
    pushed = record.get('pushed_at')
    pushed_html = (f'<span class="source-card-pushed" title="{("采集时记录的最近推送时间快照" if zh else "Last push recorded at collection time")}">'
                   f'<span class="source-card-pushed-label">{("最近推送" if zh else "Last push")} </span><time datetime="{escape(pushed, quote=True)}">{pushed[:7]}</time></span>'
                   if isinstance(pushed, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T[^<>"&]*', pushed) else '')
    badge = scan_class_badge(record, scan_classes or {}, language)
    return f'''<article class="source-card browse-repository" id="{escape(record['id'], quote=True)}" data-record-id="{escape(record['id'], quote=True)}">
  <div class="source-card-head"><h2><a class="source-title-link" href="{external_url(record['url'])}" target="_blank" rel="noopener">{title}{'' if use_pro else icon('external', use_pro)}</a></h2>{badge}</div>
  <p class="source-card-description">{escape(description)}</p>
{related_links(record, language)}
  <div class="source-card-footer">{star_html}<a href="{external_url(record.get('readme_url') or record['url'])}" target="_blank" rel="noopener" aria-label="{escape(readme_label, quote=True)}">README <span aria-hidden="true">↗</span></a>{pushed_html}<span class="source-card-license">{escape(license_name)}</span></div>
</article>'''


# Fields of a category's JSON twin: the visible card facts and the scan provenance behind them.
CATEGORY_RECORD_FIELDS = ('id', 'full_name', 'url', 'description_en', 'description_zh', 'description_language', 'topics',
                          'stars', 'license', 'pushed_at', 'observed_at', 'targets', 'category', 'readme_url', 'readme_sha256',
                          'verification')
# Category pages describe automatic README scans; their twins say so in every language.
INDEX_NOTE = ('Automatically discovered repository index, unreviewed. Stars, '
              'licenses and last-push times are collection-time snapshots.',
              '自动发现的仓库索引，未审核。星标、许可证与最近推送时间均为采集时快照。')


def category_document(category: str, records: list[dict], site_url: str, snapshot: str) -> dict:
    """The bilingual JSON twin of one category page: its listed repositories in page order."""
    return {'version': 1, 'kind': 'repository-category', 'category': category, 'labels': list(CATEGORIES[category]),
            'verification': 'automated-readme-scan', 'note': INDEX_NOTE[0], 'note_zh': INDEX_NOTE[1], 'snapshot': snapshot,
            'page_url': site_url + browse_path('en', category), 'page_url_zh': site_url + browse_path('zh', category),
            'count': len(records),
            'repositories': [{key: record[key] for key in CATEGORY_RECORD_FIELDS if key in record} for record in records]}


def build_browse_pages(
    output: Path,
    source_document: dict | None,
    *,
    curated_count: int,
    site_url: str,
    repository_url: str,
    styles_href: str,
    browse_styles_href: str,
    favicon_href: str,
    social_image_href: str,
    data_revision: str,
    icon_stylesheet_href: str | None = None,
    scan_classes: dict[str, object] | None = None,
) -> list[str]:
    """Write two indexes plus nine category pairs and return their canonical URLs."""
    owned_directories = (output / 'browse', output / 'zh' / 'browse')
    if not source_document:
        for directory in owned_directories:
            if directory.exists():
                shutil.rmtree(directory)
        return []

    scanned = [record for record in source_document.get('resources', []) if record.get('scan_status') == 'readme-scanned']
    records = [record for record in scanned if record.get('scope_status') != 'excluded']
    out_of_scope, unavailable = exclusion_counts(scanned)
    identifiers = [record['id'] for record in records]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError('Duplicate repository IDs in browse pages')
    groups: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        if record['category'] not in CATEGORIES:
            raise ValueError(f"Unknown repository browse category: {record['category']}")
        for field in ('description_en', 'description_zh'):
            if not isinstance(record.get(field), str):
                raise ValueError(f"{record['id']}: missing localized browse description")
        groups[record['category']].append(record)
    for category_records in groups.values():
        category_records.sort(key=lambda record: (-(record.get('stars') or 0), record['full_name'].casefold()))

    use_pro = icon_stylesheet_href is not None
    published = source_document.get('meta', {}).get('kind') == 'published-repository-selection'
    repository_export = 'source-published.json' if published else 'source-index.json'
    scan_date = str(source_document.get('meta', {}).get('published_at' if published else 'completed_at') or '')[:10]
    canonical_urls = []
    rendered = {}
    for category in CATEGORIES:
        rendered[browse_path('en', category).lstrip('/') + COLLECTION_JSON] = json_text(
            category_document(category, groups[category], site_url, scan_date))
    for language in ('en', 'zh'):
        zh = language == 'zh'
        locale = 'zh-CN' if zh else 'en'
        language_index = 1 if zh else 0
        root_link = '/zh/' if zh else '/'
        search_link = '/zh/?view=source-index' if zh else '/?view=source-index&amp;lang=en'
        curated_link = '/zh/resources/' if zh else '/resources/'
        scope_note = (f'共扫描 {len(scanned):,} 个仓库，提供 {len(records):,} 个浏览条目；{out_of_scope} 个超出范围的条目{unavailable_clause(unavailable, zh)}仍保留在完整 JSON 中。'
                      if zh else f'{len(records):,} repositories are available to browse from {len(scanned):,} successful README scans. The {out_of_scope} out-of-scope records{unavailable_clause(unavailable, zh)} remain in the full JSON.')
        provenance = ('这是自动发现的未审核仓库索引。分类依据元数据；简介提供 AI 辅助中英翻译。星标和最近推送月份均为采集时快照。'
                      if zh else 'This repository index is discovered automatically and unreviewed. Categories come from metadata; descriptions have AI-assisted translations. Stars and last-push months are collection-time snapshots.')
        if published:
            scope_note = (f'此发布选集包含 {len(scanned):,} 条已采集仓库记录，提供 {len(records):,} 个浏览条目；{out_of_scope} 个范围排除条目{unavailable_clause(unavailable, zh)}保留在发布 JSON 中。'
                          if zh else f'This published selection contains {len(scanned):,} captured repository records and {len(records):,} browsable entries. The {out_of_scope} scope-excluded entries{unavailable_clause(unavailable, zh)} remain in the published JSON.')
        for category in (None, *CATEGORIES):
            path = browse_path(language, category)
            canonical = site_url + path
            english_url = site_url + browse_path('en', category)
            chinese_url = site_url + browse_path('zh', category)
            counterpart = browse_path('en' if zh else 'zh', category)
            label = CATEGORIES[category][language_index] if category else ('按分类浏览仓库' if zh else 'Browse repositories by category')
            seo_label = CATEGORY_SEO_TITLES[category][language_index] if category else label
            title = page_title(seo_label)
            if category:
                count = len(groups[category])
                seo_phrase = seo_label if seo_label.startswith('.NET') else seo_label.lower()
                description = (f'浏览 {count:,} 个{seo_label}相关仓库，查看项目简介、原始链接与许可证信息，并可通过分类导航切换其他逆向领域。卡片保留采集时的星标与最近推送时间，方便比较维护活跃度。'
                               if zh else f'Browse {count:,} {seo_phrase} with project descriptions, upstream links and license information.')
                count_text = f'{count:,} 个仓库' if zh else f'{count:,} repositories'
            else:
                description = (f'按网站、游戏、应用、二进制、固件与协议等分类浏览 {len(records):,} 个逆向工程仓库。每个分类页列出项目简介、原始链接、许可证信息、采集时的星标快照与最近推送时间。'
                               if zh else f'Browse {len(records):,} reverse engineering repositories across websites, games, apps, binaries, firmware, and protocols.')
                count_text = f'{len(CATEGORIES)} 个分类 · {len(records):,} 个仓库' if zh else f'{len(CATEGORIES)} categories · {len(records):,} repositories'
            date_text = ((f'选集发布：{scan_date} UTC' if zh else f'Selection published: {scan_date} UTC')
                         if published else (f'扫描快照：{scan_date} UTC' if zh else f'Scan snapshot: {scan_date} UTC')) if scan_date else ''
            category_links = []
            for slug, category_labels in CATEGORIES.items():
                active = ' aria-current="page"' if category == slug else ''
                category_links.append(f'<a href="{browse_path(language, slug)}"{active}>{escape(category_labels[language_index])}<span>{len(groups[slug]):,}</span></a>')
            guide_html, guide_schema, guide_items = '', None, []
            if category:
                guide_html, guide_schema, guide_items = browse_guides.guide(
                    category, label, groups[category], scan_classes or {}, zh=zh, snapshot=scan_date,
                    json_href=browse_path('en', category) + COLLECTION_JSON, canonical=canonical)
                content = '<div class="source-results browse-results">\n' + '\n'.join(repository_card(record, language, use_pro, scan_classes) for record in groups[category]) + '\n</div>'
                schema_items = [
                    {'name': record.get('full_name') or record['name'], 'url': record['url'],
                     'description': record[f'description_{language}'] or description_fallback(record, language)}
                    for record in groups[category]
                ]
                if not groups[category]:
                    content = '<p class="browse-empty">' + ('该分类暂无仓库。' if zh else 'No repositories in this category.') + '</p>'
            else:
                cards = []
                schema_items = []
                for slug, category_labels in CATEGORIES.items():
                    count_label = f'{len(groups[slug]):,} 个仓库' if zh else f'{len(groups[slug]):,} repositories'
                    cards.append(f'''<a class="browse-category-card" href="{browse_path(language, slug)}">{icon(CATEGORY_ICONS[slug], use_pro)}<div class="browse-category-copy"><h2>{escape(category_labels[language_index])}</h2><p>{count_label}</p></div><span class="browse-category-arrow" aria-hidden="true">→</span></a>''')
                    schema_items.append({'name': category_labels[language_index], 'url': site_url + browse_path(language, slug), 'description': count_label})
                content = '<div class="browse-category-grid">\n' + '\n'.join(cards) + '\n</div>'
            structured_data = jsonld_script(collection_page_schema(canonical, label, description, locale, schema_items, site_url))
            trail = [('首页' if zh else 'Home', site_url + root_link), ('全部分类' if zh else 'All categories', site_url + browse_path(language))]
            breadcrumb_data = jsonld_script(breadcrumb_schema(canonical, trail + ([(label, canonical)] if category else [])))
            breadcrumbs = (f'<a href="{root_link}">{("首页" if zh else "Home")}</a><span aria-hidden="true">/</span>'
                           + (f'<a href="{browse_path(language)}">{("全部分类" if zh else "All categories")}</a><span aria-hidden="true">/</span><span aria-current="page">{escape(label)}</span>'
                              if category else f'<span aria-current="page">{("全部分类" if zh else "All categories")}</span>'))
            icon_css = f'<link rel="stylesheet" href="{escape(icon_stylesheet_href, quote=True)}">' if use_pro else ''
            document = f'''<!doctype html>
<html lang="{locale}"{(' data-icon-set="fontawesome"' if use_pro else '')}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {THEME_COLOR_META}
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description, quote=True)}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{english_url}">
  <link rel="alternate" hreflang="zh-CN" href="{chinese_url}">
  <link rel="alternate" hreflang="x-default" href="{english_url}">
  {alternate_links(markdown=path + MARKDOWN, json_href=(browse_path('en', category) + COLLECTION_JSON) if category else '/api/v1/categories.json')}
  {open_graph_meta(language=language, title=title, description=description, image_url=social_image_href, url=canonical)}
  <link rel="icon" href="{escape(favicon_href, quote=True)}" type="image/svg+xml">
  <link rel="stylesheet" href="{escape(styles_href, quote=True)}">
  <link rel="stylesheet" href="{escape(browse_styles_href, quote=True)}">
  {icon_css}
  {structured_data}
  {breadcrumb_data}{jsonld_script(guide_schema) if guide_schema else ''}
</head>
<body>
<a class="skip-link" href="#browse-content">{('跳到仓库目录' if zh else 'Skip to the directory')}</a>
<header class="site-header"><div class="shell header-inner">
  <a class="wordmark" href="{root_link}" aria-label="{('AwesomeREA.org 首页' if zh else 'AwesomeREA.org home')}"><img class="brand-mark" src="{escape(favicon_href, quote=True)}" alt="" width="33" height="33" aria-hidden="true"><span>Awesome<span class="wordmark-rea">REA</span><span class="wordmark-domain">.org</span></span></a>
  <nav class="header-nav" aria-label="{('主导航' if zh else 'Main navigation')}">
    <a class="browse-language" href="{counterpart}" lang="{('en' if zh else 'zh-CN')}" hreflang="{('en' if zh else 'zh-CN')}">{icon('globe', use_pro)}<span>{('English' if zh else '简体中文')}</span></a>
    <a class="github-link" href="{escape(repository_url, quote=True)}" target="_blank" rel="noopener" aria-label="GitHub">{icon('github', use_pro)}<span>GitHub</span></a>
  </nav>
</div></header>
<main id="browse-content" class="shell browse-main">
  <nav class="browse-breadcrumbs" aria-label="{('当前位置' if zh else 'Breadcrumb')}">{breadcrumbs}</nav>
  <section class="collection-intro browse-intro" aria-labelledby="browse-title">
    <p class="eyebrow">{('逆向工程仓库目录' if zh else 'THE REPOSITORY DIRECTORY')}</p>
    <h1 id="browse-title">{escape(seo_label)}<span class="title-dot" aria-hidden="true">.</span></h1>
    {('<p class="browse-definition">' + escape(browse_guides.definition(category, zh)) + '</p>') if category else ''}
    <p>{escape(description)}</p>
    <p class="evidence-beta">{('扫描证据档位（Level 1、Level 2 和未知）来自 README 文档。' if zh else 'Scan evidence uses README documentation to assign Level 1, Level 2 or Unknown.')}</p>
  </section>
  <div class="browse-actions"><a class="button button-primary" href="{search_link}{('&amp;source-category=' + category) if category else ''}">{icon('search', use_pro)}{('搜索仓库' if zh else 'Search repositories')}</a><a class="button button-outline" href="{curated_link}">{('精选资源' if zh else 'Curated resources')} <span class="browse-count">{curated_count:,}</span></a>{download_link('/' + repository_export, language, css_class='browse-download', query=f'?v={data_revision}')}</div>
  <details class="browse-provenance"><summary>{('关于这个索引' if zh else 'About this index')}</summary><p>{escape(scope_note)}</p><p>{escape(provenance)}</p><p><a href="{escape(repository_url, quote=True)}/blob/main/docs/source-scan.md">{('扫描方法（英文）↗' if zh else 'Scan methodology ↗')}</a> · <a href="{escape(repository_url, quote=True)}/blob/main/data/source-scope.json">{('范围排除记录 ↗' if zh else 'Scope exclusions ↗')}</a></p></details>
  {('<nav class="browse-category-nav" aria-label="' + ('仓库分类' if zh else 'Repository categories') + '">' + ''.join(category_links) + '</nav>' if category else '')}
  {guide_html}
  <div class="browse-topline"><p>{count_text}</p><p>{date_text}</p></div>
  {content}
</main>
{site_footer(language, note=escape('原创内容采用 MIT 许可。链接项目保留各自的许可。' if zh else 'Original content: MIT. Linked projects keep their own licenses.'), repository_url=repository_url, repository_export=repository_export)}
</body>
</html>
'''
            if published:
                evidence_links = ' · '.join(
                    f'<a href="{escape(entry["archive_url"], quote=True)}">{("原始公开采集证据" if zh else "Original public capture evidence")} {entry["run"]["id"]}</a>'
                    if not entry.get('archive_withdrawal') else
                    # A withdrawn archive links to its entry on /about/, which gives the date and reason.
                    f'<a href="{"/zh" if zh else ""}/about/#scan-evidence-{entry["run"]["id"]}-{entry["run"]["run_attempt"]}">'
                    + (f'原始公开采集证据 {entry["run"]["id"]}（已撤回）' if zh
                       else f'Original public capture evidence {entry["run"]["id"]} (withdrawn)') + '</a>'
                    for entry in source_document['meta']['capture_sources'])
                document = document.replace('</details>', '<p>' + evidence_links + '</p></details>', 1)
            rendered[path.lstrip('/') + 'index.html'] = document
            # The Markdown twin lists the same cards: upstream links with the snapshot facts.
            if category:
                entries = [{'name': record.get('full_name') or record['name'], 'url': record['url'],
                            'description': record[f'description_{language}'] or description_fallback(record, language),
                            'meta': ' · '.join(part for part in (
                                f"{record['stars']:,} {'星标' if zh else 'stars'}" if isinstance(record.get('stars'), int) else '',
                                (record.get('license') if record.get('license') not in (None, '', 'NOASSERTION') else ''),
                                (('最近推送 ' if zh else 'last push ') + record['pushed_at'][:7]) if isinstance(record.get('pushed_at'), str) else '') if part)}
                           for record in groups[category]]
            else:
                entries = [{'name': labels[language_index], 'url': site_url + browse_path(language, slug) + MARKDOWN,
                            'meta': f'{len(groups[slug]):,} 个仓库' if zh else f'{len(groups[slug]):,} repositories'}
                           for slug, labels in CATEGORIES.items()]
            rendered[path.lstrip('/') + MARKDOWN] = collection_markdown(
                title=label, description=description, language=language, canonical=canonical, items=entries,
                notes=[*([browse_guides.definition(category, zh)] if category else []), INDEX_NOTE[language_index], date_text,
                       *browse_guides.markdown_notes(guide_items, zh)],
                json_url=site_url + ((browse_path('en', category) + COLLECTION_JSON) if category else '/api/v1/categories.json'),
                counterpart=site_url + counterpart + MARKDOWN)
            canonical_urls.append(canonical)

    # Clear only this generator's output, preventing stale category pages across builds.
    for directory in owned_directories:
        if directory.exists():
            shutil.rmtree(directory)
    for relative, document in rendered.items():
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(document, encoding='utf-8')
    return canonical_urls
