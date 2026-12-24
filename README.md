# Time

A reference library of 73 notes on time, calendars and timekeeping, from prehistory to today: the sky and its cycles,
calendars still in use and long dead, clocks, standard time, sacred time and how time is perceived. Every note was
checked against sources and says where experts disagree. The notes come in English and Persian.

Website: https://time.cocode.dk

## What is where

- `vault/`: the English notes (an Obsidian vault; `MEMORY.md` is the hub). Each topic note opens with a
  `> [!summary]` callout of three plain bullets, which the website shows as "In brief".
- `vault-fa/`: the Persian notes, same file names. Fable (Claude) translated them from English and a separate Sonnet
  agent checked each one against the English.
- `video/`: a three-minute film about the gods of time, made by code and Blender. `makers-of-time.md` is its script, and
  `sh video/build.sh` builds it, and `sh video/build.sh fa` the Persian one.
  From `video/`, `python -m film.channel 1` draws the YouTube channel's picture, banner, watermark and thumbnail.
- `sitegen/`: the Python generator that turns both vaults into the website. `images.json` lists the pictures.
- `site/`: files copied into the website as they are (styles, scripts, fonts, pictures, favicon, `og.png`).
- `scripts/fetch_images.py`: downloads the pictures in `images.json` and saves them as WebP in `site/img/`.
- `og/og.html`: the source of the social card `site/og.png`.

## Build and test

```sh
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q        # Python tests
npm test                             # JavaScript tests (Node 24)
.venv/bin/python -m sitegen          # writes the site to _site/
```

GitHub Actions (`.github/workflows/deploy-pages.yml`) runs the tests, builds the site and deploys it to GitHub Pages
on every push to `main`.

Social card: `google-chrome --headless=new --hide-scrollbars --window-size=1200,630 --screenshot=site/og.png og/og.html`.

## Pictures

Every picture comes from Wikimedia Commons under a free licence (public domain, CC0, CC BY or CC BY-SA). The licence
was read from the Commons API in code, never typed by hand. The author names come from the same API, tidied by hand
where Commons named the maker of the object instead of the photographer. Each page credits the author, the licence
and the Commons page under the picture.

## WebMCP

`site/webmcp.js` gives an AI agent in the visitor's browser three tools: `describe` (what is on this page and its
sections), `search_notes` (search the notes in English or Persian) and `get_section` (the text of one section).
Every page loads it; it does nothing in a browser without WebMCP. To try it, switch on
`chrome://flags/#enable-webmcp-testing` in Chrome 150 or later. WebMCP is a draft standard that has already
changed once, so check the current spec before changing the module.

## Licence

Pictures keep their own licences, credited on each page.
