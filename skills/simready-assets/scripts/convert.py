#!/usr/bin/env python3
"""Convert a SimReady USD file to GLB, FBX, OBJ, STL or USDZ with Blender.

    python3 convert.py MODEL.usd --format glb [--out DIR] [--blender PATH]

Run it with normal Python: it finds Blender and runs itself inside it in the
background. Textures come along for GLB, FBX, OBJ and USDZ. STL has no colour.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

FORMATS = ("glb", "gltf", "fbx", "obj", "stl", "usdz")


def find_blender(explicit=None):
    candidates = [explicit, os.environ.get("BLENDER"), shutil.which("blender")]
    candidates += [
        "/Applications/Blender.app/Contents/MacOS/Blender",
        os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    ]
    candidates += sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"), reverse=True)
    candidates += sorted(glob.glob("/opt/blender*/blender"), reverse=True)
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return None


def parse(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("usd", help="the main .usd file of the asset")
    ap.add_argument("--format", required=True, choices=FORMATS)
    ap.add_argument("--out", help="output folder (default: next to the asset folder, in converted/)")
    ap.add_argument("--blender", help="path to the Blender program")
    return ap.parse_args(argv)


def launcher():
    args = parse(sys.argv[1:])
    blender = find_blender(args.blender)
    if not blender:
        sys.exit("Blender was not found. Install it (https://www.blender.org/download/, "
                 "or `brew install --cask blender` on a Mac), or pass --blender PATH.")
    cmd = [blender, "--background", "--factory-startup", "--python", os.path.abspath(__file__), "--"]
    cmd += sys.argv[1:]
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith(("OUTPUT:", "WARNING:", "ERROR:"))]
    print("\n".join(lines))
    if r.returncode != 0 or not any(l.startswith("OUTPUT:") for l in lines):
        sys.stderr.write(r.stdout[-3000:] + r.stderr[-3000:])
        sys.exit("Conversion failed.")


def run(op, quiet=(), **kwargs):
    """Call a Blender operator with only the options this Blender version has."""
    known = {p.identifier for p in op.get_rna_type().properties}
    dropped = sorted(k for k in kwargs if k not in known and k not in quiet)
    if dropped:
        print(f"WARNING: this Blender has no option {', '.join(dropped)}; using its default")
    return op(**{k: v for k, v in kwargs.items() if k in known})


def flatten_pbr_maps(bpy):
    """FBX and OBJ cannot carry metallic or roughness textures. Replace each such
    texture with its average value over the faces that use the material, so metal
    parts still look like metal."""
    channels = {"Red": 0, "Green": 1, "Blue": 2, "R": 0, "G": 1, "B": 2}
    size = 128
    pixels = {}

    def image_pixels(img):
        if img.name not in pixels:
            small = img.copy()
            small.scale(size, size)
            pixels[img.name] = small.pixels[:]
            bpy.data.images.remove(small)
        return pixels[img.name]

    # UV coordinates of the faces that use each material (a sample is enough).
    uvs = {}
    for obj in bpy.data.objects:
        if obj.type != "MESH" or not obj.data.uv_layers.active:
            continue
        mesh, layer = obj.data, obj.data.uv_layers.active.data
        for poly in mesh.polygons:
            if poly.material_index >= len(obj.material_slots):
                continue
            mat = obj.material_slots[poly.material_index].material
            if not mat:
                continue
            bucket = uvs.setdefault(mat.name, [])
            if len(bucket) < 4000:
                bucket.extend(tuple(layer[i].uv) for i in poly.loop_indices)

    def mean(mat, node, ch):
        px = image_pixels(node.image)
        scale = (1.0, 1.0)
        vec = node.inputs.get("Vector")
        if vec and vec.is_linked and vec.links[0].from_node.type == "MAPPING":
            sc = vec.links[0].from_node.inputs.get("Scale")
            if sc and not sc.is_linked:
                scale = (sc.default_value[0], sc.default_value[1])
        coords = uvs.get(mat.name)
        if coords:
            vals = []
            for u, v in coords:
                x = int((u * scale[0]) % 1.0 * size) % size
                y = int((v * scale[1]) % 1.0 * size) % size
                vals.append(px[(y * size + x) * 4 + ch])
        else:
            vals = px[ch::4]
        return sum(vals) / len(vals) if vals else 0.0

    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        tree = mat.node_tree
        for bsdf in [n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"]:
            for socket_name in ("Metallic", "Roughness"):
                sock = bsdf.inputs.get(socket_name)
                if not sock or not sock.is_linked:
                    continue
                link = sock.links[0]
                node, ch = link.from_node, channels.get(link.from_socket.name, 0)
                if node.type in ("SEPARATE_COLOR", "SEPRGB") and node.inputs[0].is_linked:
                    node = node.inputs[0].links[0].from_node
                if node.type != "TEX_IMAGE" or not node.image:
                    continue
                try:
                    value = mean(mat, node, ch)
                except Exception:
                    continue
                tree.links.remove(link)
                sock.default_value = value


def in_blender():
    import bpy

    args = parse(sys.argv[sys.argv.index("--") + 1:])
    usd = os.path.abspath(args.usd)
    # .../<asset>/simready_usd/<file>.usd
    asset_dir = os.path.dirname(os.path.dirname(usd))
    name = os.path.splitext(os.path.basename(usd))[0]
    out_dir = os.path.abspath(args.out or os.path.join(os.path.dirname(asset_dir), "converted"))
    os.makedirs(out_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    # support_scene_instancing=False turns USD instances into plain meshes;
    # otherwise exporters write the prototype and the instance on top of each other.
    run(bpy.ops.wm.usd_import, filepath=usd, import_usd_preview=True, set_material_blend=True,
        import_render=True, import_proxy=False, import_guide=False,
        support_scene_instancing=False, import_visible_only=True)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        print("ERROR: no meshes were imported")
        sys.exit(1)
    # Leave out physics collision helpers, which are not part of the visible model.
    for o in list(bpy.context.scene.objects):
        low = o.name.lower()
        if o.type == "MESH" and ("collision" in low or "collider" in low or o.hide_render):
            bpy.data.objects.remove(o, do_unlink=True)

    fmt = args.format
    if fmt in ("fbx", "obj"):
        flatten_pbr_maps(bpy)
    ext = fmt
    target = os.path.join(out_dir if fmt in ("glb", "stl", "usdz") else os.path.join(out_dir, f"{name}_{fmt}"),
                          f"{name}.{ext}")
    os.makedirs(os.path.dirname(target), exist_ok=True)

    if fmt in ("glb", "gltf"):
        run(bpy.ops.export_scene.gltf, filepath=target,
            export_format="GLB" if fmt == "glb" else "GLTF_SEPARATE",
            export_image_format="AUTO", export_yup=True)
    elif fmt == "fbx":
        run(bpy.ops.export_scene.fbx, filepath=target, path_mode="COPY", embed_textures=False,
            apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y")
    elif fmt == "obj":
        run(bpy.ops.wm.obj_export, filepath=target, export_materials=True, path_mode="COPY",
            export_pbr_extensions=True, forward_axis="NEGATIVE_Z", up_axis="Y")
        # Most programs read map_Bump as a height map, which makes a normal map
        # render black. "norm" is the PBR extension for normal maps.
        mtl = os.path.splitext(target)[0] + ".mtl"
        if os.path.exists(mtl):
            import re
            text = open(mtl).read()
            text = re.sub(r"^map_Bump(?: -bm [0-9.]+)? ", "norm ", text, flags=re.M)
            open(mtl, "w").write(text)
    elif fmt == "stl":
        # Slicers read STL as millimetres; Blender works in metres.
        run(bpy.ops.wm.stl_export, filepath=target, apply_modifiers=True, global_scale=1000.0)
    elif fmt == "usdz":
        # Blender 4.2-4.x uses export_textures, newer versions export_textures_mode.
        run(bpy.ops.wm.usd_export, quiet=("export_textures", "export_textures_mode"),
            filepath=target, export_materials=True, export_textures=True, export_textures_mode="NEW")

    print(f"OUTPUT: {target}")
    if fmt == "stl":
        print("WARNING: STL keeps only the shape, no colour or textures. Written in millimetres "
              "at real-world size; scale it in your slicer if you want it smaller.")


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401  (only importable inside Blender)
    except ImportError:
        launcher()
    else:
        in_blender()
