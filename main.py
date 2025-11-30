import os
import time

from src import cli, predict, summarize

if __name__ == "__main__":
    # Parse command-line arguments
    args = cli()
    conditions = list(args.config.keys())

    # Select conditions to run
    selected_conditions = conditions if args.index == -1 else [conditions[args.index]]

    # Handle dry run
    if args.dry_run:
        print("Dry run selected. The following conditions would be run:")
        for condition in selected_conditions:
            print(f"> {condition}")
        exit(0)

    os.makedirs(args.basedir, exist_ok=True)
    perf_file = os.path.join(args.basedir, "performance.csv")
    with open(perf_file, "w") as f:
        f.write("Condition,Time(s)\n")

    # Run simulations
    for condition in selected_conditions:
        start_time = time.perf_counter()
        predict(condition, args.config[condition], args.basedir, args.verbose)
        end_time = time.perf_counter()
        with open(perf_file, "a+") as f:
            f.write(f"{condition},{end_time - start_time:.4f}\n")

    # Summarize all results into a single file
    summarize(args.basedir)
