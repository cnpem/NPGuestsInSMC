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

- [toml](https://pypi.org/project/toml) (v0.10.2): a Python library for parsing and creating TOML.

- [pyKVFinder](https://pypi.org/project/pyKVFinder) (v0.6.11): a Python package for detecting and characterizing biomolecular cavities.

- [AtomPacker](https://github.com/jvsguerra/AtomPacker) (v0.1.1): a Python package for packing nanoparticle atoms into a supramolecular cage.

To install toml and pyKVFinder, run:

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
