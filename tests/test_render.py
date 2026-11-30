import pytest

from sitegen.render import (
    mark_unverified,
    note_url,
    render,
    resolve_links,
    split_sections,
    wrap_tables,
)

TITLES = {"solstices": "Solstices", "maya": "The Maya calendar"}


def test_links_show_the_target_title():
    assert resolve_links("see [[solstices]]", "en", TITLES) == "see [Solstices](/solstices/)"


def test_links_keep_an_alias_and_drop_an_anchor():
    assert resolve_links("[[maya#Long Count|Long Count]]", "fa", TITLES) == "[Long Count](/fa/maya/)"


def test_unknown_link_fails_the_build():
    with pytest.raises(KeyError):
        resolve_links("[[nowhere]]", "en", TITLES)


def test_note_url():
    assert note_url("en", "maya") == "/maya/"
    assert note_url("fa", "maya") == "/fa/maya/"


def test_unverified_marker_gets_an_explanation():
    out = mark_unverified("<em>(unverified)</em>", "en", 'No "source"')
    assert out == '<em class="unverified" title="No &quot;source&quot;">(unverified)</em>'
    longer = mark_unverified("<em>(تأییدنشده: سال)</em> <em>(به‌طور کامل تأییدنشده)</em>", "fa", "x")
    assert longer == '<em class="unverified" title="x">(تأییدنشده: سال)</em> <em class="unverified" title="x">(به‌طور کامل تأییدنشده)</em>'
    assert mark_unverified("<em>(unverifiedness)</em>", "en", "x") == "<em>(unverifiedness)</em>"


def test_tables_scroll_in_a_wrapper():
    assert wrap_tables("<table></table>") == '<div class="table-wrap"><table></table></div>'


def test_sections_know_debates_and_sources():
    html = '<p>intro</p><h2 id="a">Overview</h2><p>x</p><h2 id="b">Controversies and debates</h2><p>y</p><h2 id="c">Sources</h2>'
    intro, sections = split_sections(html, "en")
    assert intro == "<p>intro</p>"
    assert [(s.id, s.kind) for s in sections] == [("a", "overview"), ("b", "debates"), ("c", "sources")]
    _, other = split_sections('<h2 id="x">Prehistory</h2><p>x</p>', "en")
    assert other[0].kind == ""


def test_every_standard_persian_heading_has_the_same_kinds_as_english():
    from sitegen.constants import SECTION_KINDS
    assert sorted(SECTION_KINDS["en"].values()) == sorted(SECTION_KINDS["fa"].values())


def test_render_end_to_end_in_persian():
    md = "## نگاه کلی\n\nمتن *(تأییدنشده)* و [[maya]].\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"
    intro, sections = render(md, "fa", {"maya": "مایا"}, "تأیید نشده")
    assert intro == ""
    assert sections[0].heading == "نگاه کلی"
    assert 'class="unverified"' in sections[0].html
    assert '<a href="/fa/maya/">مایا</a>' in sections[0].html
    assert 'class="table-wrap"' in sections[0].html


def test_section_heading_is_plain_text_once():
    _, sections = split_sections('<h2 id="s">Sun &amp; Moon</h2><p>x</p>', "en")
    assert sections[0].heading == "Sun & Moon"
