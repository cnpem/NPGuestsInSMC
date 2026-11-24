"""Cut-away views of the CIAC-121 cavity through its centroid (PyMOL).

For each Cartesian plane (the cavity grid is axis-aligned, and for CIAC-121
the cavity principal axes coincide with x, y, z), the grid layer closest to
the cavity centroid is shown, coloured by depth with the PyMOL rainbow
rescaled to this cavity's own range (0 A to its maximum depth, 5.16 A)
instead of the 0-10 A scale of Figure S4. Cage atoms in front
of the plane are hidden so the viewer looks into the cut-open cage.

Usage (from docs/slices):  pymol -cq slices_pymol.py
"""
import numpy as np
from pymol import cmd

CAGE = "CIAC-121"
SESSION = "../predictions/predictions.pse"  # inherits lighting/stick style of Figure S4
STEP = 0.6  # grid spacing (Table S2)

cmd.load(SESSION)
# keep only the global settings (lighting, stick radius) of Figure S4
cmd.delete("all")
cmd.load(f"../predictions/pdbs/{CAGE}.pdb", CAGE)
cmd.load(f"../predictions/pdbs/{CAGE}-cavity.pdb", f"{CAGE}-cavity")
cmd.util.cbag(CAGE)  # element colours, green carbons (as in Figure S4)
cmd.alter(f"{CAGE}-cavity", "vdw = 0.3")  # cavity points drawn as small spheres
cmd.hide("everything")

cav = cmd.get_coords(f"{CAGE}-cavity")
DMAX = max(a.b for a in cmd.get_model(f"{CAGE}-cavity").atom)  # own colour scale: 0..max depth
print(f"colour scale 0-{DMAX:.2f} A")
centroid = cav.mean(axis=0)
x0 = cav.min(axis=0)
# grid layer nearest to the centroid along each axis
plane = x0 + np.round((centroid - x0) / STEP) * STEP

# (u, v, n): screen-right, screen-up, normal towards the viewer (u x v = n)
FRAMES = {
    "xy": (np.array([1, 0, 0]), np.array([0, 1, 0])),
    "xz": (np.array([1, 0, 0]), np.array([0, 0, 1])),
    "yz": (np.array([0, 1, 0]), np.array([0, 0, 1])),
}

cmd.set("orthoscopic", 1)
cmd.set("ray_opaque_background", 0)
cmd.set("sphere_scale", 1.0)
cmd.set("depth_cue", 0)

for name, (u, v) in FRAMES.items():
    n = np.cross(u, v)
    k = int(np.argmax(np.abs(n)))
    sgn = np.sign(n[k])
    p0 = plane[k]
    ax = "xyz"[k]
    cmd.delete("slab_*")
    # one grid layer of cavity points
    cmd.create("slab_cav", f"{CAGE}-cavity")
    # PyMOL has no coordinate selection keyword, so filter via flag 25
    model = cmd.get_model("slab_cav")
    keep = [i + 1 for i, a in enumerate(model.atom) if abs(a.coord[k] - p0) < STEP / 2]
    cmd.flag(25, "slab_cav", "clear")
    for start in range(0, len(keep), 500):
        cmd.flag(25, "slab_cav and index " + "+".join(map(str, keep[start:start + 500])), "set")
    cmd.remove("slab_cav and not flag 25")
    # cage atoms on/behind the plane
    cmd.create("slab_cage", CAGE)
    model = cmd.get_model("slab_cage")
    keep = [i + 1 for i, a in enumerate(model.atom) if sgn * (a.coord[k] - p0) <= 0.3]
    cmd.flag(25, "slab_cage", "clear")
    for start in range(0, len(keep), 500):
        cmd.flag(25, "slab_cage and index " + "+".join(map(str, keep[start:start + 500])), "set")
    cmd.remove("slab_cage and not flag 25")

    cmd.show("sticks", "slab_cage")
    cmd.show("spheres", "slab_cav")
    cmd.spectrum("b", "rainbow", "slab_cav", minimum=0, maximum=DMAX)

    R = np.vstack([u, v, n]).astype(float)  # model -> camera
    view = list(cmd.get_view())
    view[0:9] = R.T.flatten().tolist()  # PyMOL stores the matrix column-major
    cmd.set_view(view)
    cmd.zoom(CAGE, buffer=1.0, complete=1)
    cmd.origin(position=centroid.tolist())
    v2 = list(cmd.get_view())
    v2[15], v2[16] = 0.0, 10000.0  # disable clipping
    cmd.set_view(v2)
    out = f"png/{CAGE}-slice-{name}.png"
    cmd.png(out, width=2400, height=2400, dpi=600, ray=1)
    print(f"{name}: plane {ax} = {p0:.2f} A, {cmd.count_atoms('slab_cav')} cavity points, "
          f"max depth {max(a.b for a in cmd.get_model('slab_cav').atom):.2f} A -> {out}")

# ---------------------------------------------------------------------------
# Overview: full cage + full cavity, oblique view, cutting planes outlined
# ---------------------------------------------------------------------------
from pymol.cgo import ALPHA, BEGIN, COLOR, END, LINES, LINEWIDTH, TRIANGLES, VERTEX

cmd.delete("slab_*")
cmd.show("sticks", CAGE)
cmd.show("spheres", f"{CAGE}-cavity")
cmd.spectrum("b", "rainbow", f"{CAGE}-cavity", minimum=0, maximum=DMAX)

lo, hi = cav.min(axis=0) - 2.5, cav.max(axis=0) + 2.5
for name, (u, v) in FRAMES.items():
    k = int(np.argmax(np.abs(np.cross(u, v))))
    iu, iv = int(np.argmax(u)), int(np.argmax(v))
    corners = []
    for a, b in ((lo[iu], lo[iv]), (hi[iu], lo[iv]), (hi[iu], hi[iv]), (lo[iu], hi[iv])):
        p = np.zeros(3)
        p[k], p[iu], p[iv] = plane[k], a, b
        corners.append(p.tolist())
    fill = [ALPHA, 0.18, COLOR, 0.6, 0.6, 0.6, BEGIN, TRIANGLES]
    for idx in (0, 1, 2, 0, 2, 3):
        fill += [VERTEX, *corners[idx]]
    fill += [END]
    edge = [ALPHA, 1.0, LINEWIDTH, 3.0, COLOR, 0.15, 0.15, 0.15, BEGIN, LINES]
    for i in range(4):
        edge += [VERTEX, *corners[i], VERTEX, *corners[(i + 1) % 4]]
    edge += [END]
    cmd.load_cgo(fill, f"plane_{name}_fill")
    cmd.load_cgo(edge, f"plane_{name}_edge")

# oblique view: start from the xz frame, then turn to show all three planes
u, v = FRAMES["xz"]
R = np.vstack([u, v, np.cross(u, v)]).astype(float)
view = list(cmd.get_view())
view[0:9] = R.T.flatten().tolist()
cmd.set_view(view)
cmd.turn("y", -35)
cmd.turn("x", 25)
cmd.set("orthoscopic", 0)
cmd.zoom(CAGE, buffer=1.0, complete=1)
cmd.png(f"png/{CAGE}-overview.png", width=2400, height=2400, dpi=600, ray=1)
print(f"overview -> png/{CAGE}-overview.png")

# Crop all renders to one common bounding box (union of non-transparent pixels)
from PIL import Image

paths = [f"png/{CAGE}-slice-{name}.png" for name in FRAMES]
boxes = [Image.open(p).getchannel("A").getbbox() for p in paths]
box = (min(b[0] for b in boxes) - 20, min(b[1] for b in boxes) - 20,
       max(b[2] for b in boxes) + 20, max(b[3] for b in boxes) + 20)
for p in paths:
    Image.open(p).crop(box).save(p)
print("cropped to", box)
ov = f"png/{CAGE}-overview.png"
b = Image.open(ov).getchannel("A").getbbox()
Image.open(ov).crop((b[0] - 20, b[1] - 20, b[2] + 20, b[3] + 20)).save(ov)
