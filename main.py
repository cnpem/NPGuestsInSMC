import os
import sys
import time

from src import cli, collect_performance, predict, summarize, validate_config
from src.parser import write_time

if __name__ == "__main__":
    # Parse command-line arguments
    args = cli()
    conditions = list(args.config.keys())

    # Select conditions to run
    selected_conditions = conditions if args.index == -1 else [conditions[args.index]]

    # Validate every selected condition up front (unknown keys raise ValueError)
    for condition in selected_conditions:
        validate_config(condition, args.config[condition])

    # Handle dry run
    if args.dry_run:
        print("Dry run selected. Configuration is valid. The following conditions would be run:")
        for condition in selected_conditions:
            done = os.path.exists(os.path.join(args.basedir, condition, "properties.csv"))
            print(f"> {condition}{' (skip: properties.csv exists)' if done else ''}")
        sys.exit(0)

    os.makedirs(args.basedir, exist_ok=True)

    # Run simulations
    for condition in selected_conditions:
        # Resume support: skip conditions that already completed
        if os.path.exists(os.path.join(args.basedir, condition, "properties.csv")):
            print(f"Skipping {condition}: properties.csv already exists.")
            continue
        start_time = time.perf_counter()
        _, stages = predict(condition, args.config[condition], args.basedir, args.verbose)
        total = time.perf_counter() - start_time
        nthreads = args.config[condition].get(
            "nthreads", int(os.environ.get("SLURM_CPUS_PER_TASK", str(os.cpu_count() or 1)))
        )
        write_time(os.path.join(args.basedir, condition, "time.csv"), condition, total, stages, nthreads)

    # Rebuild performance.csv and summary.csv from all condition folders
    collect_performance(args.basedir)
    summarize(args.basedir)
