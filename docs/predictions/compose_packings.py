"""Compose Figure 3 (packings.pdf / packings-1.png) from the rendered panels without LaTeX.

Same layout as packings.tex (2 systems per row, 4 panels per system), Computer Modern fonts.
Use this where pdflatex is not available; otherwise `pdflatex packings.tex` (build.sh) gives the
same figure.

Usage (from docs/predictions/): python compose_packings.py
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CM = 1 / 2.54

ROWS = [
    ("Co$\\subset$PCC-2a (fcc)", "PCC-2a-Co-fcc", (175, 196, 228, 242)),
    ("Co$\\subset$PCC-2a (hcp)", "PCC-2a-Co-hcp", (176, 194, 230, 245)),
    ("Pt$\\subset$CIAC-121 (fcc)", "CIAC-121-Pt-fcc", (29, 35, 43, 47)),
    ("Pt$\\subset$CIAC-121 (hcp)", "CIAC-121-Pt-hcp", (31, 34, 38, 44)),
    ("Pd$\\subset$MTC1 (fcc)", "MTC1-Pd-fcc", (1, 7, 9, 14)),
    ("Pt$\\subset$Cu-MOC (fcc)", "Cu-MOC-Pt-fcc", (36, 47, 72, 75)),
    ("Ru$\\subset$Cu-MOC (hcp)", "Cu-MOC-Ru-hcp", (47, 54, 69, 85)),
    ("Au$\\subset$PCC-1 (fcc)", "PCC-1-Au-fcc", (40, 50, 50, 63)),
    ("Au$\\subset$PCC-2 (fcc)", "PCC-2-Au-fcc", (105, 122, 116, 132)),
    ("Au$\\subset$PCC-3 (fcc)", "PCC-3-Au-fcc", (263, 290, 288, 312)),
    ("Pd$\\subset$PCC-T (fcc)", "PCC-T-Pd-fcc", (56, 67, 61, 80)),
    ("Ag$\\subset$OB4$^{\\mathbf{R}}$ (fcc)", "OB4r-Ag-fcc", (46, 59, 63, 71)),
    ("Pd$\\subset$Phos-cage (fcc)", "Phos-cage-Pd-fcc", (0, 3, 2, 6)),
]
STRATEGIES = ("base", "opt", "clash", "optclash")
ANG = r"$\mathrm{\AA}$"  # cmr10 has no Å glyph; mathtext builds it from Computer Modern
LABELS = ("no opt.", "opt.", f"no opt. (0.5 {ANG})", f"opt. (0.5 {ANG})")

# geometry (cm): text width of packings.tex (US letter, 1.2 cm margins)
TEXTW = 21.59 - 2 * 1.2
PANEL = 0.118 * TEXTW
GAP = 0.002 * TEXTW
SYSW = 0.485 * TEXTW
TITLE_H, LABEL_H, ROW_GAP = 0.32, 0.22, 0.12
ROW_H = TITLE_H + PANEL + LABEL_H + ROW_GAP
CROP = 0.05  # trim of empty margin per side (smallest margin over all panels is 5.8%, PCC-3)


def main() -> None:
    mpl_ttf = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
    for name in ("cmr10.ttf", "cmb10.ttf"):  # Computer Modern, shipped with matplotlib
        font_manager.fontManager.addfont(os.path.join(mpl_ttf, name))
    plt.rcParams.update(
        {
            "font.family": "cmr10",
            "mathtext.fontset": "cm",
            "axes.unicode_minus": False,
            "axes.formatter.use_mathtext": True,
        }
    )

    nrows = 7
    height = nrows * ROW_H
    fig = plt.figure(figsize=(TEXTW * CM, height * CM))

    def box(x, y, w, h):  # cm from top-left -> figure fraction
        return [x / TEXTW, 1 - (y + h) / height, w / TEXTW, h / height]

    def system(title, prefix, counts, x0, y0):
        inner = 4 * PANEL + 3 * GAP
        xs = x0 + (SYSW - inner) / 2
        fig.text(
            (x0 + SYSW / 2) / TEXTW,
            1 - (y0 + TITLE_H * 0.55) / height,
            title,
            ha="center",
            va="center",
            family="cmb10",
            fontsize=7,
        )
        for i, (n, s) in enumerate(zip(counts, STRATEGIES, strict=True)):
            ax = fig.add_axes(box(xs + i * (PANEL + GAP), y0 + TITLE_H, PANEL, PANEL))
            im = Image.open(os.path.join(HERE, "png", f"{prefix}-{n}-{s}.png")).convert("RGBA")
            white = Image.new("RGBA", im.size, "white")
            im = Image.alpha_composite(white, im).convert("RGB")  # flatten: no halo when resampling
            w, h = im.size
            c = int(CROP * w)
            ax.imshow(im.crop((c, c, w - c, h - c)), interpolation="lanczos")
            ax.axis("off")
            fig.text(
                (xs + i * (PANEL + GAP) + PANEL / 2) / TEXTW,
                1 - (y0 + TITLE_H + PANEL + LABEL_H * 0.45) / height,
                LABELS[i],
                ha="center",
                va="center",
                fontsize=6,
            )

    for r in range(6):
        a, b = ROWS[2 * r], ROWS[2 * r + 1]
        system(*a, 0, r * ROW_H)
        system(*b, TEXTW - SYSW, r * ROW_H)
    system(*ROWS[12], (TEXTW - SYSW) / 2, 6 * ROW_H)

    fig.savefig(os.path.join(HERE, "packings.pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(os.path.join(HERE, "packings-1.png"), dpi=600, bbox_inches="tight", pad_inches=0.02)
    print("wrote packings.pdf, packings-1.png")


main()
