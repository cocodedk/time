import json
import re
from pathlib import Path

import pytest

from sitegen.__main__ import build
from sitegen.constants import GROUP_ORDER
from sitegen.home import group_id, method_items
from sitegen.i18n import CALENDARS

PAGES = 2 * (77 + 1)
HREF = re.compile(r'(?:href|src)="([^"]+)"')
LOADED = re.compile(r'<(?:script[^>]*src|link[^>]*rel="(?:stylesheet|icon)"[^>]*href)="([^"]+)"')
ALLOWED_REMOTE = ("https://brand.cocode.dk/",)


@pytest.fixture(scope="module")
def site(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("site")
    assert build(out, "2026-11-29") == PAGES
    return out


def pages(site: Path) -> list[Path]:
    return sorted(site.rglob("index.html"))


def test_every_page_is_written(site):
    assert len(pages(site)) == PAGES
    assert (site / "fa" / "timeline" / "index.html").exists()
    assert 'class="brief"' in (site / "fa" / "maya-calendar" / "index.html").read_text(encoding="utf-8")


def test_internal_links_resolve(site):
    missing = set()
    for page in pages(site):
        for url in HREF.findall(page.read_text(encoding="utf-8")):
            if url.startswith("/") and not url.startswith("//"):
                path = url.split("#")[0]
                target = site / path.strip("/") / "index.html" if path.endswith("/") else site / path.strip("/")
                if not target.exists():
                    missing.add(url)
    assert not missing


def test_pages_load_nothing_from_third_parties(site):
    for page in pages(site):
        for url in LOADED.findall(page.read_text(encoding="utf-8")):
            assert url.startswith("/") or url.startswith(ALLOWED_REMOTE), (page, url)


def test_each_page_has_one_h1_and_both_languages(site):
    for page in pages(site):
        text = page.read_text(encoding="utf-8")
        assert text.count("<h1") == 1, page
        assert 'hreflang="en"' in text and 'hreflang="fa"' in text, page


def test_home_lists_groups_and_calendars(site):
    home = (site / "fa" / "index.html").read_text(encoding="utf-8")
    for group in GROUP_ORDER:
        assert f'id="{group_id(group)}"' in home
    assert home.count("data-cal=") == len(CALENDARS)
    assert 'lang="fa" dir="rtl"' in home


def test_site_files(site):
    assert (site / "CNAME").read_text() == "time.cocode.dk\n"
    assert "Sitemap: https://time.cocode.dk/sitemap.xml" in (site / "robots.txt").read_text()
    assert (site / "sitemap.xml").read_text().count("<loc>") == PAGES
    index = json.loads((site / "search.json").read_text(encoding="utf-8"))
    assert len(index["en"]) == len(index["fa"]) == 77
    llms = (site / "llms.txt").read_text(encoding="utf-8")
    for tool in ("describe", "search_notes", "get_section"):
        assert f"`{tool}`" in llms


def test_method_items_takes_the_first_bullets():
    html = "<h1>x</h1><h2>Now</h2><ul><li>a</li><li>b</li><li>c</li></ul><h2>Kept</h2>"
    assert method_items(html) == "<p>a</p><p>b</p>"
