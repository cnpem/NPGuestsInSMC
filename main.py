import argparse
import os

import numpy
import pandas
from AtomPacker import Cage

from src.utils import load_config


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


def run(condition: str, config: dict, verbose: bool = False) -> None:
    """Run the packing simulation for a given configuration.

    Parameters
    ----------
    condition : str
        The name of the condition to perform analysis.
    config : dict
        The analysis configuration.
    verbose : bool, optional
        Whether to print detailed information, by default False.
    """
    # Create results directory
    os.makedirs(f"results/{condition}", exist_ok=True)
    if verbose:
        print(f"Running simulation: {condition}")

    # Load supramolecular cage structure
    cage = Cage()
    cage.load(config["filename"])

    # Detect cavities
    cage.detect_cavity(
        step=config["cavity_detection"]["step"],
        probe_in=config["cavity_detection"]["probe_in"],
        probe_out=config["cavity_detection"]["probe_out"],
        removal_distance=config["cavity_detection"]["removal_distance"],
        volume_cutoff=config["cavity_detection"]["volume_cutoff"],
        verbose=verbose,
    )

    # Save cavity grid to file
    cage.cavity.save(os.path.join(f"results/{condition}", "cavity.pdb"))

    # Show cavity volume
    if verbose:
        print(f"> Cavity volume: {cage.cavity.volume} A^3")

    # Estimate cavity openings and calculate properties
    cage.cavity.detect_openings(openings_cutoff=10, verbose=verbose)

    # Save the openings grid to a file
    cage.cavity.openings.save(os.path.join(f"results/{condition}", "openings.pdb"))

    # Show openings information
    if verbose:
        print(f"> Cavity openings detected: {cage.cavity.openings.nopenings}")
        print(f"> Cavity openings area: {cage.cavity.openings.areas} A^2")
        print(f"> Cavity openings diameter: {cage.cavity.openings.diameters} A")

    # Pack nanocluster inside the cavity
    cage.pack(
        atom_type=config["packing"]["atom"],
        lattice_type=config["packing"]["lattice"],
        a=config["packing"].get("a", None),
        b=config["packing"].get("b", None),
        c=config["packing"].get("c", None),
        clashing_tolerance=config["packing"].get("clashing_tolerance", 0.0),
        angles=numpy.arange(-75, 90, 25),
        translations=numpy.arange(-0.25, 0.26, 0.05),
        optsave=True,
        optdir=f"results/{condition}/optimization",
        nthreads=int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count())),
        verbose=verbose,
    )

    # Zip optimization folder and remove it to save space
    os.system(
        f"zip -r results/{condition}/optimization.zip results/{condition}/optimization"
    )
    os.system(f"rm -r results/{condition}/optimization")

    # Save the packed cluster to a file
    cage.cluster.save(os.path.join(f"results/{condition}", "cluster.pdb"))

    # Save optimization details
    cage.cluster.log.to_csv(os.path.join(f"results/{condition}", "optimization.csv"))

    # Save summary
    cage.cluster.summary.to_csv(os.path.join(f"results/{condition}", "properties.csv"))

    # Show cluster summary
    if verbose:
        print(cage.cluster.summary)


def summarize() -> None:
    """
    Summarize all simulation results into a single CSV file after running
    multiple configurations.
    """
    summary = pandas.DataFrame()
    # Run for each condition in results directory
    for condition in os.listdir("results"):
        if not os.path.isdir(os.path.join("results", condition)):
            continue

        # Get the properties file
        properties_file = os.path.join("results", condition, "properties.csv")
        # Check if run was performed and completed
        if not os.path.exists(properties_file):
            print(
                f"Warning: Properties file not found for condition '{condition}'. Skipping."
            )
            continue

        # Read properties
        properties = pandas.read_csv(properties_file, index_col=0)

        # Add condition as a prefix to the columns
        properties.columns = [f"{condition}-{col}" for col in properties.columns]

        # Append to summary DataFrame
        summary = pandas.concat([summary, properties], axis=1)

    # Save summary to file
    summary.to_csv("results/summary.csv")


if __name__ == "__main__":
    # Parse command-line arguments
    args = cli()
    conditions = list(args.config.keys())

    # Select conditions to run
    selected_conditions = conditions if args.all else [conditions[args.index]]

    # Run simulations
    for condition in selected_conditions:
        run(condition, args.config[condition], args.verbose)

    # Summarize all results into a single file
    summarize()
