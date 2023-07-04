import os
import re
from typing import List

from openbabel import pybel


def sorting(molecules: List[str]) -> List[str]:
    convert = lambda text: int(text) if text.isdigit() else text
    alphanumeric = lambda key: [convert(c) for c in re.split("([0-9]+)", key)]
    return sorted(molecules, key=alphanumeric)


def xyz2pdb(xyzs: List[str]) -> List[str]:
    """Convert XYZ to PDB files.

    Parameters
    ----------
    xyzs : List[Union[str, pathlib.Path]]
        List of XYZ files.

    Returns
    -------
    pdbs : List[str]
        List of PDB files.
    """
    # Check arguments
    if type(xyzs) not in [list]:
        raise TypeError("`xyzs` must be a list of XYZ files.")
    if any([not xyz.endswith(".xyz") for xyz in xyzs]):
        raise ValueError("`xyzs` must contain only XYZ files.")
    if any([not os.path.isfile(xyz) for xyz in xyzs]):
        raise ValueError("`xyzs` must contain valid XYZ files.")

    # Prepare filenames
    pdbs = [xyz.replace("xyz", "pdb") for xyz in xyzs]

    # Convert XYZ to PDB
    for xyz, pdb in zip(xyzs, pdbs):
        mol = next(pybel.readfile("xyz", xyz))
        # Convert residue names from UNL to UNK
        for atom in mol.atoms:
            atom.residue.OBResidue.SetName("UNK")
        mol.write("pdb", pdb, overwrite=True)

    return pdbs
