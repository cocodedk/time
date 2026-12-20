"""The page shell (head, brand header and footer) and the note page."""

import html
import json

from . import i18n
from .constants import (
    ACCENT,
    BRAND_CSS,
    BRAND_JS,
    COMPANY_URL,
    DIRECTION,
    LANG_NAME,
    LIST_SEP,
    OG_HEIGHT,
    OG_IMAGE,
    OG_LOCALE,
    OG_WIDTH,
    ON_ACCENT,
    PREFIX,
    REPO,
    REPO_URL,
    SITE_URL,
)
from .notes import Note, tag_values
from .render import Section, note_url

e = html.escape


def head(lang: str, title: str, description: str, path: dict[str, str], og_type: str, jsonld: dict) -> str:
    url = SITE_URL + path[lang]
    alternates = "".join(f'<link rel="alternate" hreflang="{code}" href="{SITE_URL}{p}">\n' for code, p in path.items())
    other = "".join(f'<meta property="og:locale:alternate" content="{OG_LOCALE[c]}">\n' for c in path if c != lang)
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
{alternates}<link rel="alternate" hreflang="x-default" href="{SITE_URL}{path['en']}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{e(i18n.UI[lang]['site'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="{OG_WIDTH}">
<meta property="og:image:height" content="{OG_HEIGHT}">
<meta property="og:image:alt" content="{e(i18n.UI[lang]['home_h1'])}">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
{other}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{OG_IMAGE}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/reading.css">
<link rel="stylesheet" href="/theme.css">
<link rel="stylesheet" href="/home.css">
<link rel="stylesheet" href="/note.css">
<link rel="stylesheet" href="{BRAND_CSS}">
<script type="module" src="{BRAND_JS}"></script>
<script type="module" src="/webmcp.js"></script>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>"""


def shell(lang: str, head_html: str, main_html: str, path: dict[str, str], body_class: str) -> str:
    ui = i18n.UI[lang]
    langs = "".join(f'<span class="on" lang="{c}">{LANG_NAME[c]}</span>' if c == lang
                    else f'<a href="{p}" hreflang="{c}" lang="{c}">{LANG_NAME[c]}</a>' for c, p in path.items())
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{DIRECTION[lang]}">
<head>
{head_html}
</head>
<body class="{body_class}">
<a class="skip" href="#content">{ui['skip']}</a>
<cocode-head project="{e(ui['site'])}" accent="{ACCENT}" on-accent="{ON_ACCENT}" dark="auto" lang="{lang}">
<a href="{COMPANY_URL}">cocode.dk</a>{langs}
</cocode-head>
{main_html}
<cocode-foot project="{e(ui['site'])}" repo="{REPO}" dark="auto" lang="{lang}"><a href="{COMPANY_URL}">{ui['footer']}</a></cocode-foot>
</body>
</html>
"""


def _facets(note: Note, lang: str) -> str:
    ui, rows = i18n.UI[lang], []
    eras = [i18n.era_label(v, lang) for v in tag_values(note, "era")]
    cultures = [i18n.culture_label(v, lang) for v in tag_values(note, "culture")]
    for label, values, index in (("eras", eras, "index-by-era"), ("cultures", cultures, "index-by-culture")):
        if values:
            joined = LIST_SEP[lang].join(values)
            rows.append(f'<div><dt><a href="{note_url(lang, index)}">{ui[label]}</a></dt><dd>{e(joined)}</dd></div>')
    return f'<dl class="facets">{"".join(rows)}</dl>' if rows else ""


def _brief(note: Note, lang: str) -> str:
    if not note.brief:
        return ""
    items = "".join(f"<li>{e(b)}</li>" for b in note.brief)
    return (f'<aside class="brief" aria-labelledby="brief-title"><p class="brief-title" id="brief-title">'
            f'{i18n.UI[lang]["brief"]}</p><ul>{items}</ul></aside>\n')


def _section(s: Section) -> str:
    cls = f' class="{s.kind}"' if s.kind else ""
    return f'<section id="{s.id}"{cls}>\n<h2>{e(s.heading)}</h2>\n{s.html}</section>'


def note_main(note: Note, lang: str, intro: str, sections: list[Section], group: tuple[str, str],
              pager: tuple[Note | None, Note | None], figure_html: str = "") -> str:
    ui = i18n.UI[lang]
    toc = "".join(f'<li><a href="#{s.id}">{e(s.heading)}</a></li>' for s in sections)
    prev, nxt = pager
    links = []
    if prev:
        links.append(f'<a rel="prev" href="{note_url(lang, prev.slug)}"><span>{ui["prev"]}</span>{e(prev.title)}</a>')
    if nxt:
        links.append(f'<a rel="next" href="{note_url(lang, nxt.slug)}"><span>{ui["next"]}</span>{e(nxt.title)}</a>')
    home = f"{PREFIX[lang]}/"
    return f"""<main id="content" class="wrap" tabindex="-1">
<nav class="crumbs" aria-label="{ui['crumbs']}"><a href="{home}">{ui['site']}</a> / <a href="{home}#{group[0]}">{e(group[1])}</a></nav>
<article class="note">
<header class="note-head">
<h1>{e(note.title)}</h1>
<p class="lead">{e(note.description)}</p>
{_facets(note, lang)}
</header>
{_brief(note, lang)}<nav class="toc" aria-labelledby="toc-title"><p class="toc-title" id="toc-title">{ui['toc']}</p><ol>{toc}</ol></nav>
<div class="note-body">
{figure_html}{intro}{"".join(_section(s) for s in sections)}
<p class="edit"><a href="{REPO_URL}/blob/main/{'vault-fa' if lang == 'fa' else 'vault'}/{note.slug}.md">{ui['source']}</a></p>
</div>
<nav class="pager">{"".join(links)}</nav>
</article>
</main>"""
