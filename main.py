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

    # Run simulations
    for condition in selected_conditions:
        predict(condition, args.config[condition], args.basedir, args.verbose)

    # Summarize all results into a single file
    summarize()
