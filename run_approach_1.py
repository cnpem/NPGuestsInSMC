#! /usr/bin/env python

import os
import pyKVFinder
import pandas as pd
import math


def max_number_of_atoms(cavity_volume: float, np_atom_radius: float) -> int:
    """Calculate the maximum number of atoms that can fit in a cavity.

    Parameters
    ----------
    cavity_volume : float
        Cavity volume in cubic angstroms.
    np_atom_radius : float
        Atom radius of the nanoparticle in angstroms.

    Returns
    -------
    float
        Maximum number of atoms that can fit in the cavity.
    """
    return math.ceil(cavity_volume / (4.0 / 3.0 * math.pi * np_atom_radius**3))


def run() -> pd.DataFrame:
    # Create a dataframe to store the results
    results = pd.DataFrame()

    # Run the workflow for each nanoparticle
    for smc_file, (s, pi, po, rd, vc), np_atom_radius, basedir in [
        # NP-1: 10.1002/anie.201712372
        [
            "data/XRD/NP-1-CCDC-1552521.pdb",
            (0.6, 4.0, 12.0, 1.8, 200.0),
            1.26,
            "results/approach-1/NP-1",
        ],
        # NP-2: 10.1021/jacs.6b11218
        [
            "data/XRD/NP-2-CCDC-1511483.pdb",
            (0.6, 3.3, 12.0, 1.8, 200.0),
            1.36,
            "results/approach-1/NP-2",
        ],
        # NP-3: 10.1039.c8cc10078k
        [
            "data/XRD/NP-3-CCDC-1515347.pdb",
            (0.6, 1.4, 12.0, 1.2, 5.0),
            1.45,
            "results/approach-1/NP-3",
        ],
        # NP-4: 10.1002/anie.201908703
        [
            "data/XRD/NP-4-CCDC-1935950.pdb",
            (0.6, 1.4, 12.0, 2.4, 200.0),
            1.39,
            "results/approach-1/NP-4",
        ],
        # NP-5: 10.1021/acs.inorgchem.8b03015
        [
            "data/XRD/NP-5-CCDC-1883649.pdb",
            (0.6, 1.4, 12.0, 1.8, 200.0),
            1.39,
            "results/approach-1/NP-5",
        ],
        # NP-5-dimer: 10.1021/acs.inorgchem.8b03015
        [
            "data/XRD/NP-5_2-CCDC-1883649.pdb",
            (0.6, 1.4, 12.0, 2.4, 200.0),
            1.39,
            "results/approach-1/NP-5_2/",
        ],
        # NP-6: 10.1021/acsami.0c16765
        [
            "data/XRD/NP-6_10-CCDC-1990895.pdb",
            (0.6, 2.3, 12.0, 2.4, 200.0),
            1.39,
            "results/approach-1/NP-6_10",
        ],
    ]:
        # Cavity detection in the nanoparticle formation region in supramolecular cage
        detection = pyKVFinder.run_workflow(
            smc_file,
            step=s,
            probe_in=pi,
            probe_out=po,
            removal_distance=rd,
            volume_cutoff=vc,
            include_depth=True,
        )

        # Save cavity and characterization to files
        detection.export(os.path.join(basedir, "cavity.pdb"))
        detection.write(os.path.join(basedir, "cavity.toml"))

        # Calculate ideal number of atoms that can fit in the cavity
        max_n_atoms = max_number_of_atoms(detection.volume["KAA"], np_atom_radius)
        results = pd.concat(
            [
                results,
                pd.DataFrame({"N": [max_n_atoms]}, index=[smc_file.split("/")[-1]]),
            ]
        )

    return results


if __name__ == "__main__":
    results = run()
    results.to_csv("results/approach-1/N.csv")
