import os
import sys
import time

from src import (
    OUTPUT_FILES,
    cli,
    collect_performance,
    predict,
    resolve_nthreads,
    summarize,
    validate_config,
)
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

    def is_done(condition: str) -> bool:
        return os.path.exists(os.path.join(args.basedir, condition, "properties.csv"))

    # Handle dry run
    if args.dry_run:
        print("Dry run selected. Configuration is valid. The following conditions would be run:")
        for condition in selected_conditions:
            nthreads = resolve_nthreads(args.config[condition], args.nthreads)
            skip = " (skip: properties.csv exists)" if args.resume and is_done(condition) else ""
            print(f"> {condition} [{nthreads} threads]{skip}")
        sys.exit(0)

    os.makedirs(args.basedir, exist_ok=True)

    # Run simulations
    for condition in selected_conditions:
        if args.resume and is_done(condition):
            print(f"Skipping {condition}: properties.csv already exists (--resume).")
            continue
        # Fresh run: remove this condition's previous outputs so none go stale
        for name in OUTPUT_FILES:
            path = os.path.join(args.basedir, condition, name)
            if os.path.isfile(path):
                os.remove(path)
        nthreads = resolve_nthreads(args.config[condition], args.nthreads)
        start_time = time.perf_counter()
        _, stages = predict(condition, args.config[condition], args.basedir, args.verbose, nthreads)
        total = time.perf_counter() - start_time
        write_time(
            os.path.join(args.basedir, condition, "time.csv"),
            condition,
            total,
            stages,
            nthreads,
        )

    # Rebuild performance.csv and summary.csv from all condition folders
    collect_performance(args.basedir)
    summarize(args.basedir)
