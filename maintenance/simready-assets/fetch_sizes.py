#!/usr/bin/env python3
"""Update sizes.json with the asset folders of NVIDIA SimReady Assets.

    python3 fetch_sizes.py            # only folders not in sizes.json yet
    python3 fetch_sizes.py --refresh  # query every folder again

For each folder it stores the full size and the size download.py skips
(thumbnails and source_assets), so download size = full - skip. Folders that
are no longer in the dataset are removed. Progress is saved every 50 folders,
so the script can be stopped and run again.

Hugging Face rate limits anonymous use; set HF_TOKEN to a free token to go faster.
"""
import argparse
import concurrent.futures as cf
import json
import os
import sys
import time
import urllib.error
import urllib.request

REPO = "nvidia/simready-assets"
API = f"https://huggingface.co/api/datasets/{REPO}"
HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = os.path.join(HERE, "sizes.json")
SKIPPED = ("simready_usd/source_assets", "simready_usd/.thumbs", "simready_usd/Textures/.thumbs")


def get_json(url, attempts=6):
    headers = {"User-Agent": "simready-assets-skill"}
    if os.environ.get("HF_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['HF_TOKEN']}"
    for i in range(attempts):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60)
            return json.load(r), r.headers.get("Link") or ""
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, ""
            if e.code == 429 or e.code >= 500:
                time.sleep(30 * (i + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(10 * (i + 1))
    raise RuntimeError(f"Could not fetch {url}")


def list_folders():
    url, names = f"{API}/tree/main?limit=1000", []
    while url:
        items, link = get_json(url)
        names += [x["path"] for x in items if x["type"] == "directory"]
        url = None
        for part in link.split(","):
            if 'rel="next"' in part:
                url = part[part.find("<") + 1:part.find(">")]
    return sorted(names)


def treesize(path):
    data, _ = get_json(f"{API}/treesize/main/{path}")
    return data["size"] if data else 0


def measure(name):
    return name, {"full": treesize(name), "skip": sum(treesize(f"{name}/{s}") for s in SKIPPED)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="query every folder again")
    ap.add_argument("--workers", type=int, default=3, help="parallel requests (default 3)")
    args = ap.parse_args()

    sizes = json.load(open(SIZES)) if os.path.exists(SIZES) else {}
    folders = list_folders()
    gone = sorted(set(sizes) - set(folders))
    for name in gone:
        del sizes[name]
    todo = folders if args.refresh else [f for f in folders if f not in sizes]
    print(f"{len(folders)} folders in the dataset, {len(gone)} removed, {len(todo)} to query", flush=True)

    def save():
        with open(SIZES, "w") as f:
            json.dump(dict(sorted(sizes.items())), f, indent=0, separators=(",", ":"))

    with cf.ThreadPoolExecutor(args.workers) as ex:
        for n, (name, value) in enumerate(ex.map(measure, todo), 1):
            sizes[name] = value
            if n % 50 == 0:
                save()
                print(f"  {n}/{len(todo)}", flush=True)
    save()
    print("done")


if __name__ == "__main__":
    sys.exit(main())
