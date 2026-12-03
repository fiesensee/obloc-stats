#!/usr/bin/env python3
"""Fetch the current guest count from obloc.ch and append it to data.csv."""

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://obloc.ch/_cmsbox_backends_/obloc/guestcounter/"
CSV_PATH = Path(__file__).resolve().parent / "data.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:159.0) Gecko/20100101 Firefox/159.0",
    "Accept": "application/json",
    "Content-Type": "application/json; charset=utf-8",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": "https://obloc.ch/",
}


def fetch_count() -> int:
    req = urllib.request.Request(URL, headers=HEADERS, method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    # The endpoint returns the number as a JSON string, e.g. "15"
    return int(payload)


def main() -> int:
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        count = fetch_count()
    except Exception as e:
        print(f"{ts} fetch failed: {e}", file=sys.stderr)
        return 1

    new_file = not CSV_PATH.exists()
    with CSV_PATH.open("a", encoding="utf-8", newline="") as f:
        if new_file:
            f.write("fetched_at,count\n")  # fetched_at is UTC, ISO 8601
        f.write(f"{ts},{count}\n")
    print(f"{ts} count={count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
