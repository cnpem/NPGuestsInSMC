# <ins>N</ins>ano-<ins>P</ins>article <ins>Guests</ins> <ins>in</ins> <ins>S</ins>upra<ins>M</ins>olecular <ins>C</ins>ages Analysis

![GitHub tag (latest by date)](https://img.shields.io/github/v/tag/jvsguerra/NPGuestsInSMC)
![GitHub](https://img.shields.io/github/license/jvsguerra/NPGuestsInSMC)

Explore a collection of supramolecular cages hosting nano-particle (NP) guests, complete with experimental data detailing the nano-particle sizes. This study involves fitting nano-particles within the supramolecular cages, estimating their sizes, and comparing the results with experimental data.

## System requirements

- [Python](https://www.python.org) (v3.10.12): Python is a high-level, interpreted, interactive, and object-oriented scripting language.

To install Python, and Pip, run:

```bash
sudo apt install python3 python3-pip
```

## Python requirements

- [AtomPacker](https://github.com/jvsguerra/AtomPacker) (v0.1.1): a Python package for packing nanoparticle atoms into a supramolecular cage.

- [NumPy](https://pypi.org/project/numpy) (v1.21.2): a Python package for scientific computing with Python.

- [pyKVFinder](https://pypi.org/project/pyKVFinder) (v0.6.11): a Python package for detecting and characterizing biomolecular cavities.

- [Pandas](https://pypi.org/project/pandas) (v1.26.3): a Python package for data analysis.

- [toml](https://pypi.org/project/toml) (v0.10.2): a Python library for parsing and creating TOML.

To install AtomPacker, run:

```bash
git clone https://github.com/jvsguerra/AtomPacker.git
cd AtomPacker
bash build-packmol.sh
pip install .
```

To install NumPy, pyKVFinder, Pandas and toml, run:

```bash
pip3 install -r requirements.txt
```

## Methodology

To assess the encapsulation capacity of each supramolecular cage (data/XRD) for metallic nanoclusters, we employed three distinct approaches:

1. Ideal number of atoms

A straightforward method was utilized to calculate the "ideal" number of atoms. This calculation is based on the ratio between the cavity volume and the volume of the metallic atom intended for encapsulation.

```bash
python run_approach_1.py
```

2. Atom packing without a lattice

In this approach, metallic atoms are placed within the supramolecular cages without adhering to a lattice structure. We leveraged the [packmol](https://m3g.github.io/packmol/) software for efficient atom placement. The subsequent detection of the cavity, facilitated by [pyKVFinder](https://github.com/LBC-LNBio/pyKVFinder) software, helps isolate atoms within the region where the metallic nanoclusters should form. This approach is implemented as a Python package called [AtomPacker](https://github.com/jvsguerra/AtomPacker).

```bash
python run_approach_2.py
```

3. Atom packing with a lattice

This approach involves constructing [nanoclusters](https://wiki.fysik.dtu.dk/ase/ase/cluster/cluster.html) of the metallic atoms using the [ASE](https://wiki.fysik.dtu.dk/ase/) package. The lattice type (i.e., fcc or hcp) is specified along with the number of layers in different directions (e.g., 100, 110, and 111). Among all the successfully encapsulated lattices within the supramolecular cage, those with the greatest number of atoms are selected.
    
```bash
python run_approach_3.py
```

For further details on the methodology, please to the detailed report provided in `docs/report.pdf`.

## Citation

- L Martinez, R Andrade, E G Birgin, J M Martinez, "Packmol: A package for building initial configurations for molecular dynamics simulations". Journal of Computational Chemistry, 30, 2157-2164, 2009.

- J V S Guerra, H V Ribeiro-Filho, G E Jara, L O Bortot, J G C Pereira and P S Lopes-de-Oliveira. "pyKVFinder: an efficient and integrable Python package for biomolecular cavity detection and characterization in data science." BMC bioinformatics, 22(1), 607, 2021.

## License

The software is licensed under the terms of the MIT License and is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the MIT License for more details.
