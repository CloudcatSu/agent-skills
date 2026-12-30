# Updating the simready-assets catalogue

These files build `skills/simready-assets/data/catalog.csv`. The skill doesn't use them; they're here so the catalogue can be rebuilt when NVIDIA adds or removes models.

| File | What it is |
|---|---|
| `fetch_sizes.py` | Lists the dataset's folders and records each one's size in `sizes.json` |
| `build_catalog.py` | Builds `catalog.csv` from the three data files |
| `sizes.json` | Folder name → `full` size and `skip` size (thumbnails and `source_assets`, which `download.py` leaves out), in bytes |
| `translations.tsv` | `stem` → Chinese name and aliases. The stem is the folder name without its variant suffix (`box_cardboard_a01` → `box_cardboard`) |
| `categories.tsv` | Category (the part of the name before the first `_`) → Chinese name |

Needs Python 3.9 or later, no extra packages.

## When the dataset changes

1. Pick up new folders and drop removed ones:

   ```bash
   python3 maintenance/simready-assets/fetch_sizes.py
   ```

   It only queries folders that aren't in `sizes.json` yet. Use `--refresh` to query every folder again (3285 folders take about an hour without a token). Hugging Face rate-limits anonymous use; set `HF_TOKEN` to a free read token to go faster. The script saves every 50 folders, so it can be stopped and run again.

2. Rebuild the catalogue:

   ```bash
   python3 maintenance/simready-assets/build_catalog.py
   ```

   If some stems or categories have no translation yet, it still writes the CSV but exits with 1, and lists them in `missing_translations.tsv` or `missing_categories.tsv` with empty columns.

3. Fill in the missing rows, copy them into `translations.tsv` or `categories.tsv`, delete the `missing_*.tsv` files, and run step 2 again until it exits with 0.

4. Check a few searches and commit `catalog.csv` with the updated data files.

## How to write translations

- `name_zh`: the Traditional Chinese name a Taiwanese user would search for, such as 紙箱, 交通錐, 套筒.
- `aliases`: other words people might type, Chinese and English, separated by `; `. Include common synonyms, trade names and shorter forms, such as `bucky stand; 胸腔攝影架; 醫療設備`.
- Keep sizes and model codes as they appear in the English name, for example `套筒 1/2in`.

English names (`name_en`) are made from the folder name by `readable()` in `build_catalog.py`. If a new name splits badly, add a rule there.
