#!/usr/bin/env python3
"""Fetch mylazily/ziyuanzhan live monitor data and emit LibreTV-SourceList JSON to stdout."""
import json
import re
import ssl
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ONLINE_URL = "https://mylazily.github.io/ziyuanzhan/data/online.json"
CTX = ssl._create_unverified_context()
UA = {"User-Agent": "Mozilla/5.0 (compatible; LibreTV-AutoSources/1.0)"}


def main():
    req = urllib.request.Request(ONLINE_URL, headers=UA)
    with urllib.request.urlopen(req, timeout=45, context=CTX) as r:
        data = json.load(r)

    entries = []
    seen = set()
    for item in data.get("data", []):
        api = (item.get("api") or "").strip().rstrip("/")
        if "provide/vod" not in api or item.get("status") != "ok":
            continue
        key = re.sub(r"^https?://", "", api).lower()
        if key in seen:
            continue
        seen.add(key)
        name = re.sub(r"^[^\w\u4e00-\u9fa5]+", "", (item.get("name") or "").strip())
        try:
            rt = float(item.get("responseTime") or 99999)
        except (TypeError, ValueError):
            rt = 99999
        try:
            rating = float(item.get("rating") or 0)
        except (TypeError, ValueError):
            rating = 0
        entries.append({
            "name": name or "未命名源",
            "url": api,
            "_rt": rt,
            "_rating": rating,
        })

    # Prefer high rating and fast response; keep every online source as fallback.
    entries.sort(key=lambda e: (-e["_rating"], e["_rt"]))
    sources = [{"name": e["name"], "url": e["url"]} for e in entries]

    payload = {
        "name": "ziyuanzhan 实时监测源（自动同步）",
        "version": 3,
        "generatedAt": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "upstreamTimestamp": data.get("timestamp", ""),
        "sourceCount": len(sources),
        "sources": sources,
        "liveSources": [],
    }
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
