"""Build Table 2 data (D_vol, RE, N, N_max, MRAE) for each strategy and check
the re-run against the results committed on a reference git revision.

Usage (from the repository root):
    uv run experiments/analyze.py [--ref main] [--strategies base clash opt optclash]

Exit status is 1 if any check fails.
"""

import argparse
import io
import json
import os
import subprocess
import sys

import pandas

ROOT = "experiments/parameters"
D_EXP = {  # experimental NP diameters (Å)
    "PCC-2a-Co-fcc": 25.0,
    "PCC-2a-Co-hcp": 25.0,
    "CIAC-121-Pt-fcc": 14.0,
    "CIAC-121-Pt-hcp": 14.0,
    "MTC1-Pd-fcc": 19.0,
    "Cu-MOC-Pt-fcc": 11.1,
    "Cu-MOC-Ru-hcp": 11.4,
    "PIC-1-Au-fcc": 19.8,
    "PIC-2-Au-fcc": 25.5,
    "PIC-3-Au-fcc": 33.1,
    "PIC-T-Pd-fcc": 20.6,
    "OB4r-Ag-fcc": 14.4,
    "Phos-cage-Pd-fcc": 8.5,
}
KEYS = ["Number of Atoms", "Diameter (volume)", "Diameter (shape)", "Diameter (maximum)"]


def conditions(strategy: str) -> list[str]:
    with open(os.path.join(ROOT, strategy, "config.json")) as f:
        return list(json.load(f))


def load_current(strategy: str) -> dict[str, dict | None]:
    """properties.csv of each condition (None when no cluster was packed)."""
    out: dict[str, dict | None] = {}
    for cond in conditions(strategy):
        path = os.path.join(ROOT, strategy, cond, "properties.csv")
        out[cond] = pandas.read_csv(path, index_col=0).iloc[:, 0].to_dict() if os.path.exists(path) else None
    return out


def load_reference(strategy: str, ref: str) -> dict[str, dict]:
    """Committed summary.csv at git revision `ref`, keyed by condition."""
    text = subprocess.run(  # noqa: S603
        ["git", "show", f"{ref}:{ROOT}/{strategy}/summary.csv"],  # noqa: S607
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    summary = pandas.read_csv(io.StringIO(text), index_col=0)
    out = {}
    for col in summary.columns:
        cond = next(c for c in D_EXP if col.startswith(c + "-"))
        out[cond] = summary[col].to_dict()
    return out


def table(strategy: str, props: dict[str, dict | None]) -> pandas.DataFrame:
    rows = []
    for cond, p in props.items():
        d = float(p["Diameter (volume)"]) if p else 0.0
        rows.append(
            {
                "System": cond,
                "D_exp": D_EXP[cond],
                "D_vol": d,
                "RE(%)": (d - D_EXP[cond]) / D_EXP[cond] * 100,
                "N": int(p["Number of Atoms"]) if p else 0,
                "N_max": int(p["Maximum Number of Atoms"]) if p else None,
                "Strategy": strategy,
            }
        )
    return pandas.DataFrame(rows)


def mrae(df: pandas.DataFrame) -> float:
    return float(df["RE(%)"].abs().mean())


def main() -> int:  # noqa: C901
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="main")
    ap.add_argument("--strategies", nargs="+", default=["base", "clash", "opt", "optclash"])
    ap.add_argument("--out", default="experiments/table2.csv")
    args = ap.parse_args()

    failures: list[str] = []
    current = {s: load_current(s) for s in args.strategies}

    # 1. Completeness: every condition must have time.csv (properties.csv may be absent if no cluster fits)
    for s in args.strategies:
        missing = [c for c in conditions(s) if not os.path.exists(os.path.join(ROOT, s, c, "time.csv"))]
        if missing:
            failures.append(f"{s}: not finished: {missing}")

    # 2. base/opt must reproduce committed N and diameters
    for s in [s for s in ("base", "opt") if s in current]:
        ref = load_reference(s, args.ref)
        for cond, p in current[s].items():
            r = ref.get(cond)
            if (p is None) != (r is None):
                failures.append(f"{s}/{cond}: cluster present now={p is not None}, ref={r is not None}")
                continue
            if p is None:
                continue
            for k in KEYS:
                a, b = float(p[k]), float(r[k])
                if abs(a - b) > 1e-6 * max(1.0, abs(b)):
                    failures.append(f"{s}/{cond}: {k} now={a} ref={b}")

    # 3. clash/optclash must differ from base/opt
    for tol, plain in (("clash", "base"), ("optclash", "opt")):
        if tol in current and plain in current:
            same = all(
                (current[tol][c] is None and current[plain][c] is None)
                or (
                    current[tol][c] is not None
                    and current[plain][c] is not None
                    and all(float(current[tol][c][k]) == float(current[plain][c][k]) for k in KEYS)
                )
                for c in current[tol]
            )
            if same:
                failures.append(f"{tol} is identical to {plain}: clashing_tolerance had no effect")

    # 4. Table 2 data and MRAE
    tables = {s: table(s, current[s]) for s in args.strategies}
    for s, df in tables.items():
        print(f"{s:9s} MRAE = {mrae(df):.2f}%")
    if "clash" in tables and abs(mrae(tables["clash"]) - 32.8) > 0.5:
        failures.append(f"clash MRAE = {mrae(tables['clash']):.2f}%, expected ≈ 32.8%")
    pandas.concat(tables.values()).to_csv(args.out, index=False)
    print(f"Wrote {args.out}")

    for f in failures:
        print(f"CHECK FAILED: {f}")
    if not failures:
        print("All checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
