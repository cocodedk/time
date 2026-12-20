"""The home page of one language: today in eight calendars, ways in, search and the notes by group."""

import html
import re

from . import i18n
from .constants import GROUP_ORDER, OVERVIEW_ORDER
from .notes import Note
from .render import note_url

e = html.escape
LIST_ITEM = re.compile(r"<li>(.*?)</li>", re.DOTALL)


def group_id(group: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", group.lower()).strip("-")


def method_items(hub_html: str, count: int = 2) -> str:
    """The first bullets of the hub's opening section: how the notes were made, and their size."""
    first_section = hub_html.split("<h2", 2)[1] if "<h2" in hub_html else hub_html
    items = LIST_ITEM.findall(first_section)[:count]
    return "".join(f"<p>{item.strip()}</p>" for item in items)


def _today(lang: str) -> str:
    rows = []
    for cal, slug, en, fa in i18n.CALENDARS:
        name = fa if lang == "fa" else en
        rows.append(f'<tr><th scope="row"><a href="{note_url(lang, slug)}">{name}</a></th><td data-cal="{cal}"></td></tr>')
    ui = i18n.UI[lang]
    return f"""<section class="today" aria-labelledby="today-title" hidden>
<h2 id="today-title">{ui['today']}</h2>
<table><tbody>{"".join(rows)}</tbody></table>
</section>"""


def _item(note: Note, lang: str, way: bool = False) -> str:
    """One note in a list; a way in also names its slug, so the stylesheet can give it an emblem."""
    tag = f'<li data-way="{note.slug}">' if way else "<li>"
    return (f'{tag}<a href="{note_url(lang, note.slug)}">{e(note.title)}</a>'
            f'<p>{e(note.description)}</p></li>')


def home_main(notes: dict[str, Note], lang: str, method_html: str) -> str:
    ui = i18n.UI[lang]
    ways = "".join(_item(notes[s], lang, way=True) for s in OVERVIEW_ORDER if s in notes)
    groups = []
    for group in GROUP_ORDER:
        members = [n for n in notes.values() if n.group == group]
        if not members:
            continue
        label = i18n.group_label(group, lang)
        groups.append(f"""<section class="group" id="{group_id(group)}" aria-labelledby="h-{group_id(group)}">
<h2 id="h-{group_id(group)}">{e(label)}</h2>
<ul class="notes">{"".join(_item(n, lang) for n in sorted(members, key=lambda n: n.slug))}</ul>
</section>""")
    return f"""<main id="content" class="wrap home" tabindex="-1">
<header class="home-head">
<div class="intro">
<h1>{ui['home_h1']}</h1>
<p class="lead">{ui['home_lead']}</p>
</div>
{_today(lang)}
</header>
<section class="ways" aria-labelledby="ways-title">
<h2 id="ways-title">{ui['ways']}</h2>
<ul class="notes">{ways}</ul>
</section>
<search class="find">
<label for="q">{ui['search']}</label>
<input id="q" type="search" autocomplete="off" placeholder="{ui['search_hint']}" data-found="{ui['found']}" data-none="{ui['none']}">
<p class="count" aria-live="polite"></p>
</search>
<div class="groups">
{"".join(groups)}
</div>
<section class="method" aria-labelledby="method-title">
<h2 id="method-title">{ui['method']}</h2>
{method_html}
</section>
</main>
<script type="module" src="/home.js"></script>"""
