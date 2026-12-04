"""Static-packing (base) timing benchmark with warm-up.

All runs happen in one process: W warm-up passes over every condition
(discarded), then N timed repeats. Each pass writes to a fresh temporary directory, so the
committed results are never touched and nothing is skipped.

Usage (from the repository root, inside a Slurm allocation):
    uv run experiments/benchmark.py [--warmups 3] [--repeats 5] [--outdir experiments/benchmark]

One warm-up pass is not enough: joblib/loky worker start-up adds ~4.4 s to
each pack() call for the first ~3 min of the process.
"""

import argparse
import contextlib
import io
import os
import sys
import tempfile
import time

import numpy
import pandas

sys.path.insert(0, os.getcwd())
from src import load_config, predict, resolve_nthreads
from src.parser import STAGES, environment_info

CONFIG = "experiments/parameters/base/config.json"


def cage_of(condition: str) -> str:
    """Cage name: condition minus the '-<atom>-<lattice>' suffix."""
    return condition.rsplit("-", 2)[0]


def run_pass(config: dict, label: str, nthreads: int) -> list[dict]:
    rows = []
    with tempfile.TemporaryDirectory(prefix=f"bench-{label}-") as tmp:
        for condition, cfg in config.items():
            t0 = time.perf_counter()
            with contextlib.redirect_stdout(io.StringIO()):
                cage, stages = predict(condition, cfg, tmp, verbose=False, nthreads=nthreads)
            total = time.perf_counter() - t0
            rows.append(
                {
                    "Pass": label,
                    "Condition": condition,
                    "Total(s)": total,
                    **{f"{s}(s)": stages[s] for s in STAGES},
                    "CavityVolume(A3)": float(cage.cavity.volume),
                }
            )
            print(f"[{label}] {condition}: {total:.3f} s", flush=True)
    return rows


def iqr(x: pandas.Series) -> float:
    return float(x.quantile(0.75) - x.quantile(0.25))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--warmups", type=int, default=3)
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--outdir", default="experiments/benchmark")
    ap.add_argument("--nthreads", type=int, default=None, help="Default: $SLURM_CPUS_PER_TASK, else all CPUs.")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    config = load_config(CONFIG)
    nthreads = resolve_nthreads({}, args.nthreads)
    env = environment_info(nthreads)
    print(env, flush=True)

    rows = []
    for w in range(1, args.warmups + 1):
        rows += run_pass(config, f"warmup{w}", nthreads)
    for r in range(1, args.repeats + 1):
        rows += run_pass(config, f"rep{r}", nthreads)
    raw = pandas.DataFrame(rows)
    for k, v in env.items():
        raw[k] = v
    raw.to_csv(os.path.join(args.outdir, "raw.csv"), index=False)

    timed = raw[~raw["Pass"].str.startswith("warmup")]
    cols = ["Total(s)"] + [f"{s}(s)" for s in STAGES]
    stats = timed.groupby("Condition", sort=False)[cols].agg(["median", iqr])
    stats.columns = [f"{c} {m}" for c, m in stats.columns]
    stats["CavityVolume(A3)"] = timed.groupby("Condition", sort=False)["CavityVolume(A3)"].first()
    warm = raw[raw["Pass"] == "warmup1"].set_index("Condition")["Total(s)"]  # noqa: S105
    stats["Cold Total(s)"] = warm
    stats.to_csv(os.path.join(args.outdir, "per_condition.csv"))

    # Sum over the 13 conditions per pass -> median/IQR of a full static run
    per_pass = timed.groupby("Pass")[cols].sum()
    overall = pandas.DataFrame({"median": per_pass.median(), "iqr": per_pass.apply(iqr)})
    overall.loc["Mean per condition (median of pass means)", "median"] = float(
        timed.groupby("Pass")["Total(s)"].mean().median()
    )
    overall.to_csv(os.path.join(args.outdir, "overall.csv"))

    # Correlation with cavity volume over unique cages (fcc/hcp twins averaged)
    s = stats.reset_index()
    s["Cage"] = s["Condition"].map(cage_of)
    cages = s.groupby("Cage").agg(time=("Total(s) median", "mean"), volume=("CavityVolume(A3)", "first"))
    r = float(numpy.corrcoef(cages["volume"], cages["time"])[0, 1])
    rho = float(cages["volume"].rank().corr(cages["time"].rank()))
    cages.to_csv(os.path.join(args.outdir, "per_cage.csv"))
    # Per system (all 13 points, as plotted in Figure S7)
    vol, tmed = stats["CavityVolume(A3)"], stats["Total(s) median"]
    r13 = float(numpy.corrcoef(vol, tmed)[0, 1])
    rho13 = float(vol.rank().corr(tmed.rank()))
    with open(os.path.join(args.outdir, "correlation.txt"), "w") as f:
        f.write(f"Per system: n = {len(stats)}\nPearson r = {r13:.4f}\nSpearman rho = {rho13:.4f}\n\n")
        f.write(f"Per cage (fcc/hcp twins averaged): n = {len(cages)}\nPearson r = {r:.4f}\nSpearman rho = {rho:.4f}\n")
    print(stats.round(3).to_string())
    print(overall.round(3).to_string())
    print(f"per system n={len(stats)} Pearson r={r13:.3f} Spearman rho={rho13:.3f}")
    print(f"per cage n={len(cages)} Pearson r={r:.3f} Spearman rho={rho:.3f}")


if __name__ == "__main__":
    main()
