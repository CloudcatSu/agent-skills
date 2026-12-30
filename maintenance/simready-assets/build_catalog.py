#!/usr/bin/env python3
"""Build skills/simready-assets/data/catalog.csv from the files in this folder.

    python3 build_catalog.py

Inputs (next to this script):
  sizes.json        folder name -> {"full": bytes, "skip": bytes}, from fetch_sizes.py
  translations.tsv  stem, name_zh, aliases  (stem = folder name without _a01 etc.)
  categories.tsv    category, category_zh   (category = part before the first _)

Stems or categories with no translation are written to missing_translations.tsv
and missing_categories.tsv, and the script exits with 1. Fill them in, copy the
rows into translations.tsv or categories.tsv, and run it again.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "skills", "simready-assets", "data", "catalog.csv")
URL = "https://huggingface.co/datasets/nvidia/simready-assets/tree/main/"


def read_tsv(name, columns):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        rows = csv.reader(f, delimiter="\t")
        header = next(rows)
        assert header == columns, f"{name}: expected columns {columns}, got {header}"
        return {r[0]: r[1:] for r in rows if r}


def split_name(name):
    """box_cardboard_a01 -> ("box_cardboard", "a01")."""
    m = re.match(r"^(.*?)(?:_([a-z]?\d+[a-z]?))?$", name)
    return m.group(1), m.group(2) or ""


def readable(stem):
    """Turn a stem into a readable English name: handTool_socket_7_16in -> Hand tool socket 7/16in."""
    stem = stem.replace("HVgenerator", "HV_generator").replace("XrayArm", "Xray_Arm")
    for a, b in (("tSlot", "T-slot"), ("tHandle", "T-handle"), ("lShape", "L-shape")):
        stem = stem.replace(a, b)
    if stem.startswith("handTool_pry_bar_"):
        stem = re.sub(r"_(\d+)_(\d+)in$", r"_\1.\2in", stem)  # 11_8in -> 11.8in
    if re.match(r"handTool_(socket|wrench)_\d", stem):
        stem = re.sub(r"_(\d+)_(\d+)_(\d+)in$", r"_\1-\2/\3in", stem)  # 1_1_4in -> 1-1/4in
        stem = re.sub(r"_(\d+)_(\d+)in$", r"_\1/\2in", stem)  # 7_16in -> 7/16in
    words = []
    for part in re.sub(r"(?<![a-z])3d(?=_|$)", "3D", stem).split("_"):
        for w in re.findall(r"[\w.-]*[-/.][\w./-]*|3D|[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z0-9]+|[A-Z0-9]+", part):
            # model codes such as v12, c5w, m4 read better in capitals
            words.append(w.upper() if re.fullmatch(r"[a-z]{1,2}\d+[a-z]?", w) else w)
    s = " ".join(w if (w.isupper() and len(w) > 1) or re.search(r"[-/.]", w) else w.lower() for w in words)
    return s[:1].upper() + s[1:]


def main():
    sizes = json.load(open(os.path.join(HERE, "sizes.json")))
    names = read_tsv("translations.tsv", ["stem", "name_zh", "aliases"])
    cats = read_tsv("categories.tsv", ["category", "category_zh"])

    rows, missing, missing_cats = [], set(), set()
    for name in sorted(sizes):
        stem, variant = split_name(name)
        cat = name.split("_")[0]
        if stem not in names:
            missing.add(stem)
        if cat not in cats:
            missing_cats.add(cat)
        zh, aliases = names.get(stem, ["", ""])
        full, skip = sizes[name]["full"], sizes[name]["skip"]
        rows.append({
            "name": name,
            "category": cat,
            "category_zh": cats.get(cat, [""])[0],
            "name_en": readable(stem),
            "name_zh": zh,
            "aliases": aliases,
            "variant": variant,
            "download_mb": round((full - skip) / 1e6, 1),
            "full_mb": round(full / 1e6, 1),
            "url": URL + name,
        })

    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {os.path.normpath(OUT)}")

    for fname, header, items in (("missing_translations.tsv", "stem\tname_zh\taliases", missing),
                                 ("missing_categories.tsv", "category\tcategory_zh", missing_cats)):
        path = os.path.join(HERE, fname)
        if items:
            with open(path, "w", encoding="utf-8") as f:
                f.write(header + "\n" + "".join(f"{s}\t\t\n" if "aliases" in header else f"{s}\t\n"
                                                for s in sorted(items)))
            print(f"{len(items)} without translation: see {fname}")
        elif os.path.exists(path):
            os.remove(path)
    return 1 if missing or missing_cats else 0


if __name__ == "__main__":
    sys.exit(main())
