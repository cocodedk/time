"""The files beside the pages: sitemap, robots, llms.txt, search index and CNAME."""

import json

from . import i18n
from .constants import DOMAIN, LANGS, PREFIX, REPO_URL, SITE_URL
from .notes import Note
from .render import note_url


def paths(slug: str | None) -> dict[str, str]:
    """The path of one page in every language; None is the home page."""
    return {lang: (note_url(lang, slug) if slug else f"{PREFIX[lang]}/") for lang in LANGS}


def sitemap(slugs: list[str | None], lastmod: str) -> str:
    urls = []
    for slug in slugs:
        p = paths(slug)
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{SITE_URL}{u}"/>' for c, u in p.items())
        urls.extend(f"<url><loc>{SITE_URL}{u}</loc><lastmod>{lastmod}</lastmod>{alts}</url>" for u in p.values())
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


def robots() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def search_index(notes: dict[str, dict[str, Note]]) -> str:
    out = {lang: [{"slug": n.slug, "title": n.title, "description": n.description,
                   "group": i18n.group_label(n.group, lang), "url": note_url(lang, n.slug)}
                  for n in notes[lang].values()] for lang in LANGS}
    return json.dumps(out, ensure_ascii=False, separators=(",", ":"))


def llms(notes: dict[str, Note]) -> str:
    lines = [f"- [{n.title}]({SITE_URL}{note_url('en', n.slug)}): {n.description}" for n in notes.values()]
    return f"""# Time

> {i18n.UI['en']['home_description']}

Every note exists in English ({SITE_URL}/<slug>/) and Persian ({SITE_URL}/fa/<slug>/). Each note has sections, a "Controversies and debates" section and a list of the sources it was checked against; a claim marked (unverified) was not confirmed by a reliable source.

Every page declares WebMCP tools (document.modelContext.registerTool), so an agent in the visitor's browser can read and search the notes through typed tools instead of scraping:

- `describe` {{}}: what the page is; returns {{ ok, site, language, page, title, description, brief: [text], sections: [{{id, heading}}], other_language: {{code, url}}, tools }}.
- `search_notes` {{query, language?}}: notes whose title, description or topic group contain every word of the query; returns {{ ok, language, count, notes: [{{slug, title, description, group, url}}] }}. An empty query lists every note.
- `get_section` {{id}}: the text of one section of the current page (a note or the home page), by an id from describe; returns {{ ok, id, heading, text, truncated }}, or {{ ok: false, error, valid_ids }}.

The same index is at {SITE_URL}/search.json (notes per language: slug, title, description, group, url).

## Notes (English)

{chr(10).join(lines)}

## Source

- [Repository]({REPO_URL}): the English notes are in vault/, the Persian translations in vault-fa/, the site generator in sitegen/.
"""


def cname() -> str:
    return DOMAIN + "\n"
