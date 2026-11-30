"""Turns a note's Markdown into HTML sections, with [[links]] resolved."""

import html
import re
from dataclasses import dataclass

import markdown
from markdown.extensions.toc import TocExtension, slugify_unicode

from .constants import PREFIX, SECTION_DEBATES, SECTION_SOURCES, UNVERIFIED

WIKILINK = re.compile(r"\[\[([^\]]+)\]\]")
H2 = re.compile(r'<h2 id="([^"]+)">(.*?)</h2>', re.DOTALL)
TAGS = re.compile(r"<[^>]+>")


@dataclass(frozen=True)
class Section:
    id: str
    heading: str
    html: str
    kind: str  # "debates", "sources" or ""


def note_url(lang: str, slug: str) -> str:
    return f"{PREFIX[lang]}/{slug}/"


def resolve_links(md: str, lang: str, titles: dict[str, str]) -> str:
    def link(match: re.Match) -> str:
        target, _, alias = match.group(1).partition("|")
        slug = target.split("#", 1)[0].strip()
        if slug not in titles:
            raise KeyError(f"[[{slug}]] names no note in {lang}")
        label = (alias.strip() or titles[slug]).replace("[", "(").replace("]", ")")
        return f"[{label}]({note_url(lang, slug)})"
    return WIKILINK.sub(link, md)


def to_html(md: str) -> str:
    toc = TocExtension(slugify=slugify_unicode, toc_depth="2-3")
    return markdown.markdown(md, extensions=["tables", "sane_lists", toc])


def mark_unverified(body: str, lang: str, title: str) -> str:
    """Marks "(unverified)" and its longer forms, such as "(unverified: the date)", with a class and a tooltip."""
    word = re.escape(UNVERIFIED[lang][1:-1])
    marker = re.compile(rf"<em>(\((?:[^<()]*\s)?{word}(?=[\s:;؛)])[^<]*\))</em>")
    return marker.sub(lambda m: f'<em class="unverified" title="{html.escape(title)}">{m.group(1)}</em>', body)


def wrap_tables(body: str) -> str:
    return body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")


def split_sections(body: str, lang: str) -> tuple[str, list[Section]]:
    parts = H2.split(body)
    intro, sections = parts[0], []
    for i in range(1, len(parts), 3):
        sid, heading, content = parts[i], parts[i + 1], parts[i + 2]
        text = html.unescape(TAGS.sub("", heading)).strip()
        kind = "debates" if text == SECTION_DEBATES[lang] else "sources" if text == SECTION_SOURCES[lang] else ""
        sections.append(Section(sid, text, content, kind))
    return intro, sections


def render(md: str, lang: str, titles: dict[str, str], unverified_title: str) -> tuple[str, list[Section]]:
    body = to_html(resolve_links(md, lang, titles))
    body = wrap_tables(mark_unverified(body, lang, unverified_title))
    return split_sections(body, lang)
