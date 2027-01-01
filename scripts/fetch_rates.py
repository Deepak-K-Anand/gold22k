#!/usr/bin/env python3
"""Fetch daily 22K gold rates (INR per gram) and merge them into site/data/rates.json."""
import json
import sys
import time
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

API = ("https://cmsapi.groww.in/api/v1/metal-rates/country/graph"
       "?metal=gold&purity=TWENTY_TWO&range={}")
OUT = Path(__file__).resolve().parent.parent / "site" / "data" / "rates.json"


def fetch(rng):
    req = urllib.request.Request(API.format(rng), headers={"User-Agent": "gold22k/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as res:
                body = json.load(res)
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    if body.get("purity") != "TWENTY_TWO" or not body.get("data"):
        raise ValueError(f"unexpected response for range={rng}")
    rows = {}
    for row in body["data"]:
        date.fromisoformat(row["date"])  # raises on a bad date
        if not 1000 < row["price"] < 100000:
            raise ValueError(f"implausible price: {row}")
        rows[row["date"]] = row["price"]
    return rows


def main():
    # Keep what we already have, so history grows past the API's 400-day window.
    history = {}
    if OUT.exists():
        history = {r["date"]: r["price"] for r in json.loads(OUT.read_text())["data"]}
    history.update(fetch("ALL"))
    history.update(fetch("W1"))  # newest values win

    payload = {
        "purity": "22K",
        "unit": "INR per gram",
        "source": "groww.in",
        "data": [{"date": d, "price": history[d]} for d in sorted(history)],
    }
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, separators=(",", ":")))
    tmp.replace(OUT)
    # Time of this successful fetch. Deployed with the site but not committed.
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    OUT.with_name("status.json").write_text(json.dumps({"fetched": now}))
    last = payload["data"][-1]
    print(f"{len(history)} days saved, latest {last['date']} = {last['price']}/g")


if __name__ == "__main__":
    sys.exit(main())
