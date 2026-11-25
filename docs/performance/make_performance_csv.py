"""Build experiments_performance.csv (input of plot_time.py and plot_time_per_cavity.py)
from the benchmark results.

- no opt(s): median static-packing time per system (experiments/benchmark/per_condition.csv:
  5 timed repeats after 3 warm-up passes, one process, fixed thread count)
- opt(s): configurational-optimization time per system (experiments/parameters/opt/performance.csv;
  single run per system). Left empty for systems that have not finished.
- cavity_volume: cavity volume (Å³) from the same benchmark

Usage (from docs/performance/): uv run python make_performance_csv.py
"""

import os

import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
bench = pd.read_csv(os.path.join(ROOT, "experiments/benchmark/per_condition.csv"), index_col=0)
opt_file = os.path.join(ROOT, "experiments/parameters/opt/performance.csv")
opt = pd.read_csv(opt_file, index_col="Condition")["Time(s)"] if os.path.exists(opt_file) else pd.Series(dtype=float)

out = pd.DataFrame(
    {
        "Condition": bench.index,
        "no opt(s)": bench["Total(s) median"].round(4).values,
        "opt(s)": [round(opt[c], 4) if c in opt.index else None for c in bench.index],
        "cavity_volume": bench["CavityVolume(A3)"].round(0).astype(int).values,
    }
)
out.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "experiments_performance.csv"), index=False)
missing = out.loc[out["opt(s)"].isna(), "Condition"].tolist()
print(out.to_string(index=False))
if missing:
    print(f"WARNING: opt time missing for {len(missing)} systems: {missing} (Figure 4B not ready)")
