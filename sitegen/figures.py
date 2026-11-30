"""Note pictures from images.json: the first opens the note, each other one opens the section it names."""

import dataclasses
import html
import json
from pathlib import Path

from . import i18n
from .constants import IMAGES, LIST_SEP
from .render import Section

e = html.escape


def load(path: Path = IMAGES) -> dict[str, list[dict]]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def figure(image: dict, lang: str, lead: bool = True) -> str:
    ui = i18n.UI[lang]
    words = i18n.CREDIT_FA if lang == "fa" else {}
    license_ = e(words.get(image["license"], image["license"]))
    author = e(words.get(image["author"], image["author"]))
    if image.get("license_url"):
        license_ = f'<a href="{e(image["license_url"])}" rel="license noreferrer">{license_}</a>'
    sep = LIST_SEP[lang]
    credit = (f'{ui["image"]}: <a href="{e(image["source"])}" rel="noreferrer">{author}</a>'
              f'{sep}{license_}{sep}{ui["via"]}')
    loading = 'fetchpriority="high"' if lead else 'loading="lazy"'
    return (f'<figure class="note-figure"><img src="/{e(image["file"])}" width="{image["width"]}" '
            f'height="{image["height"]}" alt="{e(image["alt"][lang])}" {loading} decoding="async">'
            f'<figcaption>{e(image["caption"][lang])} <span class="credit">{credit}</span></figcaption></figure>\n')


def place(pictures: list[dict], sections: list[Section], lang: str) -> tuple[str, list[Section]]:
    if not pictures:
        return "", sections
    lead, *rest = pictures
    placed = list(sections)
    for picture in rest:
        i = picture["section"]
        placed[i] = dataclasses.replace(placed[i], html=figure(picture, lang, lead=False) + placed[i].html)
    return figure(lead, lang), placed
