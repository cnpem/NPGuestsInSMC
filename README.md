# <ins>N</ins>ano-<ins>P</ins>article <ins>Guests</ins> <ins>in</ins> <ins>S</ins>upra<ins>M</ins>olecular <ins>C</ins>ages Analysis

![GitHub tag (latest by date)](https://img.shields.io/github/v/tag/jvsguerra/NPGuestsInSMC)
![GitHub](https://img.shields.io/github/license/jvsguerra/NPGuestsInSMC)

A set of well-known supramolecular cages with nano-particle (NP) guests are the subject of this study.

Here, we are estimating the van der Waals (vdW) volume of the NP guests.

## System requirements

- [Python](https://www.python.org) (v3.10.6): Python is a high-level, interpreted, interactive, and object-oriented scripting language.

- [openbabel](https://pypi.org/project/openbabel/) (v3.1.1.1): a chemical toolbox designed to speak the many languages of chemical data. A wrapper automatically uses the SWIG package and provides access to almost all of the Open Babel interfaces via Python.

- [pybel](https://pypi.org/project/pybel/) (v0.15.5): a pure Python package for parsing and handling biological encoded in Biological Expression Language. A lightweight wrapper around openbabel module provides more convenient and Pythonic ways to access the Open Babel toolkit.

To install Python, Pip, Open Babel, and PyBEL, run:

```bash
sudo apt install python3 python3-pip python3-openbabel
```

To use Open Babel and PyBEL in Python 3 ecosystem, run:

```python3
from openbabel import openbabel
from openbabel import pybel
```

## Python requirements

- [toml](https://pypi.org/project/toml) (v0.10.2): a Python library for parsing and creating TOML.

- [pyKVFinder](https://pypi.org/project/pyKVFinder) (v0.6.2): a Python package for detecting and characterizing biomolecular cavities.

To install toml and pyKVFinder, run:

```bash
pip3 install -r requirements.txt
```

## van der Waals volume analysis

To execute the analysis, run:

```bash
python3 volume.py
```

## License

The software is licensed under the terms of the MIT License and is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the MIT License for more details.
