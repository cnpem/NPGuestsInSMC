# %%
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
# Plot style
# --------------------------------------------------

plt.rcParams.update({
    "font.size": 12,
    "axes.labelsize": 13,
    "axes.titlesize": 14,
    "xtick.labelsize": 10,
    "ytick.labelsize": 11,
    "legend.fontsize": 11,
})

# Okabe-Ito colorblind-safe palette
colors = [
    "#0072B2",  # blue
    "#E69F00",  # orange
]

# --------------------------------------------------
# Figure
# --------------------------------------------------

# Reorder dataframe by condition_labels order
condition_order = list(condition_labels.keys())
df["Condition"] = pd.Categorical(df["Condition"], categories=condition_order, ordered=True)
df = df.sort_values("Condition").reset_index(drop=True)

fig, (ax1, ax2) = plt.subplots(
    2,
    1,
    figsize=(13, 9),
    sharex=True,
    gridspec_kw={"height_ratios": [2, 1]}
)

x = np.arange(len(df))

# --------------------------------------------------
# Panel A — No optimization
# --------------------------------------------------

bars1 = ax1.bar(
    x,
    df["no_opt"],
    width=0.65,
    color=colors[0],
    edgecolor="black",
    linewidth=1.5,
    zorder=3
)

ax1.axhline(
    df["no_opt"].mean(),
    color="black",
    linestyle="-",
    linewidth=1.5,
    alpha=0.7,
    label=f"Average ({df['no_opt'].mean():.1f}s)"
)

ax1.set_ylabel("Time (s)")
ax1.yaxis.set_major_locator(plt.MultipleLocator(5))
ax1.grid(
    axis="y",
    linestyle="-",
    linewidth=0.7,
    alpha=0.4,
    zorder=0
)

ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

ax1.legend()

# --------------------------------------------------
# Panel B — Optimization per step
# --------------------------------------------------

bars2 = ax2.bar(
    x,
    df["opt_per_step"],
    width=0.65,
    color=colors[1],
    edgecolor="black",
    linewidth=1.0,
    zorder=3
)

ax2.axhline(
    df["opt_per_step"].mean(),
    color="black",
    linestyle="-",
    linewidth=1.5,
    alpha=0.7,
    label=f"Average ({df['opt_per_step'].mean():.2f}s)"
)

ax2.set_ylabel(r"$\frac{\mathrm{Time}}{\mathrm{step}} (s)$")
ax2.set_xlabel(r"uNP$\subset$Cage Systems")
ax2.grid(
    axis="y",
    linestyle="-",
    linewidth=0.7,
    alpha=0.4,
    zorder=0
)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend()

# --------------------------------------------------
# Shared x-axis formatting
# --------------------------------------------------
ax2.set_xticks(x)
ax2.set_xticklabels(
    df["Condition_label"],
    rotation=55,
    ha="right"
)

# --------------------------------------------------
# Layout
# --------------------------------------------------

plt.tight_layout()

# Save
plt.savefig(
    "performance_plot.png",
    dpi=600,
    bbox_inches="tight",
    transparent=False
)

plt.show()
# %%
