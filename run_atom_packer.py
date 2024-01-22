import os
import warnings
from AtomPacker import PackmolStructure, CavityDetector, AtomPacker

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
    # [SMC filename, NP filename, number of packed atoms, instructions, (step, probe_in, probe_out, removal_distance, volume_cutoff), np atom radius, basedir]
    # NP-1: 10.1002/anie.201712372
    # NOTE: V=2383.56 Å^3 Nmax=284.46 atoms
    [
        "data/NP-1-CCDC-1552521.pdb",
        "data/Co.pdb",
        700,
        ["inside sphere 0. 0. 0. 14."],
        (0.6, 4.0, 12.0, 1.8, 200.0),
        1.26,
        "results/NP-1",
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
        "results/NP-2",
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
        "results/NP-3",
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
        "results/NP-4",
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
        "results/NP-5",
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
        "results/NP-5-dimer",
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
        "results/NP-6",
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
        smc, np_atom, np_atom_radius=np_atom_radius, cavity_detector=cd, basedir=basedir
    )

    # Run Packing algorithm with 10 replicates
    ap.packing(replicates=REPLICATES, verbose=True)

    # Show number of packed atoms
    print(ap.summary)
