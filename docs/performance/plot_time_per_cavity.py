import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# --------------------------------------------------
# Load data
# --------------------------------------------------

df = pd.read_csv("experiments_performance.csv")

# Rename columns
df = df.rename(columns={
    "no opt(s)": "no_opt",
    "opt(s)": "opt"
})

# --------------------------------------------------
# Rename condition labels
# --------------------------------------------------

condition_labels = {
    "PCC-2a-Co-fcc": r"Co$\subset$PCC-2a (fcc)",
    "PCC-2a-Co-hcp": r"Co$\subset$PCC-2a (hcp)",
    "CIAC-121-Pt-fcc": r"Pt$\subset$CIAC-121 (fcc)",
    "CIAC-121-Pt-hcp": r"Pt$\subset$CIAC-121 (hcp)",
    "MTC1-Pd-fcc": r"Pd$\subset$MTC1 (fcc)",
    "Cu-MOC-Pt-fcc": r"Pt$\subset$Cu-MOC (fcc)",
    "Cu-MOC-Ru-hcp": r"Ru$\subset$Cu-MOC (hcp)",
    "PIC-1-Au-fcc": r"Au$\subset$PCC-1 (fcc)",
    "PIC-2-Au-fcc": r"Au$\subset$PCC-2 (fcc)",
    "PIC-3-Au-fcc": r"Au$\subset$PCC-3 (fcc)",
    "PIC-T-Pd-fcc": r"Pd$\subset$PCC-T (fcc)",
    "OB4r-Ag-fcc": r"Ag$\subset$OB4R (fcc)",
    "Phos-cage-Pd-fcc": r"Pd$\subset$Phos-cage (fcc)",
}

df["Condition_label"] = df["Condition"].map(condition_labels)

# --------------------------------------------------
# Optimization normalization
# --------------------------------------------------

n_optimization_steps = 42875
df["opt_per_step"] = df["opt"] / n_optimization_steps

# --------------------------------------------------
# Scatter plot — Runtime vs cavity volume
# --------------------------------------------------

fig, ax = plt.subplots(figsize=(12, 6))

# --------------------------------------------------
# Color palette
# --------------------------------------------------

colors = plt.get_cmap("tab20").colors

# --------------------------------------------------
# Scatter points
# --------------------------------------------------

for i, (_, row) in enumerate(df.iterrows()):

    ax.scatter(
        row["cavity_volume"],
        row["no_opt"],
        s=110,
        color=colors[i % len(colors)],
        edgecolor="black",
        linewidth=1.0,
        alpha=0.9,
        label=row["Condition_label"],
        zorder=3
    )

# --------------------------------------------------
# Linear regression
# --------------------------------------------------

coef = np.polyfit(
    df["cavity_volume"],
    df["no_opt"],
    1
)

poly1d_fn = np.poly1d(coef)

x_fit = np.linspace(
    df["cavity_volume"].min(),
    df["cavity_volume"].max(),
    200
)

ax.plot(
    x_fit,
    poly1d_fn(x_fit),
    color="black",
    linestyle="--",
    linewidth=1.5,
    zorder=2
)

# --------------------------------------------------
# Pearson correlation
# --------------------------------------------------

corr = np.corrcoef(
    df["cavity_volume"],
    df["no_opt"]
)[0, 1]

ax.text(
    0.05,
    0.95,
    rf"$r = {corr:.2f}$",
    transform=ax.transAxes,
    ha="left",
    va="top",
    fontsize=12,
    bbox=dict(
        facecolor="white",
        edgecolor="black",
        boxstyle="round,pad=0.3",
        alpha=0.9
    )
)

# --------------------------------------------------
# Labels
# --------------------------------------------------

ax.set_xlabel(r"Cavity Volume (Å$^3$)")
ax.set_ylabel("Execution Time (s)")

# --------------------------------------------------
# Grid and style
# --------------------------------------------------

ax.grid(
    linestyle="-",
    linewidth=0.7,
    alpha=0.4
)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# --------------------------------------------------
# Legend
# --------------------------------------------------

ax.legend(
    # bbox_to_anchor=(1.02, 1),
    # loc="upper left",
    # frameon=False,
    # fontsize=9
)

plt.tight_layout()

plt.savefig(
    "runtime_vs_volume.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()
