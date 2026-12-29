---
name: simready-assets
description: Search, preview, download and convert free 3D models from NVIDIA SimReady Assets (about 3,300 models on Hugging Face, CC-BY-4.0). The catalogue has English and Traditional Chinese names and aliases. Downloads one model at a time and converts it to GLB, FBX, OBJ, STL or USDZ with Blender. Use when the user wants a free 3D model or prop of an everyday object, such as food, kitchenware, furniture, tools, car parts, warehouse or hospital equipment, or mentions SimReady, or asks for a 3D model of one of these in Chinese (找 3D 模型、免費模型、下載模型).
license: MIT
compatibility: Python 3.9+ with no extra packages. Converting needs Blender 4.2 or later (tested with 4.2 LTS and 5.3). Network access to huggingface.co.
---

# SimReady Assets

Reply in the user's language. The scripts are in `scripts/` next to this file and the catalogue is `data/catalog.csv`. Never download the whole dataset: it is about 500 GB, and a single model can be over 1 GB.

## 1. Find the model

```
python3 scripts/search.py 扳手
python3 scripts/search.py traffic cone --max-mb 100
python3 scripts/search.py --categories
```

- Every word must match. Words can be English or Chinese; the aliases hold synonyms in both, including Taiwanese usage (保桿, 千斤頂, 大同電鍋).
- If nothing matches, try a shorter word, a synonym, the other language, or `--categories` to browse.
- Names end in a variant such as `_a01` or `_b01`: the same object in another style or colour.
- Sizes are the download size in MB. A size starting with `~` is an estimate; `download.py --dry-run` gives the exact size.

The CSV columns are `name, category, category_zh, name_en, name_zh, aliases, variant, download_mb, full_mb, url`.

## 2. Let the user choose

Show the matches as a short list with the Chinese name, the English name and the size. When several variants or similar items match, fetch preview images so the user can see them:

```
python3 scripts/download.py NAME1 NAME2 --thumbnail --out PREVIEW_DIR
```

Show the images to the user (open them, or send them as files). Then ask which model they want, if it is not clear.

## 3. Ask for the file format

Ask which format they need, and name the software each one suits. Use a question with options if the tool is available. Recommend GLB unless the user named their software.

| Format | Good for | Notes |
|---|---|---|
| GLB | Blender, Unity (glTFast), Godot, Unreal Engine 5, Three.js and web pages, Windows 3D Viewer, PowerPoint | One file with textures. Best general choice. |
| FBX | Unity, Unreal Engine, Maya, 3ds Max, Cinema 4D, Blender | Textures in a `.fbm` folder next to the file. |
| OBJ | SketchUp, Rhino, ZBrush, Cinema 4D, Blender, almost every 3D program | `.obj` + `.mtl` + texture images in one folder. |
| STL | 3D printing: Bambu Studio, PrusaSlicer, Cura, Orca Slicer | Shape only, no colour. Real-world size in millimetres. |
| USDZ | Apple: AR Quick Look on iPhone and iPad, Reality Composer, Keynote | One file with textures. |
| USD (original) | NVIDIA Omniverse, Isaac Sim, Houdini | No conversion. Keeps physics (PhysX, MuJoCo, Newton). |

## 4. Download and convert

```
python3 scripts/download.py NAME --out DIR --format glb
```

- This downloads only the files the model needs (thumbnails and duplicate textures are skipped) and converts each main USD file into `DIR/converted/`. Use `--dry-run` first when the size is large or unknown, and tell the user the size before a download over 500 MB.
- Converting needs Blender. `convert.py` looks for it on the PATH, in `/Applications/Blender.app`, in `C:\Program Files\Blender Foundation\`, and in the `BLENDER` environment variable. If it is missing, tell the user and suggest https://www.blender.org/download/ (on a Mac: `brew install --cask blender`), or pass `--blender PATH`. Downloading works without Blender.
- To convert a model that is already downloaded: `python3 scripts/convert.py DIR/NAME/simready_usd/MAIN.usd --format fbx`.
- `HTTP 429` means Hugging Face rate limits; the script waits and retries. If it keeps happening, the user can set `HF_TOKEN` to a free Hugging Face token.

Tell the user where the converted file is, and what the notes in the table above mean for their format.

## 5. Credit

The models are under CC-BY-4.0: the user may use them in any project, also commercial, but must credit NVIDIA. Mention this once, with a credit line such as: `3D model: NVIDIA SimReady Assets (CC-BY-4.0)`.

## Good to know

- Converted models are static meshes. Physics, joints and simulation settings stay only in the original USD.
- Materials come from the USD preview materials. Colours can look slightly different from NVIDIA's own renders.
- Models are at real-world scale in metres (STL in millimetres).
