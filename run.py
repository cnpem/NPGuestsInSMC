import os
import pandas

from AtomPacker import Cage

# Create directories to store the results
if not os.path.exists("results"):
    os.makedirs("results")

RUNCONFIG = [
    # Co: FCC a: 3.5445 Å  # Ok
    ["data/PCC-2a.mol2", "Co", "fcc", 3.5445, None, None, (0.6, 4, 12, 1.8, 200)],
    # Co: HCP a: 2.5071 Å, c: 4.0694 Å  # Ok
    ["data/PCC-2a.mol2", "Co", "hcp", 2.5071, None, 4.0694, (0.6, 4, 12, 1.8, 200)],
    # Pt: FCC a: 3.9233 Å  # Ok
    ["data/CIAC-121.mol2", "Pt", "fcc", 3.9233, None, None, (0.6, 3.3, 12, 1.8, 200)],
    # Pd: FCC a: 3.8901 Å  # Ok
    ["data/MTC1.mol2", "Pd", "fcc", 3.8901, None, None, (0.6, 1.4, 12, 2.4, 200)],
    # Pt: FCC a: 3.9233 Å  # Ok
    ["data/Cu-MOC.mol2", "Pt", "fcc", 3.9233, None, None, (0.6, 1.4, 12, 3.6, 200)],
    # Ru: HCP a: 2.7053 Å, c: 4.2814 Å  # Ok
    ["data/Cu-MOC.mol2", "Ru", "hcp", 2.7053, None, 4.2814, (0.6, 1.4, 12, 3.6, 200)],
    # Pd: FCC a: 3.8901 Å  # Ok
    ["data/PIC-T.xyz", "Pd", "fcc", 3.8901, None, None, (0.6, 1.4, 12, 1.2, 200)],
    # Ag: FCC a: 4.0861 Å  # Ok | probe_out can be 50
    ["data/OB4r.xyz", "Ag", "fcc", 4.0861, None, None, (0.6, 1.4, 12, 2.4, 200)],
    # Pd: FCC a: 3.8901 Å   # Ok
    ["data/Phos-cage.mol2", "Pd", "fcc", 3.8901, None, None, (0.6, 1.4, 12, 1.8, 5)],
    # Au: FCC a: 4.0784 Å  # Ok
    ["data/PIC-1.xyz", "Au", "fcc", 4.0784, None, None, (0.6, 1.4, 12, 1.2, 200)],
    # Au: FCC a: 4.0784 Å  # Ok
    ["data/PIC-2.xyz", "Au", "fcc", 4.0784, None, None, (0.6, 4, 18, 1.8, 200)],
    # Au: FCC a: 4.0784 Å (new cage)
    ["data/PIC-3.xyz", "Au", "fcc", 4.0784, None, None, (0.6, 4, 30, 1.8, 200)],
]

# Create a DataFrame to store the results
summary = pandas.DataFrame()

# Create a list to store the experiment conditions
conditions = []

# Run AtomPacker for the following supramolecular cages
for (
    smc_file,  # Supramolecular cage filename
    atom_type,  # Atom type
    lattice_type,  # fcc, bcc, sc, hcp
    a,  # Lattice constant a
    b,  # Lattice constant b
    c,  # Lattice constant c
    (s, pi, po, rd, vc),  # Cavity detection parameters
) in RUNCONFIG:
    # Get cage name and
    cage_name = os.path.basename(smc_file).split('.')[0]

    # Create basedir to store the results
    if not os.path.exists(os.path.join("results", cage_name)):
        os.makedirs(os.path.join("results", cage_name))

    # Print running message
    print(f"Running {cage_name} with {atom_type} for {lattice_type} lattice ...")

    # Step 0: Create a Cage object
    cage = Cage()

    # Step 1: Load cage
    cage.load(smc_file)

    # Step 2: Detect cavities
    cage.detect_cavity(
        step=s,
        probe_in=pi,
        probe_out=po,
        removal_distance=rd,
        volume_cutoff=vc,
    )

    # Step 3: Pack atoms
    cage.pack(
        atom_type=atom_type,
        lattice_type=lattice_type,
        a=a,
        b=b,
        c=c,
        clashing_tolerance=0.0,
        optimize=True,
    )

    # Save experiment conditions
    exp = f"{atom_type}({lattice_type}-{cage.cluster.lattice_constants})@{cage_name}".strip(" ")
    conditions.append(exp)

    # Step 4: Save cavity and packed atoms
    cage.cavity.save(f"results/{cage_name}/cavity.pdb")
    cage.cluster.save(
        os.path.join(
            "results", 
            cage_name, 
            f"{exp}.pdb"
        )
    )

    # Step 5: Save summary
    summary = pandas.concat([summary, cage.cluster.summary], axis=1)

# Change column names to reflect the experiment conditions
summary.columns = conditions

# Save summary to file
summary.to_csv("results/summary.csv")
