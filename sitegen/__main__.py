"""Writes the whole site into _site/: python -m sitegen"""

import datetime
import shutil
from pathlib import Path

from . import figures, i18n
from .constants import (
    ASSETS_DIR,
    COMPANY_URL,
    HUB,
    LANGS,
    OUT_DIR,
    OVERVIEWS,
    PREFIX,
    SITE_URL,
)
from .home import group_id, home_main, method_items
from .notes import Note, load, topics
from .pages import head, note_main, shell
from .render import render, to_html
from .site_files import cname, llms, paths, robots, search_index, sitemap

PUBLISHER = {"@type": "Organization", "name": "Cocode", "url": COMPANY_URL}


def _write(out: Path, url_path: str, text: str) -> None:
    target = out / url_path.strip("/") / "index.html" if url_path.endswith("/") else out / url_path.strip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def _pager(note: Note, notes: dict[str, Note]) -> tuple[Note | None, Note | None]:
    same = sorted((n for n in notes.values() if n.group == note.group), key=lambda n: n.slug)
    i = same.index(note)
    return (same[i - 1] if i > 0 else None, same[i + 1] if i + 1 < len(same) else None)


def _note_page(note: Note, lang: str, notes: dict[str, Note], titles: dict[str, str], langs: list[str],
               pictures: list[dict]) -> str:
    ui = i18n.UI[lang]
    intro, sections = render(note.body, lang, titles, ui["unverified"])
    lead, sections = figures.place(pictures, sections, lang)
    group = ("ways-title" if note.group == OVERVIEWS else group_id(note.group), i18n.group_label(note.group, lang))
    path = {c: p for c, p in paths(note.slug).items() if c in langs}
    jsonld = {"@context": "https://schema.org", "@type": "Article", "headline": note.title,
              "description": note.description, "inLanguage": lang, "url": SITE_URL + path[lang],
              "isPartOf": {"@type": "WebSite", "name": ui["site"], "url": f"{SITE_URL}{PREFIX[lang]}/"},
              "publisher": PUBLISHER}
    title = f"{note.title} · {ui['site']}"
    main = note_main(note, lang, intro, sections, group, _pager(note, notes), lead)
    return shell(lang, head(lang, title, note.description, path, "article", jsonld), main, path, "note-page")


def _home_page(lang: str, notes: dict[str, Note], hub: Note) -> str:
    ui = i18n.UI[lang]
    path = paths(None)
    jsonld = {"@context": "https://schema.org", "@type": "WebSite", "name": ui["site"], "url": SITE_URL + path[lang],
              "description": ui["home_description"], "inLanguage": lang, "publisher": PUBLISHER}
    main = home_main(notes, lang, method_items(to_html(hub.body)))
    return shell(lang, head(lang, ui["home_title"], ui["home_description"], path, "website", jsonld), main, path, "home-page")


def build(out: Path = OUT_DIR, lastmod: str | None = None) -> int:
    lastmod = lastmod or datetime.datetime.now(datetime.UTC).date().isoformat()
    vaults = {lang: load(lang) for lang in LANGS}
    notes = {lang: topics(vaults[lang]) for lang in LANGS}
    titles = {lang: {s: n.title for s, n in notes[lang].items()} for lang in LANGS}
    images = figures.load()
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ASSETS_DIR, out)
    pages = 0
    for lang in LANGS:
        for slug, note in notes[lang].items():
            langs = [c for c in LANGS if slug in notes[c]]
            _write(out, paths(slug)[lang], _note_page(note, lang, notes[lang], titles[lang], langs, images.get(slug, [])))
            pages += 1
        _write(out, paths(None)[lang], _home_page(lang, notes[lang], vaults[lang][HUB]))
        pages += 1
    slugs = [None, *notes["en"]]
    for name, text in (("sitemap.xml", sitemap(slugs, lastmod)), ("robots.txt", robots()),
                       ("llms.txt", llms(notes["en"])), ("search.json", search_index(notes)), ("CNAME", cname())):
        (out / name).write_text(text, encoding="utf-8")
    return pages


if __name__ == "__main__":
    print(f"{build()} pages written to {OUT_DIR}")
