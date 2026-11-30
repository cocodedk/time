"""Download each picture listed in sitegen/images.json and save it as WebP in site/img/.

Run: .venv/bin/python scripts/fetch_images.py   (pictures already on disk are kept)
Writes the saved width and height back into images.json.
"""

import io
import json
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sitegen.constants import (
    ASSETS_DIR,
    IMAGES,
    IMG_DIR,
    IMG_PAUSE_SECONDS,
    IMG_QUALITY,
    IMG_USER_AGENT,
    IMG_WIDTH,
)


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": IMG_USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def save_webp(data: bytes, target: Path) -> tuple[int, int]:
    image = Image.open(io.BytesIO(data)).convert("RGB")
    if image.width > IMG_WIDTH:
        image = image.resize((IMG_WIDTH, round(image.height * IMG_WIDTH / image.width)), Image.LANCZOS)
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, "WEBP", quality=IMG_QUALITY, method=6)
    return image.size


def main() -> int:
    images = json.loads(IMAGES.read_text(encoding="utf-8"))
    for slug, pictures in images.items():
        for n, entry in enumerate(pictures, 1):
            target = IMG_DIR / f"{slug}-{n}.webp"
            if not target.exists():
                entry["width"], entry["height"] = save_webp(fetch(entry["download"]), target)
                print(f"saved {target.name} {entry['width']}x{entry['height']}")
                time.sleep(IMG_PAUSE_SECONDS)
            entry["file"] = target.relative_to(ASSETS_DIR).as_posix()
    IMAGES.write_text(json.dumps(images, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
