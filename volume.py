#!/usr/env/bin python3
import os

import pandas
import pyKVFinder

from methods import utils

VERBOSE = True


if __name__ == "__main__":
    print("[==> Finding guests structures ... ")
    # Get guests' files
    guests = [os.path.join("./data", f) for f in os.listdir("./data") if f.endswith(".xyz")]
    guests = utils.sorting(guests)

    print("[==> Converting guests from XYZ to PDB ... ")
    # Convert XYZ to PDB
    pdbs = utils.xyz2pdb(guests)

    print("[==> Loading vdW dictionary ... ")
    # pyKVFinder radii dictionary (Amber99)
    radii = pyKVFinder.read_vdw()

    # vdW radii dictionary (PyMOL v2.5.0)
    # REFERENCE: The PyMOL Molecular Graphics System, Version 2.0 Schrödinger, LLC.
    # NOTE: https://pymolwiki.org/index.php/Category:Uncategorized
    # radii = {'GEN': {"C": 1.7, "H": 1.2, "N": 1.55, "O": 1.52, "B": 1.85, "F": 1.47, "CL": 1.75, "CO": 1.8}}

    # vdW radii dictionary (ChimeraX)
    # REFERENCE: UCSF ChimeraX: Structure visualization for researchers, educators, and developers. Pettersen EF, Goddard TD, Huang CC, Meng EC, Couch GS, Croll TI, Morris JH, Ferrin TE. Protein Sci. 2021 Jan;30(1):70-82.
    # NOTE: https://www.cgl.ucsf.edu/chimerax/docs/user/radii.html
    # radii = [
    #     {"GEN": {"C": 1.7, "H": 1, "N": 1.625}},  # Et4N
    #     {"GEN": {"C": 1.7, "H": 1, "N": 1.625}},  # BnNMe3
    #     {"GEN": {"C": 1.7, "H": 1, "CO": 0.56}},  # CoCp2
    #     {"GEN": {"C": 1.7, "H": 1, "CO": 0.56}},  # CoCp*2
    #     {"GEN": {"B": 1.66, "F": 1.28}},  # BF4
    #     {"GEN": {"CL": 1.98, "O": 1.46}},  # ClO4
    #     {"GEN": {"C": 1.61}},  # C60
    #     {"GEN": {"C": 1.61}},  # C60
    #     {"GEN": {"C": 1.7, "H": 1, "O": 1.48}},  # Ad
    #     {"GEN": {"C": 1.7, "H": 1, "N": 1.625}},  # Et4N
    #     {"GEN": {"C": 1.7, "H": 1, "N": 1.625}},  # 2 guests
    #     {"GEN": {"C": 1.61}},  # C60
    #     {"GEN": {"C": 1.61}},  # C70
    # ]

    # Create results/guests directory
    os.makedirs(os.path.join("results", "guests"), exist_ok=True)

    # Loading molecule and calculating volume
    volume = {}
    for guest in pdbs:
        basename = os.path.basename(guest).replace('.pdb', '')
        print(f"> {basename}")

        # Loading molecule
        molecule = pyKVFinder.Molecule(guest, radii=radii)

        # Model vdW surface
        molecule.vdw(step=0.1)

        # Calculate volume
        volume[basename] = molecule.volume()

        # Save guests' vdW surface
        molecule.export(os.path.join("results", "guests", f"{basename}.vdW.pdb"))

    # Convert to pandas
    volumes = pandas.DataFrame(volume, index=["vdW"]).T

    # Save guests' volume
    volumes.to_csv("results/guest-volume.csv")
