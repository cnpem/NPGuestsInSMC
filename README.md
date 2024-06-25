# <ins>N</ins>ano-<ins>P</ins>article <ins>Guests</ins> <ins>in</ins> <ins>S</ins>upra<ins>M</ins>olecular <ins>C</ins>ages Analysis

![GitHub tag (latest by date)](https://img.shields.io/github/v/tag/jvsguerra/NPGuestsInSMC)
![GitHub](https://img.shields.io/github/license/jvsguerra/NPGuestsInSMC)

Explore a collection of supramolecular cages hosting nano-particle (NP) guests, complete with experimental data detailing the nano-particle sizes. This study involves fitting nano-particles within the supramolecular cages, estimating their sizes, and comparing the results with experimental data.

## System requirements

- [Python](https://www.python.org) (v3.12.3): Python is a high-level, interpreted, interactive, and object-oriented scripting language.

To install Python, and Pip, run:

```bash
sudo apt install python3 python3-pip
```

## Python requirements

- [AtomPacker](https://github.com/jvsguerra/AtomPacker) (v0.2.0): a Python package for packing nanoparticle atoms into a supramolecular cage.

To install AtomPacker, run:

```bash
pip install AtomPacker
```

## Methodology

To assess the encapsulation capacity of each supramolecular cage (data/XRD) for metallic nanoclusters, we employed an approach that involves constructing [nanoclusters](https://wiki.fysik.dtu.dk/ase/ase/cluster/cluster.html) of the metallic atoms using the [ASE](https://wiki.fysik.dtu.dk/ase/) package. The atom type is specified along with the lattice type (i.e., fcc, bcc, sc, or hcp).

```bash
python run.py
```

For further details on the methodology, please to the detailed report provided in `docs/report.pdf`.

## Citation

- Guerra, J. V. S., Ribeiro-Filho, H. V., Jara, G. E., Bortot, L. O., Pereira, J. G. C., & Lopes-de-Oliveira, P. S. (2021). pyKVFinder: an efficient and integrable Python package for biomolecular cavity detection and characterization in data science. BMC bioinformatics, 22(1), 607. https://doi.org/10.1186/s12859-021-04519-4.

- (manuscript in preparation) Guerra, J. V. S., Jara, G. E., Lopes-de-Oliveira, P. S & Szalóki, G. (2024). AtomPacker: a Python package for packing nanocluster in supramolecular cages. 

## License

The software is licensed under the terms of the MIT License and is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the MIT License for more details.
