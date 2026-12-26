#!/usr/bin/env python3
"""Build a track catalogue from Apple's public iTunes API.

Sources can be mixed: artist IDs, album IDs and free-text searches.
Albums found by artist or search are kept only if they match --match.
Albums named with --album are always kept.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://itunes.apple.com"
MAX_RESULTS = 200  # API limit per request


def get(path, delay, **params):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    for wait in (30, 60, 120, None):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                results = json.load(r)["results"]
            time.sleep(delay)
            return results
        except urllib.error.HTTPError as e:
            if e.code not in (403, 429, 503) or wait is None:
                raise
            print(f"HTTP {e.code}, waiting {wait}s", file=sys.stderr)
            time.sleep(wait)


def batches(albums):
    """Group albums so that one lookup stays below the API's result limit."""
    group, size = [], 0
    for a in albums:
        n = a["trackCount"] + 1
        if group and (size + n > MAX_RESULTS - 20 or len(group) == 10):
            yield group
            group, size = [], 0
        group.append(a)
        size += n
    if group:
        yield group


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artist", action="append", default=[], help="Apple artist ID (repeatable)")
    p.add_argument("--album", action="append", default=[], help="Apple album ID (repeatable)")
    p.add_argument("--search", action="append", default=[], help="album search term (repeatable)")
    p.add_argument("--match", default="", help="regex tested on album name, artist and copyright")
    p.add_argument("--exclude", action="append", default=[], help="album ID to leave out (repeatable)")
    p.add_argument("--country", default="us", help="storefront code, e.g. us, jp, tw")
    p.add_argument("--delay", type=float, default=4, help="seconds between requests")
    p.add_argument("--out", default="catalog.json")
    o = p.parse_args()
    if not (o.artist or o.album or o.search):
        p.error("give at least one --artist, --album or --search")
    if o.search and not o.match:
        p.error("--search needs --match, or unrelated albums get in")

    rx = re.compile(o.match, re.I)
    albums = {}

    def collect(results, source, filtered=True):
        for x in results:
            if x.get("wrapperType") != "collection" or str(x["collectionId"]) in o.exclude:
                continue
            text = " ".join(x.get(k, "") for k in ("collectionName", "artistName", "copyright"))
            if not filtered or rx.search(text):
                albums.setdefault(x["collectionId"], {**x, "source": source})

    if o.album:
        collect(get("lookup", o.delay, id=",".join(o.album), country=o.country), "album", False)
    for a in o.artist:
        collect(get("lookup", o.delay, id=a, entity="album", limit=MAX_RESULTS, country=o.country), "artist")
    for q in o.search:
        collect(get("search", o.delay, term=q, entity="album", limit=MAX_RESULTS, country=o.country), "search")

    ordered = sorted(albums.values(), key=lambda a: (a["releaseDate"], a["collectionName"]))
    tracks = {}
    for group in batches(ordered):
        ids = ",".join(str(a["collectionId"]) for a in group)
        for t in get("lookup", o.delay, id=ids, entity="song", limit=MAX_RESULTS, country=o.country):
            if t.get("wrapperType") == "track":
                tracks[t["trackId"]] = t

    out = []
    for a in ordered:
        songs = sorted((t for t in tracks.values() if t["collectionId"] == a["collectionId"]),
                       key=lambda t: (t.get("discNumber", 1), t["trackNumber"]))
        out.append({
            "id": a["collectionId"], "name": a["collectionName"], "artist": a["artistName"],
            "date": a["releaseDate"][:10], "copyright": a.get("copyright", ""),
            "source": a["source"], "trackCount": a["trackCount"],
            "tracks": [{"id": t["trackId"], "name": t["trackName"], "artist": t["artistName"]} for t in songs],
        })
        flag = "" if len(songs) == a["trackCount"] else f"  !! only {len(songs)} tracks returned"
        print(f'{a["releaseDate"][:10]}  {a["collectionId"]}  {a["trackCount"]:>3}  [{a["source"]}] '
              f'{a["collectionName"]} | {a["artistName"]} | {a.get("copyright", "")}{flag}')

    with open(o.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f'\n{len(out)} albums, {sum(len(a["tracks"]) for a in out)} tracks -> {o.out}')


if __name__ == "__main__":
    main()
