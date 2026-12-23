"""Checks a running service from the outside: the version address, then one real frame.

Usage: python tests/check_container.py http://127.0.0.1:8000 <commit>
"""

import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

LIBRARY_VERSION = "1.135.0"
FRAMES_FILE = Path(__file__).parent / "data" / "grbbeta-frames.txt"
SECONDS_TO_START = 30


def call(url: str, body: object = None) -> Any:
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.load(response)


def wait_for_version(base: str) -> Any:
    deadline = time.monotonic() + SECONDS_TO_START
    while True:
        try:
            return call(f"{base}/v1/version")
        except OSError:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.5)


def expect(what: str, got: object, wanted: object) -> None:
    if got != wanted:
        sys.exit(f"FAILED {what}: got {got!r}, wanted {wanted!r}")
    print(f"ok {what}: {got!r}")


def main() -> None:
    base, commit = sys.argv[1].rstrip("/"), sys.argv[2]

    version = wait_for_version(base)
    expect("service_commit", version["service_commit"], commit)
    expect("library version", version["satnogs_decoders_version"], LIBRARY_VERSION)

    lines = FRAMES_FILE.read_text().splitlines()
    frame = next(line for line in lines if line and not line.startswith("#"))
    answer = call(
        f"{base}/v1/decode",
        {"decoder": "grbbeta", "frames": [{"id": "first", "hex": frame}]},
    )
    expect("decode service_commit", answer["service_commit"], commit)
    expect("decode library version", answer["decoder_version"], LIBRARY_VERSION)
    result = answer["results"][0]
    expect("frame id", result["id"], "first")
    expect("frame decoded", result["ok"], True)
    expect("frame has fields", bool(result["fields"]), True)


if __name__ == "__main__":
    main()
