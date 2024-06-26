import os
import pandas

from AtomPacker import Cage

# Create directories to store the results
if not os.path.exists("results"):
    os.makedirs("results")

# Run AtomPacker for the following supramolecular cages
for (
    smc_file,  # Supramolecular cage filename
    atom_type,  # Atom type
    lattice_type,  # fcc, bcc, sc, hcp
    a,  # Lattice constant a
    b,  # Lattice constant b
    c,  # Lattice constant c
    (s, pi, po, rd, vc),  # Cavity detection parameters
) in [
    # Co: FCC a: 3.5445 Å  # Ok
    ["data/PCC-2a.mol2", "Co", "fcc", 3.5445, None, None, (0.6, 4, 12, 1.8, 200)],
    # Co: HCP a: 2.5071 Å, c: 4.0694 Å  # Ok
    ["data/PCC-2a.mol2", "Co", "hcp", 2.5071, None, 4.0694, (0.6, 4, 12, 1.8, 200)],
    # Pt: FCC a: 3.9233 Å  # Ok
    ["data/CIAC-121.mol2", "Pt", "fcc", 3.9233, None, None, (0.6, 3.3, 12, 1.8, 200)],
    # Pd: FCC a: 3.8901 Å # Ok
    ["data/MTC1.mol2", "Pd", "fcc", 3.8901, None, None, (0.6, 1.4, 12, 2.4, 200)],
    # Pt: FCC a: 3.9233 Å (new cage)
    ["data/Cu-MOC.mol2", "Pt", "fcc", 3.9233, None, None, (0.6, 2.4, 10.0, 4.6, 200.0)],
    # Ru: HCP/Hexagonal (?) a: 2.7053 Å, c: 4.2814 Å (new cage)
    ["data/Cu-MOC.mol2", "Ru", "hcp", 2.7053, None, 4.2814, (0.6, 2.4, 10.0, 4.6, 200.0)],
    # Pd: FCC (?) a: 3.89 Å (new cage)
    ["data/PCC-T.xyz", "Pd", "fcc", None, None, None, (0.6, 1.4, 12.0, 1.2, 200.0)],
    # Ag: FCC a: 4.09 Å (new cage)
    ["data/OB4.xyz", "Ag", "fcc", None, None, None, (0.6, 1.4, 12.0, 2.4, 200.0)],
    # Pd: FCC (?) a: 3.89 Å (new cage)
    ["data/Phos-cage.mol2", "Pd", "fcc", None, None, None, (0.6, 1.4, 12, 2.4, 200)],
    # Pd: FCC a: 4.08 Å (new cage)
    ["data/PCC-1.xyz", "Au", "fcc", None, None, None, (0.6, 1.4, 12.0, 1.2, 200.0)],
    # Pd: FCC a: 4.08 Å (new cage)
    ["data/PCC-2.xyz", "Au", "fcc", None, None, None, (0.6, 1.4, 12.0, 1.2, 200.0)],
    # Pd: FCC a: 4.08 Å (new cage)
    ["data/PCC-3.xyz", "Au", "fcc", None, None, None, (0.6, 1.4, 12.0, 1.2, 200.0)],
]:
    # Get cage name and
    cage_name = os.path.basename(smc_file).strip(".pdb")

    # Create basedir to store the results
    if not os.path.exists(f"results/{cage_name}"):
        os.makedirs(f"results/{cage_name}")

    # Print running message
    print(f"Running {cage_name} with {atom_type} for {lattice_type} lattice ...")

    # Create a DataFrame to store the results
    summary = pandas.DataFrame()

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
    )

    # Step 4: Save cavity and packed atoms
    cage.cavity.save(f"results/{cage_name}/{cage_name}.cavity.pdb")
    cage.cluster.save(f"results/{cage_name}/{cage_name}.cluster.pdb")

    # Step 5: Save summary
    summary = pandas.concat([summary, cage.cluster.summary])

# Save summary to file
summary.to_csv("results/summary.csv")

# %%
