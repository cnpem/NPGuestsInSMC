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

## Analysis

1. Using AtomPacker:

```bash
python run_atom_packer.py
```

2. Using ASE:
    
```bash
python run_ase.py
```

## License

The software is licensed under the terms of the MIT License and is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the MIT License for more details.
