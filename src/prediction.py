import os
import shutil
import time
import zipfile

from AtomPacker import Cage

__all__ = ["OUTPUT_FILES", "predict", "resolve_nthreads", "validate_config"]

# Files predict() writes into <basedir>/<condition>/ (plus time.csv from main.py)
OUTPUT_FILES = (
    "cavity.pdb",
    "openings.pdb",
    "cluster.pdb",
    "optimization.csv",
    "optimization.zip",
    "properties.csv",
    "time.csv",
)

# Allowed keys per configuration section. Unknown keys raise ValueError so
# misplaced parameters (e.g. clashing_tolerance under packing.optimization)
# fail loudly instead of silently falling back to defaults.
_ALLOWED_KEYS: dict[str, set[str]] = {
    "<root>": {"filename", "cavity_detection", "packing", "nthreads"},
    "cavity_detection": {
        "step",
        "probe_in",
        "probe_out",
        "removal_distance",
        "volume_cutoff",
    },
    "packing": {"atom", "lattice", "a", "b", "c", "clashing_tolerance", "optimization"},
    "packing.optimization": {"angles", "translations", "optsave"},
}


def _check_keys(section: str, values: dict, condition: str) -> None:
    unknown = set(values) - _ALLOWED_KEYS[section]
    if unknown:
        msg = (
            f"Condition '{condition}': unknown key(s) {sorted(unknown)} in '{section}'. "
            f"Allowed: {sorted(_ALLOWED_KEYS[section])}."
        )
        raise ValueError(msg)


def validate_config(condition: str, config: dict) -> None:
    """Raise ValueError if any section of a condition has unknown keys."""
    _check_keys("<root>", config, condition)
    _check_keys("cavity_detection", config["cavity_detection"], condition)
    _check_keys("packing", config["packing"], condition)
    _check_keys("packing.optimization", config["packing"].get("optimization", {}), condition)


def resolve_nthreads(config: dict, nthreads: int | None = None) -> int:
    """Thread count: config 'nthreads' > nthreads argument > $SLURM_CPUS_PER_TASK > all CPUs."""
    if "nthreads" in config:
        return int(config["nthreads"])
    if nthreads is not None:
        return nthreads
    return int(os.environ.get("SLURM_CPUS_PER_TASK", str(os.cpu_count() or 1)))


def predict(
    condition: str,
    config: dict,
    basedir: str = "results",
    verbose: bool = False,
    nthreads: int | None = None,
) -> tuple[Cage, dict[str, float]]:
    """Run the packing simulation for a given configuration.

    Parameters
    ----------
    condition : str
        The name of the condition to perform analysis.
    config : dict
        The analysis configuration.
    basedir : str, optional
        The base directory to save results, by default "results".
    verbose : bool, optional
        Whether to print detailed information, by default False.
    nthreads : int | None, optional
        Number of threads; see resolve_nthreads() for the precedence.

    Returns
    -------
    tuple[Cage, dict[str, float]]
        The Cage object after packing simulation and the wall-clock time (s)
        of each stage: load, cavity_detection, openings, packing.
    """
    validate_config(condition, config)
    print(f"Running prediction: {condition}")
    timings: dict[str, float] = {}

    # Create results directory
    os.makedirs(f"{basedir}/{condition}", exist_ok=True)

    # Get nthreads
    nthreads = resolve_nthreads(config, nthreads)

    # Load supramolecular cage structure
    t0 = time.perf_counter()
    cage = Cage()
    cage.load(config["filename"])
    timings["load"] = time.perf_counter() - t0

    # Detect cavities
    t0 = time.perf_counter()
    cage.detect_cavity(
        step=config["cavity_detection"]["step"],
        probe_in=config["cavity_detection"]["probe_in"],
        probe_out=config["cavity_detection"]["probe_out"],
        removal_distance=config["cavity_detection"]["removal_distance"],
        volume_cutoff=config["cavity_detection"]["volume_cutoff"],
        nthreads=nthreads,
        verbose=verbose,
    )
    timings["cavity_detection"] = time.perf_counter() - t0

    # Save cavity grid to file
    cage.cavity.save(os.path.join(f"{basedir}/{condition}", "cavity.pdb"))

    # Show cavity volume
    if verbose:
        print(f"> Cavity volume: {cage.cavity.volume} A^3")

    # Estimate cavity openings and calculate properties
    t0 = time.perf_counter()
    cage.cavity.detect_openings(openings_cutoff=10, nthreads=nthreads, verbose=verbose)
    timings["openings"] = time.perf_counter() - t0

    # Save the openings grid to a file
    cage.cavity.openings.save(os.path.join(f"{basedir}/{condition}", "openings.pdb"))

    # Show openings information
    if verbose:
        print(f"> Cavity openings detected: {cage.cavity.openings.nopenings}")
        print(f"> Cavity openings area: {cage.cavity.openings.areas} A^2")
        print(f"> Cavity openings diameter: {cage.cavity.openings.diameters} A")

    # Pack nanocluster inside the cavity
    optimization = config["packing"].get("optimization", {})
    t0 = time.perf_counter()
    cage.pack(
        atom_type=config["packing"]["atom"],
        lattice_type=config["packing"]["lattice"],
        a=config["packing"].get("a", None),
        b=config["packing"].get("b", None),
        c=config["packing"].get("c", None),
        clashing_tolerance=config["packing"].get("clashing_tolerance", 0.0),
        angles=optimization.get("angles", [0.0]),
        translations=optimization.get("translations", [0.0]),
        optsave=optimization.get("optsave", False),
        optdir=f"{basedir}/{condition}/optimization",
        nthreads=nthreads,
        verbose=verbose,
    )
    timings["packing"] = time.perf_counter() - t0

    # If exists, compress optimization folder to save space
    opt_dir = os.path.join(basedir, condition, "optimization")
    if os.path.exists(opt_dir):
        # Zip optimization folder and remove it to save space
        zip_path = os.path.join(basedir, condition, "optimization.zip")

        # Create zip file safely
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(opt_dir):
                for filename in files:
                    filepath = os.path.join(root, filename)
                    # Store relative paths inside the zip
                    arcname = os.path.relpath(filepath, os.path.dirname(opt_dir))
                    zipf.write(filepath, arcname)

        # Remove directory safely
        shutil.rmtree(f"{basedir}/{condition}/optimization")

    if cage.cluster is not None:
        # Save the packed cluster to a file
        cage.cluster.save(os.path.join(f"{basedir}/{condition}", "cluster.pdb"))

        # Save optimization details
        cage.cluster.log.to_csv(os.path.join(f"{basedir}/{condition}", "optimization.csv"))

        # Save summary
        cage.cluster.summary.to_csv(os.path.join(f"{basedir}/{condition}", "properties.csv"))

        # Show cluster summary
        if verbose:
            print(cage.cluster.summary)

    return cage, timings
