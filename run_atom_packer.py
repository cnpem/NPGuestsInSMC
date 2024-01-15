import os
from AtomPacker import PackmolStructure, CavityDetector, AtomPacker

# Atom radii (empirical) [1]
# Au: 1.35 Å 
# Pd: 1.40 Å
# Co: 1.35 Å

# Covalent radii [2]
# Au: 1.36 Å
# Pd: 1.39 Å
# Co: 1.26 Å (low spin); 1.50 Å (high spin)

# [1] J.C. Slater, J. Chem. Phys. 1964, 39, 3199. https://winter.group.shef.ac.uk/webelements/periodicity/atom_radius_emp/
# [2] Beatriz Cordero, Verónica Gómez, Ana E. Platero-Prats, Marc Revés, Jorge Echeverría, Eduard Cremades, Flavia Barragán and Santiago Alvarez, in "Covalent radii revisited", Dalton Trans., 2008, [DOI: 10.1039/b801115j]. https://winter.group.shef.ac.uk/webelements/periodicity/covalent_rad_2008/


# Load supramolecular cage into PackmolStructure object
smc = PackmolStructure(
    os.path.join("data", "NP-1-CCDC-1552521.pdb"),
    number=1,
    instructions=["center", "fixed 0. 0. 0. 0. 0. 0."],
)

# Load nanoparticle atoms into PackmolStructure object
# NOTE: You must set an appropriate number of atoms to fill the cavity and define a sphere that contains the whole supramolecular cage
np_atom = PackmolStructure(
    os.path.join("data", "Co.pdb"), number=780, instructions=["inside sphere 0. 0. 0. 14."]
)

# Create a CavityDetector with detection parameters appropriate for the supramolecular cage
cd = CavityDetector(step=0.6, probe_in=4.0, probe_out=12.0, removal_distance=1.8, volume_cutoff=200.0, vdw=None)

# Create the AtomPacked object
# NOTE: For Cobalt, atom radius is 1.26 Å
ap = AtomPacker(smc, np_atom, np_atom_radius=1.26, cavity_detector=cd, basedir="results/NP-1")

# Run Packing algorithm with 10 replicates
ap.packing(replicates=100)

# Show number of packed atoms
print(ap.summary)
