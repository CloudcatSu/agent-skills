#!/usr/bin/env python3
"""Download single assets from the NVIDIA SimReady Assets dataset on Hugging Face.

Only the files needed to open the model are fetched: thumbnails and the
duplicate textures in source_assets/ are skipped, which roughly halves the size.

    python3 download.py NAME [NAME ...] --out DIR [--format glb] [--dry-run]
    python3 download.py NAME [NAME ...] --thumbnail --out DIR   # preview images only

With --format, each model is converted right after its download (see convert.py).

Set HF_TOKEN to a Hugging Face token if you hit rate limits (optional).
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

REPO = "nvidia/simready-assets"
API = f"https://huggingface.co/api/datasets/{REPO}/tree/main/"
RESOLVE = f"https://huggingface.co/datasets/{REPO}/resolve/main/"


def request(url):
    headers = {"User-Agent": "simready-assets-skill"}
    token = os.environ.get("HF_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.Request(url, headers=headers)


def open_url(url, attempts=5):
    for i in range(attempts):
        try:
            return urllib.request.urlopen(request(url), timeout=60)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            if e.code == 429 or e.code >= 500:
                wait = 30 * (i + 1)
                print(f"  HTTP {e.code}, retrying in {wait}s"
                      + (" (set HF_TOKEN to avoid rate limits)" if e.code == 429 else ""),
                      file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"Could not fetch {url}")


def list_files(name):
    url = API + urllib.parse.quote(name) + "?recursive=true"
    files = []
    while url:
        r = open_url(url)
        files += [x for x in json.load(r) if x["type"] == "file"]
        link = r.headers.get("Link") or ""
        url = None
        for part in link.split(","):
            if 'rel="next"' in part:
                url = part[part.find("<") + 1:part.find(">")]
    return files


def wanted(path, all_files):
    if all_files:
        return True
    parts = path.split("/")
    if ".thumbs" in parts:
        return False
    if "source_assets" in parts and not path.endswith(".mdl"):
        return False  # same textures as Textures/
    return True


def fetch(path, dest):
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    tmp = dest + ".part"
    with open_url(RESOLVE + urllib.parse.quote(path)) as r, open(tmp, "wb") as w:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            w.write(chunk)
    os.replace(tmp, dest)


def thumbnail(name, out):
    try:
        files = list_files(name)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"{name}: not found in the dataset", file=sys.stderr)
            return
        raise
    def rank(path):
        if path.endswith("_thumbnail.png"):
            return 0
        if "/simready_usd/.thumbs/" in path and path.endswith((".usd.png", ".usda.png")):
            return 1
        return None

    thumbs = sorted((f["path"] for f in files if rank(f["path"]) is not None), key=rank)
    if not thumbs:
        print(f"{name}: no thumbnail")
        return
    dest = os.path.join(out, name + ".png")
    fetch(thumbs[0], dest)
    print(f"{name}: {os.path.abspath(dest)}")


def download(name, out, dry_run, all_files):
    try:
        files = [f for f in list_files(name) if wanted(f["path"], all_files)]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"{name}: not found in the dataset", file=sys.stderr)
            return None
        raise
    total = sum(f["size"] for f in files)
    print(f"{name}: {len(files)} files, {total / 1e6:.0f} MB")
    if dry_run:
        return None
    done = 0
    for f in files:
        dest = os.path.join(out, f["path"])
        if os.path.exists(dest) and os.path.getsize(dest) == f["size"]:
            done += f["size"]
            continue
        fetch(f["path"], dest)
        done += f["size"]
        print(f"  {done / 1e6:.0f}/{total / 1e6:.0f} MB", end="\r", flush=True)
    print()
    root = os.path.join(out, name, "simready_usd")
    usds = sorted(p for p in os.listdir(root) if p.endswith((".usd", ".usda", ".usdc")))
    for u in usds:
        print(f"  main file: {os.path.join(root, u)}")
    return [os.path.join(root, u) for u in usds]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="+", help="asset folder names, e.g. box_cardboard_a01")
    ap.add_argument("--out", default="simready", help="download folder (default: ./simready)")
    ap.add_argument("--dry-run", action="store_true", help="only show the download size")
    ap.add_argument("--all-files", action="store_true", help="also fetch thumbnails and source_assets")
    ap.add_argument("--thumbnail", action="store_true", help="only fetch a preview image of each asset")
    ap.add_argument("--format", choices=("usd", "glb", "gltf", "fbx", "obj", "stl", "usdz"),
                    help="convert after download (needs Blender); usd keeps the original")
    ap.add_argument("--blender", help="path to the Blender program, for --format")
    args = ap.parse_args()
    failed = False
    for n in args.names:
        if args.thumbnail:
            thumbnail(n.strip("/"), args.out)
            continue
        usds = download(n.strip("/"), args.out, args.dry_run, args.all_files)
        if usds and args.format and args.format != "usd":
            convert = os.path.join(os.path.dirname(os.path.abspath(__file__)), "convert.py")
            for u in usds:
                cmd = [sys.executable, convert, u, "--format", args.format,
                       "--out", os.path.join(args.out, "converted")]
                if args.blender:
                    cmd += ["--blender", args.blender]
                sys.stdout.flush()
                failed |= subprocess.run(cmd).returncode != 0
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
