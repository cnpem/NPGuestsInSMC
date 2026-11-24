"""Render depth swatches (0-10 A) with candidate PyMOL colourings, using the
lighting stored in predictions.pse, to identify how Figure S4 was coloured.

Usage: pymol -cq colorbar/identify_palette.py  (run from docs/predictions)
"""
from pymol import cmd

cmd.load("predictions.pse")
cmd.disable("all")
cmd.delete("axes")

CANDIDATES = {
    "spectrum_rainbow": lambda o: cmd.spectrum("b", "rainbow", o, minimum=0, maximum=10),
    "spectrum_blue_red": lambda o: cmd.spectrum("b", "blue_red", o, minimum=0, maximum=10),
    "spectrum_blue_green": lambda o: cmd.spectrum("b", "blue_green", o, minimum=0, maximum=10),
    "ramp_depth": lambda o: cmd.color("depth", o),
}

# one row of 11 spheres with b = 0..10
for i, (name, fn) in enumerate(CANDIDATES.items()):
    obj = f"sw_{name}"
    for d in range(11):
        cmd.pseudoatom(obj, pos=[d * 3.0, -i * 3.0, 0.0], b=float(d), vdw=1.2, name=f"D{d}")
    cmd.show_as("spheres", obj)
    fn(obj)

cmd.disable("depth")
cmd.orient("sw_*")
cmd.set("ray_opaque_background", 1)
cmd.png("colorbar/swatches.png", width=1600, height=700, dpi=150, ray=1)
print("rows (top->bottom):", list(CANDIDATES))
