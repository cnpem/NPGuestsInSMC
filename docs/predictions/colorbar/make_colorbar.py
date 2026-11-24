"""Draw the Figure S4 colour bar from the exact PyMOL palette used for the
cavity points (`spectrum b, rainbow, minimum=0, maximum=10`).

Text is typeset with LaTeX (Computer Modern) to match the panel labels.

Usage (from docs/predictions):
    pymol -cq colorbar/export_palette.py
    uv run --no-project --with matplotlib,numpy,pandas python colorbar/make_colorbar.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap, Normalize
from matplotlib.ticker import MultipleLocator

pal = pd.read_csv("colorbar/pymol_rainbow_0-10.csv")
cmap = ListedColormap(pal[["r", "g", "b"]].to_numpy(), name="pymol_rainbow")
GREY = "0.25"

plt.rcParams.update({"text.usetex": True, "font.family": "serif", "font.size": 10,
                     "axes.edgecolor": GREY, "xtick.color": GREY, "xtick.labelcolor": "black"})

fig = plt.figure(figsize=(3.6, 0.85), dpi=600)
ax = fig.add_axes([0.04, 0.52, 0.92, 0.16])
grad = np.linspace(0, 10, 1024)[None, :]
ax.imshow(grad, aspect="auto", cmap=cmap, norm=Normalize(0, 10), extent=(0, 10, 0, 1), interpolation="bicubic")
ax.set_yticks([])
ax.set_xlim(0, 10)
ax.xaxis.set_major_locator(MultipleLocator(2))
ax.xaxis.set_minor_locator(MultipleLocator(1))
ax.tick_params(axis="x", which="major", length=3.0, width=0.5, pad=2, direction="out")
ax.tick_params(axis="x", which="minor", length=1.6, width=0.4, direction="out")
for s in ax.spines.values():
    s.set_linewidth(0.4)
ax.set_xlabel(r"Cavity depth (\AA)", labelpad=3)
# end annotations above the bar
ax.text(0, 1.35, r"\textit{openings}", transform=ax.get_xaxis_transform(), ha="left", va="bottom",
        fontsize=8, color=GREY)
ax.text(10, 1.35, r"\textit{buried}", transform=ax.get_xaxis_transform(), ha="right", va="bottom",
        fontsize=8, color=GREY)
fig.savefig("png/spectrum.png", bbox_inches="tight", pad_inches=0.03, facecolor="white")
print("wrote png/spectrum.png")
