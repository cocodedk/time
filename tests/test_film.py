"""The film's shot list and credits. Drawing and sound need video/requirements.txt and are checked by building the film."""

import json
from itertools import pairwise

from video.film.assemble import credits_text
from video.film.constants import ASSETS_FILE, FILM_SECONDS
from video.film.shots import load_shots


def test_shots_fill_the_film_without_gaps():
    shots = load_shots()
    assert [s.id for s in shots] == list(range(1, 21))
    assert all(a.start + a.seconds == b.start for a, b in pairwise(shots))
    assert shots[-1].start + shots[-1].seconds == FILM_SECONDS


def test_credits_name_author_and_licence_of_every_item():
    assets = json.loads(ASSETS_FILE.read_text(encoding="utf-8"))
    text = credits_text(assets)
    for asset in assets:
        assert asset["author"] and asset["license"] and asset["source"].startswith("https://")
        assert f"{asset['title']}, {asset['author']}, {asset['source']}, {asset['license']}" in text
