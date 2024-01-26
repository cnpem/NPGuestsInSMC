import os
import warnings

import pandas as pd
import numpy as np
from AtomPacker import AtomPacker, CavityDetector, PackmolStructure

warnings.filterwarnings("ignore")

# Atom radii (empirical) [1]
# Au: 1.35 Å
# Pd: 1.40 Å
# Co: 1.35 Å
# Pt: 1.35 Å
# Ag: 1.60 Å

# Covalent radii [2]
# Au: 1.36 Å
# Pd: 1.39 Å
# Co: 1.26 Å (low spin); 1.50 Å (high spin)
# Pt: 1.36 Å
# Ag: 1.45 Å

# [1] J.C. Slater, J. Chem. Phys. 1964, 39, 3199. https://winter.group.shef.ac.uk/webelements/periodicity/atom_radius_emp/
# [2] Beatriz Cordero, Verónica Gómez, Ana E. Platero-Prats, Marc Revés, Jorge Echeverría, Eduard Cremades, Flavia Barragán and Santiago Alvarez, in "Covalent radii revisited", Dalton Trans., 2008, [DOI: 10.1039/b801115j]. https://winter.group.shef.ac.uk/webelements/periodicity/covalent_rad_2008/


# CONSTANT PARAMETERS
REPLICATES = 1000

# Step 1: AtomPacker execution
if not os.path.exists("results/AtomPacker"):
    # Loop through supramolecular cages
    for (
        smc_file,
        np_file,
        number,
        instructions,
        (s, pi, po, rd, vc),
        np_atom_radius,
        basedir,
    ) in [
        # [SMC filename, NP filename, number of packed atoms, instructions, (step, probe_in, probe_out, removal_NC size, volume_cutoff), np atom radius, basedir]
        # NP-1: 10.1002/anie.201712372
        # NOTE: V=2383.56 Å^3 Nmax=284.46 atoms
        [
            "data/NP-1-CCDC-1552521.pdb",
            "data/Co.pdb",
            700,
            ["inside sphere 0. 0. 0. 14."],
            (0.6, 4.0, 12.0, 1.8, 200.0),
            1.26,
            "results/AtomPacker/NP-1",
        ],
        # NP-2: 10.1021/jacs.6b11218
        # NOTE: V=696.17 Å^3 Nmax=66.07 atoms
        [
            "data/NP-2-CCDC-1511483.pdb",
            "data/Pt.pdb",
            150,
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 3.3, 12.0, 1.8, 200.0),
            1.36,
            "results/AtomPacker/NP-2",
        ],
        # NP-3: 10.1039.c8cc10078k
        # NOTE: V=152.93 Å^3 Nmax=11.97 atoms
        [
            "data/NP-3-CCDC-1515347.pdb",
            "data/Ag.pdb",
            180,
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 1.4, 12.0, 1.2, 5.0),
            1.45,
            "results/AtomPacker/NP-3",
        ],
        # NP-4: 10.1002/anie.201908703
        # NOTE: V=212.33 Å^3 Nmax=18.87 atoms
        [
            "data/NP-4-CCDC-1935950.pdb",
            "data/Pd.pdb",
            200,
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 1.4, 12.0, 2.4, 200.0),
            1.39,
            "results/AtomPacker/NP-4",
        ],
        # NP-5: 10.1021/acs.inorgchem.8b03015
        # NOTE: V=814.75 Å^3 Nmax=72.42 atoms
        [
            "data/NP-5-CCDC-1883649.pdb",
            "data/Pd.pdb",
            180,
            ["inside sphere 0. 0. 0. 10."],
            (0.6, 1.4, 12.0, 1.8, 200.0),
            1.39,
            "results/AtomPacker/NP-5",
        ],
        # NP-5-dimer: 10.1021/acs.inorgchem.8b03015
        # NOTE: V=1422.36 Å^3 Nmax=126.43 atoms
        [
            "data/NP-5-CCDC-1883649-dimer.pdb",
            "data/Pd.pdb",
            870,
            ["inside sphere 0. 0. 0. 16."],
            (0.6, 1.4, 12.0, 2.4, 200.0),
            1.39,
            "results/AtomPacker/NP-5-dimer",
        ],
        # NP-6: 10.1021/acsami.0c16765
        # NOTE: V=543.89 Å^3 Nmax=48.34 atoms
        [
            "data/NP-6-CCDC-1990895-multimer.pdb",
            "data/Pd.pdb",
            80,
            ["inside sphere 0. 0. 0. 14."],
            (0.6, 2.3, 12.0, 2.4, 200.0),
            1.39,
            "results/AtomPacker/NP-6",
        ],
    ]:
        print(f"Running {smc_file} with {np_file}...")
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
            number=number,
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

        # Run Packing algorithm with 10 replicates
        ap.packing(replicates=REPLICATES, verbose=True)

        # Show number of packed atoms
        print(ap.summary)
else:
    print("results directory already exists, skipping packing...")

# Step 2: Summarizing AtomPacker results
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

for NP in NPs.keys():
    print(f"[==> {NP}")
    raw = pd.read_csv(f"results/AtomPacker/{NP}/PackedAtoms.csv", index_col=0)

    # Get acceptable packings
    data = raw[raw["Number of clashs"] == 0]
    print("Number of acceptable packings:", len(data))

    # Get number of atoms in Approach 2 (AtomPacker)
    NPs[NP]["N_2"]["max"] = data["Packed atoms"].max()
    NPs[NP]["N_2"]["min"] = data["Packed atoms"].min()
    NPs[NP]["N_2"]["mean"] = data["Packed atoms"].mean()
    NPs[NP]["N_2"]["std"] = data["Packed atoms"].std()

    # Get packed pdbs
    pdbs = data.index.to_list()
    distances = []

    for pdb in pdbs:
        atoms = []
        with open(f"results/AtomPacker/{NP}/{pdb}", "r") as f:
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
    data.to_csv(f"results/AtomPacker/{NP}/AcceptablePackings.csv")

    # Get maximum distance between two packed atoms within the supramolecular cage
    NPs[NP]["NC size"]["max"] = data["NC size"].max()
    NPs[NP]["NC size"]["min"] = data["NC size"].min()
    NPs[NP]["NC size"]["mean"] = data["NC size"].mean()
    NPs[NP]["NC size"]["std"] = data["NC size"].std()

# Separate dictionaries for "NC size" and "N_2"
n2_dict = {key: value["N_2"] for key, value in NPs.items()}
nc_size_dict = {key: value["NC size"] for key, value in NPs.items()}

# Save summaries to file
n2 = pd.DataFrame.from_dict(n2_dict, orient="index")
n2.to_csv(f"results/AtomPacker/N_2_summary.csv")
nc_size = pd.DataFrame.from_dict(nc_size_dict, orient="index")
nc_size.to_csv(f"results/AtomPacker/NC_size_summary.csv")
