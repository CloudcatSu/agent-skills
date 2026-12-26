#!/usr/bin/env python3
"""Compare a catalogue with the song IDs that are in a playlist.

The ID file is what read_playlist.js returns: IDs separated by spaces or
new lines, where "123+4" means 123, 124, 125, 126 and 127.
"""
import argparse
import json


def read_ids(path):
    ids = set()
    with open(path, encoding="utf-8") as f:
        for token in f.read().split():
            first, _, extra = token.partition("+")
            ids.update(range(int(first), int(first) + int(extra or 0) + 1))
    return ids


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog")
    p.add_argument("ids")
    p.add_argument("--out", default="plan.json")
    o = p.parse_args()

    with open(o.catalog, encoding="utf-8") as f:
        catalog = json.load(f)
    have = read_ids(o.ids)
    plan = {"albums": [], "songs": []}
    for a in catalog:
        missing = [t for t in a["tracks"] if t["id"] not in have]
        if not missing:
            continue
        # A whole album is added in one click, but only if the catalogue saw all of it.
        if len(missing) == len(a["tracks"]) == a["trackCount"]:
            plan["albums"].append({"album": a["id"], "tracks": a["trackCount"], "name": a["name"]})
            print(f'ALBUM  {a["id"]}  {a["trackCount"]:>3}  {a["name"]}')
        else:
            plan["songs"].append({"album": a["id"], "name": a["name"], "ids": [t["id"] for t in missing]})
            print(f'SONGS  {a["id"]}  {len(missing):>3}  {a["name"]}: ' + "; ".join(t["name"] for t in missing))

    known = {t["id"] for a in catalog for t in a["tracks"]}
    total = sum(a["tracks"] for a in plan["albums"]) + sum(len(s["ids"]) for s in plan["songs"])
    with open(o.out, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    print(f"\nin playlist: {len(have)} unique | in catalogue: {len(known)} | to add: {total} -> {o.out}")
    if have - known:
        print(f"in the playlist but not in the catalogue: {len(have - known)} "
              f"(e.g. {sorted(have - known)[:5]})")


if __name__ == "__main__":
    main()
