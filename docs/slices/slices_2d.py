"""2D depth maps of the CIAC-121 cavity on the same three planes as
slices_pymol.py. Opening points (cage.cavity.openings) are outlined in black,
showing that they coincide with the 0 A (dark blue) depth points.

Usage (from docs/slices):
    uv run --no-project --with matplotlib,numpy,pandas python slices_2d.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap, Normalize

CAGE = "CIAC-121"
STEP = 0.6
PDBS = "../predictions/pdbs"
CAGE_SLAB = 1.5  # cage atoms within +/- this distance (A) of the plane are drawn
VDW = {"C": 1.7, "H": 1.2, "O": 1.52, "N": 1.55, "S": 1.8, "P": 1.8}


def read_pdb(path):
    xyz, b, el = [], [], []
    for line in open(path):
        if line.startswith(("ATOM", "HETATM")):
            xyz.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            b.append(float(line[60:66]) if line[60:66].strip() else 0.0)
            el.append(line[76:78].strip() or line[12:16].strip()[0])
    return np.array(xyz), np.array(b), np.array(el)


cav, depth, _ = read_pdb(f"{PDBS}/{CAGE}-cavity.pdb")
opn, _, _ = read_pdb(f"{PDBS}/{CAGE}-openings.pdb")
cage, _, elem = read_pdb(f"{PDBS}/{CAGE}.pdb")
if len(cage) == 0:  # mol2-derived PDB without ATOM records
    raise SystemExit("no cage atoms read")

is_open = np.array([tuple(p) in set(map(tuple, np.round(opn, 3))) for p in np.round(cav, 3)])
zero = depth == 0
print(f"depth-0 points: {zero.sum()}, opening points: {len(opn)}, "
      f"depth-0 points that are openings: {(zero & is_open).sum()} ({100 * (zero & is_open).sum() / zero.sum():.1f}%)")

pal = pd.read_csv("../predictions/colorbar/pymol_rainbow_0-10.csv")
cmap = ListedColormap(pal[["r", "g", "b"]].to_numpy())
DMAX = depth.max()  # own colour scale: 0..max depth of this cavity
norm = Normalize(0, DMAX)  # palette sampled from PyMOL rainbow, stretched to 0..DMAX

centroid = cav.mean(axis=0)
x0 = cav.min(axis=0)
plane = x0 + np.round((centroid - x0) / STEP) * STEP
FRAMES = {"xy": (0, 1, 2), "xz": (0, 2, 1), "yz": (1, 2, 0)}  # (screen-u, screen-v, normal)

plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "stix", "font.serif": ["STIXGeneral", "DejaVu Serif"],
                     "axes.formatter.use_mathtext": True, "font.size": 9})
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7), dpi=600, constrained_layout=True)
for ax, (name, (iu, iv, k)) in zip(axes, FRAMES.items()):
    sel = np.abs(cav[:, k] - plane[k]) < STEP / 2
    c = cav[sel]
    # cage atoms near the plane
    near = np.abs(cage[:, k] - plane[k]) < CAGE_SLAB
    for p, e in zip(cage[near], elem[near]):
        ax.add_patch(plt.Circle((p[iu], p[iv]), 0.5 * VDW.get(e, 1.7), color="0.75", lw=0, zorder=1))
    # cavity points as grid cells
    for (pu, pv), d, o in zip(c[:, [iu, iv]], depth[sel], is_open[sel]):
        ax.add_patch(plt.Rectangle((pu - STEP / 2, pv - STEP / 2), STEP, STEP, facecolor=cmap(norm(d)),
                                   edgecolor="k" if o else "none", lw=0.5 if o else 0, zorder=3 if o else 2))
    pad = 3
    ax.set_xlim(c[:, iu].min() - pad, c[:, iu].max() + pad)
    ax.set_ylim(c[:, iv].min() - pad, c[:, iv].max() + pad)
    ax.set_aspect("equal")
    ax.set_xlabel(f"{'xyz'[iu]} (Å)")
    ax.set_ylabel(f"{'xyz'[iv]} (Å)")
    ax.set_title(f"{name} plane ({'xyz'[k]} = {abs(plane[k]) if abs(plane[k]) < 0.05 else plane[k]:.1f} Å)\n"
                 f"max depth {depth[sel].max():.1f} Å", fontsize=8)
    ax.tick_params(length=2, width=0.5)
    for s in ax.spines.values():
        s.set_linewidth(0.5)
cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axes, orientation="horizontal",
                  fraction=0.06, aspect=40, shrink=0.45, pad=0.02)
cb.set_label("Cavity depth (Å)")
ints = np.arange(0, np.floor(DMAX - 0.5) + 1)  # integer ticks, skipping one too close to DMAX
cb.set_ticks(np.append(ints, DMAX))
cb.set_ticklabels([f"{t:.0f}" for t in ints] + [f"{DMAX:.2f}"])
cb.outline.set_linewidth(0.5)
fig.savefig(f"png/{CAGE}-slices-2d.png", facecolor="white")
print(f"wrote png/{CAGE}-slices-2d.png")
