import argparse

from .parser import load_config


def cli() -> argparse.Namespace:
    """
    Command-line interface for running the packing simulations based on a
    configuration file.

    Returns
    -------
    argparse.Namespace
        Parsed command-line arguments. Attributes include:
        - all (bool): Whether to run all configurations.
        - config (dict): Loaded configuration from the specified file.
        - index (int): Index of the configuration to run.
        - dry_run (bool): Whether to perform a dry run without executing the
        packing simulations.
        - basedir (str): Base directory to save results.
        - verbose (bool): Whether to print detailed information.
        - resume (bool): Skip conditions that already have properties.csv.
        - nthreads (int | None): Number of threads (None: auto).

    Raises
    ------
    ValueError
        If both --all and --index are provided.
    IndexError
        If the provided index is out of range.

    Notes
    -----
    The configuration file should be in JSON format and contain multiple
    configurations for packing nanoparticles into supramolecular cages.
    Each configuration should specify parameters such as the filename of the
    cage structure, cavity detection settings, and packing settings.

    Example usage:
    -------------
    uv run main.py --config config.json --index 0 --verbose
    uv run main.py --config config.json --all
    uv run main.py --index 2
    uv run main.py --all --verbose
    uv run main.py --config config.json --nthreads 16 --resume
    """
    parser = argparse.ArgumentParser(description="Pack nanoparticles into a given supramolecular cage in config.json.")
    parser.add_argument("--config", required=True, type=str, help="Path to the configuration file.")
    parser.add_argument(
        "--index",
        type=int,
        default=-1,
        help="Index (0-based) of the configuration to run. Use -1 to run all configurations. Default is -1.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Perform a dry run without executing the packing simulations.",
    )
    parser.add_argument(
        "--basedir",
        type=str,
        help="Base directory to save results (default: results).",
        default="results",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Skip conditions that already have properties.csv (resume an interrupted run). "
        "Without it, each selected condition is re-run and its previous outputs are replaced.",
    )
    parser.add_argument(
        "--nthreads",
        type=int,
        default=None,
        help="Number of threads. Default: 'nthreads' in the config, else $SLURM_CPUS_PER_TASK, else all CPUs.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print detailed information about the selected configuration.",
    )

    # Parse arguments
    args = parser.parse_args()

    # Load configuration
    args._config = args.config
    args.config = load_config(args.config)

    # Check index validity
    if args.index < -1 or args.index >= len(args.config):
        parser.error(f"Index {args.index} is out of range (0-{len(args.config.keys()) - 1}).")

    if args.nthreads is not None and args.nthreads < 1:
        parser.error("--nthreads must be >= 1.")

    return args
