"""Alternative orientations for the overview panel of the CIAC-121 slice figure.

Same scene as the overview in slices_pymol.py (full cage + full cavity coloured
0..max depth, three cutting planes in grey). Each orientation starts from a
reference frame and applies PyMOL turns. All renders are kept in
png/overview-variants/ together with a labelled contact sheet.

Usage (from docs/slices):  pymol -cq overview_variants.py
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pymol import cmd
from pymol.cgo import ALPHA, BEGIN, COLOR, END, LINES, LINEWIDTH, TRIANGLES, VERTEX

CAGE = "CIAC-121"
STEP = 0.6
OUT = "png/overview-variants"

cmd.load("../predictions/predictions.pse")
cmd.delete("all")
cmd.load(f"../predictions/pdbs/{CAGE}.pdb", CAGE)
cmd.load(f"../predictions/pdbs/{CAGE}-cavity.pdb", f"{CAGE}-cavity")
cmd.util.cbag(CAGE)
cmd.alter(f"{CAGE}-cavity", "vdw = 0.3")
cmd.hide("everything")
cmd.set("ray_opaque_background", 0)
cmd.set("depth_cue", 0)

cav = cmd.get_coords(f"{CAGE}-cavity")
DMAX = max(a.b for a in cmd.get_model(f"{CAGE}-cavity").atom)
x0 = cav.min(axis=0)
plane = x0 + np.round((cav.mean(axis=0) - x0) / STEP) * STEP

cmd.show("sticks", CAGE)
cmd.show("spheres", f"{CAGE}-cavity")
cmd.spectrum("b", "rainbow", f"{CAGE}-cavity", minimum=0, maximum=DMAX)

# cutting planes (k = normal axis; iu, iv = in-plane axes)
lo, hi = cav.min(axis=0) - 2.5, cav.max(axis=0) + 2.5
for name, (k, iu, iv) in {"xy": (2, 0, 1), "xz": (1, 0, 2), "yz": (0, 1, 2)}.items():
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

# reference frames: (screen-right, screen-up); viewer along u x v
FRAMES = {
    "front": (np.array([1, 0, 0]), np.array([0, 0, 1])),  # = xz slice view (as Fig. 2 / S4B)
    "top": (np.array([1, 0, 0]), np.array([0, 1, 0])),    # = xy slice view (down the prism axis)
    "side": (np.array([0, 1, 0]), np.array([0, 0, 1])),   # = yz slice view
}
# label: (frame, [(axis, degrees), ...], perspective?)
VARIANTS = {
    "01_front_y-35_x25": ("front", [("y", -35), ("x", 25)], True),  # current panel A
    "02_front_y35_x25": ("front", [("y", 35), ("x", 25)], True),
    "03_front_y-45_x35": ("front", [("y", -45), ("x", 35)], True),
    "04_front_y-20_x15": ("front", [("y", -20), ("x", 15)], True),
    "05_front_y-60_x20": ("front", [("y", -60), ("x", 20)], True),
    "06_front_y-35_x-25": ("front", [("y", -35), ("x", -25)], True),  # seen from below
    "07_top_x-40_y20": ("top", [("x", -40), ("y", 20)], True),        # tilted down the prism axis
    "08_side_y-30_x25": ("side", [("y", -30), ("x", 25)], True),
    "09_iso_ortho": ("front", [("y", -45), ("x", 35.264)], False),     # isometric, orthographic
}

paths = []
for label, (frame, turns, persp) in VARIANTS.items():
    u, v = FRAMES[frame]
    R = np.vstack([u, v, np.cross(u, v)]).astype(float)
    view = list(cmd.get_view())
    view[0:9] = R.T.flatten().tolist()
    cmd.set_view(view)
    for axis, deg in turns:
        cmd.turn(axis, deg)
    cmd.set("orthoscopic", 0 if persp else 1)
    cmd.zoom(CAGE, buffer=1.0, complete=1)
    out = f"{OUT}/{CAGE}-overview-{label}.png"
    cmd.png(out, width=2400, height=2400, dpi=600, ray=1)
    im = Image.open(out)
    b = im.getchannel("A").getbbox()
    im.crop((b[0] - 20, b[1] - 20, b[2] + 20, b[3] + 20)).save(out)
    # store the view so a chosen variant can be reproduced exactly
    with open(out.replace(".png", ".view.txt"), "w") as f:
        f.write(repr(cmd.get_view()) + "\n")
    paths.append((label, out))
    print("wrote", out)

# contact sheet
cell = 700
cols = 3
rows = -(-len(paths) // cols)
sheet = Image.new("RGB", (cols * cell, rows * (cell + 50)), "white")
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("DejaVuSans.ttf", 26)
except OSError:
    font = ImageFont.load_default()
for i, (label, p) in enumerate(paths):
    im = Image.open(p).convert("RGBA")
    im.thumbnail((cell - 20, cell - 20))
    x, y = (i % cols) * cell, (i // cols) * (cell + 50)
    sheet.paste(im, (x + (cell - im.width) // 2, y + 50 + (cell - im.height) // 2), im)
    draw.text((x + 15, y + 12), label, fill="black", font=font)
sheet.save(f"{OUT}/contact-sheet.png")
print("wrote", f"{OUT}/contact-sheet.png")
