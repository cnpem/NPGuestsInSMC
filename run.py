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
    # Co: FCC a: 3.52 Å (previous run)
    ["data/PCC-2a.pdb", "Co", "fcc", None, None, None, (0.6, 4.0, 12.0, 1.8, 200.0)],
    # Pt: FCC a: 3.92 Å (previous run)
    ["data/CIAC-121.pdb", "Pt", "fcc", None, None, None, (0.6, 3.3, 12.0, 1.8, 200.0)],
    # Pd: FCC a: 3.89 Å (previous run)
    ["data/MCT1.pdb", "Pd", "fcc", None, None, None, (0.6, 1.4, 12.0, 2.4, 200.0)],
    # Pt: FCC a: 3.52 Å (new cage)
    ["data/Cu-MOC.pdb", "Pt", "fcc", None, None, None, (0.6, 1.4, 12.0, 2.4, 200.0)],
    # Ru: FCC (?) a: NA Å (new cage)
    ["data/Cu-MOC.pdb", "Ru", "fcc", None, None, None, (0.6, 1.4, 12.0, 2.4, 200.0)],
    # Pd: FCC (?) a: 3.89 Å (new cage)
    ["data/PCC-T.pdb", "Pd", "fcc", None, None, None, (0.6, 1.4, 12.0, 1.2, 200.0)],
    # Ag: FCC a: 4.09 Å (new cage)
    ["data/OB4.pdb", "Ag", "fcc", None, None, None, (0.6, 1.4, 12.0, 2.4, 200.0)],
    # Pd: FCC (?) a: 3.89 Å (new cage)
    ["data/Phos-cage.pdb", "Pd", "fcc", None, None, None, (0.6, 1.4, 12.0, 2.4, 200.0)],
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
