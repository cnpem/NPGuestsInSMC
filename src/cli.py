import argparse

from .utils import load_config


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
        - verbose (bool): Whether to print detailed information.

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
    """
    parser = argparse.ArgumentParser(
        description="Pack nanoparticles into a given supramolecular cage in config.json."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all configurations in config.json.",
        default=False,
    )
    parser.add_argument(
        "--config",
        type=load_config,
        help="Path to the configuration file (default: config.json).",
        default=load_config("config.json"),
    )
    parser.add_argument(
        "--index",
        type=int,
        help=("Index of the config.json entry to run, starting from 0."),
        default=-1,
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Perform a dry run without executing the packing simulations.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print detailed information about the selected configuration.",
    )

    # Parse arguments
    args = parser.parse_args()

    # Check index validity
    if args.all:
        if args.index > 0:
            raise ValueError("Cannot use --all and --index together.")
    else:
        if args.index < 0 or len(args.config) <= args.index:
            raise IndexError(
                f"Index {args.index} is out of range is out of range (0-{len(args.config.keys())-1})."
            )

    return args
