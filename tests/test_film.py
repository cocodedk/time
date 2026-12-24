"""The film's shot list and credits. Drawing and sound need video/requirements.txt and are checked by building the film."""

import json
from itertools import pairwise

from video.film.assemble import credits_text, subtitles
from video.film.constants import ASSETS_FILE, FILM_SECONDS, VIDEO
from video.film.shots import load_shots


def test_shots_fill_the_film_without_gaps():
    shots = load_shots()
    assert [s.id for s in shots] == list(range(1, 22))
    assert all(a.start + a.seconds == b.start for a, b in pairwise(shots))
    assert shots[-1].start + shots[-1].seconds == FILM_SECONDS


def test_credits_name_author_and_licence_of_every_item():
    assets = json.loads(ASSETS_FILE.read_text(encoding="utf-8"))
    text = credits_text(assets)
    for asset in assets:
        assert asset["author"] and asset["license"] and asset["source"].startswith("https://")
        assert f"{asset['title']}, {asset['author']}, {asset['source']}, {asset['license']}" in text


def test_both_languages_have_words_for_the_same_shots():
    english, persian = (json.loads((VIDEO / f"words.{code}.json").read_text(encoding="utf-8")) for code in ("en", "fa"))
    assert english.keys() == persian.keys()
    assert english["shots"].keys() == persian["shots"].keys()
    assert all(shot["text"] for words in (english, persian) for shot in words["shots"].values())


def test_subtitles_follow_the_shots():
    parts = subtitles(load_shots()).split("\n\n")
    assert len(parts) == 17
    assert parts[0].startswith("1\n00:00:06,900 --> 00:00:16,300\nIn one Greek story, Time was a winged serpent.\n")
