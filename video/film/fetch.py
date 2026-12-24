"""Downloads the pictures, sounds and fonts named in assets.json and checks each one's hash.

An item without a download address is kept in video/models/ and only checked.
"""

import hashlib
import json
import time
import urllib.error
import urllib.request

from .constants import ASSETS, ASSETS_FILE, MODELS

HEADERS = {"User-Agent": "Mozilla/5.0 film-asset-fetch/1.0"}
TRIES, WAIT_SECONDS, TOO_MANY_REQUESTS = 12, 30, 429


def download(url: str) -> bytes:
    """Waits and tries again when the server says it is busy."""
    for _ in range(TRIES):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as answer:
                return answer.read()
        except urllib.error.HTTPError as error:
            if error.code != TOO_MANY_REQUESTS:
                raise
            time.sleep(int(error.headers.get("Retry-After") or WAIT_SECONDS))
    raise RuntimeError(f"still too many requests: {url}")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for asset in json.loads(ASSETS_FILE.read_text(encoding="utf-8")):
        path = (ASSETS if "download" in asset else MODELS) / asset["file"]
        if not path.exists():
            path.write_bytes(download(asset["download"]))
        if hashlib.sha256(path.read_bytes()).hexdigest() != asset["sha256"]:
            raise SystemExit(f"{path} is not the file that was checked; look at {asset['source']}")
        print(path.name)


if __name__ == "__main__":
    main()
