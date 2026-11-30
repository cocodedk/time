import json
import re

from sitegen import figures
from sitegen.constants import ASSETS_DIR, IMAGES, SOURCES
from sitegen.render import Section

# Free licences allowed for note pictures, matched against Commons' short licence name.
LICENSE_ALLOWED = r"^(Public domain|PD\b|CC0|CC BY(-SA)? \d(\.\d)?)"

IMAGE = {"file": "img/x-1.webp", "width": 1200, "height": 800, "source": "https://commons.wikimedia.org/wiki/File:X.jpg",
         "author": "A <b>", "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
         "caption": {"en": "A clock.", "fa": "یک ساعت."}, "alt": {"en": "Gears", "fa": "چرخ‌دنده"}}


def _sections(slug, lang):
    return re.findall(r"^## ", (SOURCES[lang] / f"{slug}.md").read_text(encoding="utf-8"), re.MULTILINE)


def test_every_listed_picture_is_complete_freely_licensed_and_placed():
    images = json.loads(IMAGES.read_text(encoding="utf-8"))
    assert images
    for slug, pictures in images.items():
        assert pictures and "section" not in pictures[0], slug
        for entry in pictures:
            assert (ASSETS_DIR / entry["file"]).exists(), slug
            assert re.match(LICENSE_ALLOWED, entry["license"]), (slug, entry["license"])
            assert isinstance(entry["width"], int) and isinstance(entry["height"], int), slug
            assert entry["author"] and entry["source"].startswith("https://commons.wikimedia.org/"), slug
            for lang in ("en", "fa"):
                assert entry["caption"][lang] and entry["alt"][lang], (slug, lang)
        for entry in pictures[1:]:
            for lang in ("en", "fa"):
                assert 0 <= entry["section"] < len(_sections(slug, lang)), (slug, lang)


def test_figure_carries_size_alt_caption_and_credit_links():
    html = figures.figure(IMAGE, "en")
    assert 'width="1200" height="800" alt="Gears" fetchpriority="high"' in html
    assert 'href="https://commons.wikimedia.org/wiki/File:X.jpg"' in html and "A &lt;b&gt;" in html
    assert 'rel="license noreferrer">CC BY-SA 4.0</a>' in html and "via Wikimedia Commons" in html


def test_persian_figure_without_licence_link_loads_lazily_below_the_top():
    html = figures.figure({**IMAGE, "license": "Public domain", "license_url": "", "author": "Unknown author"}, "fa", lead=False)
    assert 'alt="چرخ‌دنده" loading="lazy"' in html and ">ناشناس</a>، مالکیت عمومی،" in html and "ویکی‌انبار" in html
    assert '<a href=""' not in html


def test_place_puts_the_first_picture_on_top_and_the_others_in_their_sections():
    sections = [Section("a", "A", "<p>a</p>", ""), Section("b", "B", "<p>b</p>", "")]
    lead, placed = figures.place([IMAGE, {**IMAGE, "section": 1}], sections, "en")
    assert 'fetchpriority="high"' in lead
    assert placed[0].html == "<p>a</p>" and placed[1].html.startswith('<figure class="note-figure">')
    assert figures.place([], sections, "en") == ("", sections)
