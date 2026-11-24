"""Export the RGB values PyMOL assigns with `spectrum b, rainbow, minimum=0,
maximum=10` (the colouring used for the Figure S4 cavity points) to CSV.

Usage: pymol -cq colorbar/export_palette.py  (run from docs/predictions)
"""
from pymol import cmd, stored

N = 256
for i in range(N):
    cmd.pseudoatom("ramp", pos=[i, 0, 0], b=10.0 * i / (N - 1), name=f"P{i}")
cmd.spectrum("b", "rainbow", "ramp", minimum=0, maximum=10)
stored.rows = []
cmd.iterate("ramp", "stored.rows.append((b, color))")
with open("colorbar/pymol_rainbow_0-10.csv", "w") as f:
    f.write("depth,r,g,b\n")
    for b, c in sorted(stored.rows):
        r, g, bl = cmd.get_color_tuple(c)
        f.write(f"{b:.4f},{r:.4f},{g:.4f},{bl:.4f}\n")
