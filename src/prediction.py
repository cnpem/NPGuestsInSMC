import os
import shutil
import zipfile

from AtomPacker import Cage


def predict(condition: str, config: dict, basedir: str = "results", verbose: bool = False) -> Cage:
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

    Returns
    -------
    Cage
        The Cage object after packing simulation.
    """
    if verbose:
        print(f"Running prediction: {condition}")

    # Create results directory
    os.makedirs(f"{basedir}/{condition}", exist_ok=True)

    # Get nthreads
    nthreads = config.get("nthreads", int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count())))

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
        nthreads=nthreads,
        verbose=verbose,
    )

    # Save cavity grid to file
    cage.cavity.save(os.path.join(f"{basedir}/{condition}", "cavity.pdb"))

    # Show cavity volume
    if verbose:
        print(f"> Cavity volume: {cage.cavity.volume} A^3")

    # Estimate cavity openings and calculate properties
    cage.cavity.detect_openings(openings_cutoff=10, nthreads=nthreads, verbose=verbose)

    # Save the openings grid to a file
    cage.cavity.openings.save(os.path.join(f"{basedir}/{condition}", "openings.pdb"))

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
        angles=config["packing"]["optimization"].get("angles", [0.0]),
        translations=config["packing"]["optimization"].get("translations", [0.0]),
        optsave=config["packing"]["optimization"].get("optsave", False),
        optdir=f"{basedir}/{condition}/optimization",
        nthreads=nthreads,
        verbose=verbose,
    )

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

    return cage
