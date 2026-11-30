from sitegen.constants import GROUP_ORDER, HUB, LANGS, OVERVIEW_ORDER, OVERVIEWS
from sitegen.i18n import culture_label, era_label, group_label
from sitegen.notes import load, parse, tag_values, topics

NOTE = """---
name: demo
description: A note from 1582
metadata:
  type: reference
  group: Calendars of the world
tags: [era/ancient, culture/greco-roman, theme/x]
---
# Demo title

Body text.
"""


def test_parse_reads_frontmatter_title_and_body():
    note = parse(NOTE, "demo", "en")
    assert (note.title, note.group, note.description) == ("Demo title", "Calendars of the world", "A note from 1582")
    assert note.body == "Body text.\n"
    assert tag_values(note, "era") == ["ancient"]
    assert tag_values(note, "culture") == ["greco-roman"]


def test_brief_callout_is_lifted_out_of_the_body():
    text = NOTE.replace("Body text.", "> [!summary] In brief\n> - One 1582.\n> - Two.\n> - Three.\n\n## Overview\n\nBody text.")
    note = parse(text, "demo", "en")
    assert note.brief == ("One 1582.", "Two.", "Three.")
    assert note.body == "## Overview\n\nBody text.\n"
    assert parse(text, "demo", "fa").brief[0] == "One ۱۵۸۲."
    assert parse(NOTE, "demo", "en").brief == ()


def test_persian_description_gets_persian_digits():
    assert parse(NOTE, "demo", "fa").description == "A note from ۱۵۸۲"


def test_hub_without_frontmatter_still_parses():
    note = parse("# Hub\n\n- item\n", HUB, "en")
    assert (note.title, note.description, note.tags) == ("Hub", "", ())


def test_parse_without_title_fails():
    try:
        parse("no title here", "x", "en")
    except ValueError as err:
        assert "no title" in str(err)
    else:
        raise AssertionError("expected ValueError")


def test_both_vaults_hold_the_same_notes():
    en, fa = load("en"), load("fa")
    assert sorted(en) == sorted(fa)
    assert len(topics(en)) == 77


def test_every_topic_note_has_a_three_point_brief_in_both_languages():
    for lang in LANGS:
        for note in topics(load(lang)).values():
            assert len(note.brief) == (0 if note.slug in OVERVIEW_ORDER else 3), (lang, note.slug)


def test_every_note_has_a_known_group_and_labels():
    for lang in LANGS:
        for note in topics(load(lang)).values():
            assert note.group in (*GROUP_ORDER, OVERVIEWS), note.slug
            for culture in tag_values(note, "culture"):
                assert culture_label(culture, "fa") != culture, culture
            for era in tag_values(note, "era"):
                assert era_label(era, lang) != era or lang == "en", era
    assert all(group_label(g, "fa") != g for g in GROUP_ORDER)


def test_english_labels():
    assert culture_label("greco-roman", "en") == "Greco-Roman"
    assert culture_label("aboriginal-australian", "en") == "Aboriginal Australian"
    assert era_label("early-modern", "en") == "Early modern"
    assert group_label("Perception of time", "en") == "Perception of time"
    assert group_label("Overviews", "fa") == "نقطه‌های شروع"
