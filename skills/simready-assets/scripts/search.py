#!/usr/bin/env python3
"""Search the SimReady asset catalogue in English or Chinese.

    python3 search.py 扳手
    python3 search.py "traffic cone" --max-mb 100
    python3 search.py --category handTool --limit 50
    python3 search.py --categories          # list categories

Every word must match the name, English name, Chinese name, aliases or
category. Results are sorted by how well they match, then by size.
"""
import argparse
import csv
import os
import sys

CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "catalog.csv")
FIELDS = ("name", "name_en", "name_zh", "aliases", "category", "category_zh")


def load():
    with open(CATALOG, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def size(row):
    return float(row["download_mb"] or row["full_mb"])


def score(row, words):
    total = 0
    for w in words:
        best = 0
        for field, weight in (("name_zh", 4), ("name_en", 3), ("aliases", 2), ("name", 2),
                              ("category_zh", 1), ("category", 1)):
            v = row[field].lower()
            if w in v:
                best = max(best, weight * (2 if v == w or v.startswith(w) else 1))
        if not best:
            return 0
        total += best
    return total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*", help="search words, English or Chinese")
    ap.add_argument("--category", help="only this category (English or Chinese name)")
    ap.add_argument("--max-mb", type=float, help="only assets up to this download size")
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--categories", action="store_true", help="list categories with counts")
    args = ap.parse_args()
    rows = load()

    if args.categories:
        counts = {}
        for r in rows:
            k = (r["category"], r["category_zh"])
            counts[k] = counts.get(k, 0) + 1
        for (en, zh), n in sorted(counts.items(), key=lambda x: -x[1]):
            print(f"{en}\t{zh}\t{n}")
        return

    if args.category:
        c = args.category.lower()
        rows = [r for r in rows if r["category"].lower() == c or r["category_zh"] == args.category]
    if args.max_mb is not None:
        rows = [r for r in rows if size(r) <= args.max_mb]
    words = [w.lower() for w in args.words]
    if words:
        scored = [(score(r, words), r) for r in rows]
        rows = [r for s, r in sorted(((s, r) for s, r in scored if s), key=lambda x: (-x[0], size(x[1])))]
    else:
        rows = sorted(rows, key=lambda r: r["name"])

    if not rows:
        sys.exit("No match. Try a shorter word, a synonym, or the other language.")
    print(f"{len(rows)} match(es)" + (f", showing {args.limit}" if len(rows) > args.limit else ""))
    print("name\tname_zh\tname_en\tdownload_MB")
    for r in rows[:args.limit]:
        mb = r["download_mb"] or f"~{float(r['full_mb']) / 2:.0f}"
        print(f"{r['name']}\t{r['name_zh']}\t{r['name_en']}\t{mb}")


if __name__ == "__main__":
    main()
