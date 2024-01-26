import os
import warnings
from itertools import product

import numpy as np
import pandas as pd
from ase.cluster.cubic import FaceCenteredCubic
from ase.cluster.hexagonal import HexagonalClosedPacked
from AtomPacker import AtomPacker, CavityDetector, PackmolStructure

warnings.filterwarnings("ignore")

# CONSTANT PARAMETERS
NX, NY, NZ = (12, 8, 8)

# Step 1: ASE + AtomPacker execution
if not os.path.exists("results/ASE"):
    os.makedirs("results/ASE")

    # Loop through supramolecular cages with FCC nanoclusters
    for (
        smc_file,
        np_symbol,
        surfaces,
        lc,
        (nx, ny, nz),
        instructions,
        (s, pi, po, rd, vc),
        np_atom_radius,
        basedir,
    ) in [
        # [SMC filename, NP symbol, surface, lattice constant, (nx, ny, nz), instructions, (step, probe_in, probe_out, removal_NC size, volume_cutoff), np atom radius, basedir]
        # NP-1 (FCC): 10.1002/anie.201712372
        # NOTE: V=2383.56 Å^3 Nmax=284.46 atoms
        [
            "data/NP-1-CCDC-1552521.pdb",
            "Co",
            [(1, 0, 0), (1, 1, 0), (1, 1, 1)],
            3.52,
            (10, 10, 10),
            ["inside sphere 0. 0. 0. 14."],
            (0.6, 4.0, 12.0, 1.8, 200.0),
            1.26,
            "results/ASE/NP-1/fcc",
        ],
        # NP-2 (FCC): 10.1021/jacs.6b11218
        # NOTE: V=696.17 Å^3 Nmax=66.07 atoms
        [
            "data/NP-2-CCDC-1511483.pdb",
            "Pt",
            [(1, 0, 0), (1, 1, 0), (1, 1, 1)],
            3.92,
            (10, 10, 10),
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 3.3, 12.0, 1.8, 200.0),
            1.36,
            "results/ASE/NP-2/fcc",
        ],
        # NP-3 (FCC): 10.1039.c8cc10078k
        # NOTE: V=152.93 Å^3 Nmax=11.97 atoms
        [
            "data/NP-3-CCDC-1515347.pdb",
            "Ag",
            [(1, 0, 0), (1, 1, 0), (1, 1, 1)],
            4.09,
            (7, 7, 7),
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 1.4, 12.0, 1.2, 5.0),
            1.45,
            "results/ASE/NP-3/fcc",
        ],
        # NP-4 (FCC): 10.1002/anie.201908703
        # NOTE: V=212.33 Å^3 Nmax=18.87 atoms
        [
            "data/NP-4-CCDC-1935950.pdb",
            "Pd",
            [(1, 0, 0), (1, 1, 0), (1, 1, 1)],
            3.89,
            (10, 10, 10),
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 1.4, 12.0, 2.4, 200.0),
            1.39,
            "results/ASE/NP-4/fcc",
        ],
        # NP-5 (FCC): 10.1021/acs.inorgchem.8b03015
        # NOTE: V=814.75 Å^3 Nmax=72.42 atoms
        [
            "data/NP-5-CCDC-1883649.pdb",
            "Pd",
            [(1, 0, 0), (1, 1, 0), (1, 1, 1)],
            3.89,
            (10, 10, 10),
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 1.4, 12.0, 1.8, 200.0),
            1.39,
            "results/ASE/NP-5/fcc",
        ],
        # NP-6 (FCC): 10.1021/acsami.0c16765
        # NOTE: V=543.89 Å^3 Nmax=48.34 atoms
        [
            "data/NP-6-CCDC-1990895-multimer.pdb",
            "Pd",
            [(1, 0, 0), (1, 1, 0), (1, 1, 1)],
            3.89,
            (10, 10, 10),
            ["inside sphere 0. 0. 0. 14."],
            (0.6, 2.3, 12.0, 2.4, 200.0),
            1.39,
            "results/ASE/NP-6/fcc",
        ],
    ]:
        print(f"Running {smc_file} with {np_symbol}...")

        # Create a DataFrame to store the results
        data = pd.DataFrame()

        # Loop through the nanoparticle sizes
        for l1, l2, l3 in [(1, 1, 1)] + list(
            product(range(2, nx + 1), range(2, ny + 1), range(2, nz + 1))
        ):
            # Create directory to store the results if it does not exist
            if not os.path.exists(basedir):
                os.makedirs(basedir, exist_ok=True)

            # Create nanoparticle
            nanocluster = FaceCenteredCubic(
                symbols=np_symbol,
                surfaces=surfaces,
                layers=[l1, l2, l3],
                latticeconstant=lc,
            )

            # Save nanoparticle to file
            np_file = f"{basedir}/{np_symbol}-{l1}-{l2}-{l3}.pdb"
            print(f"> {np_file}")
            nanocluster.write(np_file)

            # Load supramolecular cage into PackmolStructure object
            smc = PackmolStructure(
                smc_file,
                number=1,
                instructions=["center", "fixed 0. 0. 0. 0. 0. 0."],
            )

            # Load nanoparticle atoms into PackmolStructure object
            # NOTE: You must set an appropriate number of atoms to fill the cavity and define a sphere that contains the whole supramolecular cage
            np_atom = PackmolStructure(
                np_file,
                number=1,
                instructions=instructions,
            )

            # Create a CavityDetector with detection parameters appropriate for the supramolecular cage
            cd = CavityDetector(
                step=s,
                probe_in=pi,
                probe_out=po,
                removal_distance=rd,
                volume_cutoff=vc,
                vdw=None,
            )

            # Create the AtomPacked object
            ap = AtomPacker(
                smc,
                np_atom,
                np_atom_radius=np_atom_radius,
                cavity_detector=cd,
                basedir=basedir,
            )

            # Run Packing algorithm for 5 attempts
            attempts = 0
            while attempts < 3:
                try:
                    ap.packing(replicates=1, verbose=False)

                    # Rename packed file
                    os.system(
                        f"mv {basedir}/packed0.pdb {basedir}/packed-{l1}-{l2}-{l3}.pdb"
                    )

                    # Append summary to data
                    tmp = ap.summary
                    tmp.index = [f"packed-{l1}-{l2}-{l3}.pdb"]
                    data = pd.concat([data, tmp])

                    # Remove PackedAtoms.csv file
                    os.system(f"rm {basedir}/PackedAtoms.csv")

                    break
                except Exception:
                    attempts += 1
                    print(f"Error {attempts + 1}:", np_file)

            # Save data to file
            data.to_csv(f"{basedir}/PackedAtoms.csv")

    # Step: Summarizing AtomPacker results
    print(f"Summarizing...")

    # N_2: Number of atoms in Approach 2 (AtomPacker)
    # NC size: Maximum distance between two packed atoms within the supramolecular cage
    NPs = {
        "NP-1": {
            "N_2": {"max": 0, "min": 0, "mean": 0, "std": 0},
            "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
        },
        "NP-2": {
            "N_2": {"max": 0, "min": 0, "mean": 0, "std": 0},
            "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
        },
        "NP-3": {
            "N_2": {"max": 0, "min": 0, "mean": 0, "std": 0},
            "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
        },
        "NP-4": {
            "N_2": {"max": 0, "min": 0, "mean": 0, "std": 0},
            "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
        },
        "NP-5": {
            "N_2": {"max": 0, "min": 0, "mean": 0, "std": 0},
            "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
        },
        "NP-5-dimer": {
            "N_2": {"max": 0, "min": 0, "mean": 0, "std": 0},
            "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
        },
        "NP-6": {
            "N_2": {"max": 0, "min": 0, "mean": 0, "std": 0},
            "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
        },
    }
else:
    print("results directory already exists, skipping packing...")

# Step: Summarizing ASE + AtomPacker results
print(f"Summarizing...")

# N_3: Number of atoms in Approach 3 (ASE + AtomPacker)
# NC size: Maximum distance between two packed atoms within the supramolecular cage
NPs = {
    "NP-1": {
        "N_3": 0,
        "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
    },
    "NP-2": {
        "N_3": 0,
        "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
    },
    "NP-3": {
        "N_3": 0,
        "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
    },
    "NP-4": {
        "N_3": 0,
        "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
    },
    "NP-5": {
        "N_3": 0,
        "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
    },
    "NP-6": {
        "N_3": 0,
        "NC size": {"max": 0, "min": 0, "mean": 0, "std": 0},
    },
}

for NP in NPs.keys():
    print(f"[==> {NP}")
    if os.path.exists(f"results/ASE/{NP}/fcc/PackedAtoms.csv"):
        raw = pd.read_csv(f"results/ASE/{NP}/fcc/PackedAtoms.csv", index_col=0)

        # Get number of atoms in Approach 3 (AtomPacker)
        data = raw.loc[raw['Packed atoms'].to_list() == raw['Packed atoms'].max(), :]
        NPs[NP]["N_3"] = data["Packed atoms"].max()

        # Get packed pdbs
        pdbs = data.index.to_list()
        distances = []

        for pdb in pdbs:
            atoms = []
            with open(f"results/ASE/{NP}/fcc/{pdb}", "r") as f:
                lines = f.readlines()
                for line in lines:
                    if line.startswith("HETATM") or line.startswith("ATOM"):
                        if line[17:20].strip() == "R1":
                            x = float(line[30:38])
                            y = float(line[38:46])
                            z = float(line[46:54])
                            atoms.append([x, y, z])

            # Get maximum distance between two packed atoms within the supramolecular cage
            atoms = np.asarray(atoms)
            dist = np.linalg.norm(
                atoms[:, np.newaxis, :] - atoms[np.newaxis, :, :], axis=-1
            ).max()
            distances.append(dist)

        # Save to data
        data.loc[:, "NC size"] = distances
        data.to_csv(f"results/ASE/{NP}/fcc/AcceptablePackings.csv")

        # Get maximum distance between two packed atoms within the supramolecular cage
        NPs[NP]["NC size"]["max"] = data["NC size"].max()
        NPs[NP]["NC size"]["min"] = data["NC size"].min()
        NPs[NP]["NC size"]["mean"] = data["NC size"].mean()
        NPs[NP]["NC size"]["std"] = data["NC size"].std()

# Separate dictionaries for "NC size" and "N_3"
n3_dict = {key: value["N_3"] for key, value in NPs.items()}
nc_size_dict = {key: value["NC size"] for key, value in NPs.items()}

# Save summaries to file
n3 = pd.DataFrame.from_dict(n3_dict, orient="index")
n3.to_csv(f"results/ASE/fcc/N_3_summary.csv")
nc_size = pd.DataFrame.from_dict(nc_size_dict, orient="index")
nc_size.to_csv(f"results/ASE/fcc/NC_size_summary.csv")
