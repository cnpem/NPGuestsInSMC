# <ins>N</ins>ano-<ins>P</ins>article <ins>Guests</ins> <ins>in</ins> <ins>S</ins>upra<ins>M</ins>olecular <ins>C</ins>ages analysis

![GitHub tag (latest by date)](https://img.shields.io/github/v/tag/jvsguerra/NPGuestsInSMC)
![GitHub](https://img.shields.io/github/license/jvsguerra/NPGuestsInSMC)

This repository contains code and data for the project Nano-Particle Guests in Supramolecular Cages (NPGuestInSMC) analysis.

The project investigates the encapsulation of nanoparticles within supramolecular cages using computational approaches to predict and validate nanoparticle sizes against experimental data. Specifically, it explores a collection of supramolecular cages hosting nanoparticle (NP) guests, supported by experimental measurements of NP sizes. The study involves:

- Detecting and characterizing cavities in supramolecular cages, using the [pyKVFinder](https://pypi.org/project/pyKVFinder/) package;
- Fitting nanoparticles within supramolecular cages and characterizing their properties, using AtomPacker  (`>=v0.5.0`);
- Comparing computational predictions with experimental data.

## Requirements

This project uses [uv](https://docs.astral.sh/uv/) package and project manager to set up the environment and manage dependencies.

To install the required dependencies, run:

```bash
uv sync
```

To perform the analysis, run:

```bash
uv run main.py
```

## Methodology

For each supramolecular cage (`data/*`), we first detect and characterize its cavity using the [pyKVFinder](https://pypi.org/project/pyKVFinder/) package. The characterization includes the cavity volume, surface area, cavity depth, and cavity openings. Afterwards, we build [nanoclusters](https://wiki.fysik.dtu.dk/ase/ase/cluster/cluster.html), using [ASE](https://wiki.fysik.dtu.dk/ase/) package, and fit them within the detected cavity, using the [AtomPacker](https://pypi.org/project/AtomPacker/) package. The atom type is specified along with the lattice type (i.e., fcc, bcc, sc, or hcp).

For further details on the methodology, please to the detailed report provided in `docs/report.pdf`.

## Citation

- Guerra, J. V. S., Ribeiro-Filho, H. V., Jara, G. E., Bortot, L. O., Pereira, J. G. C., & Lopes-de-Oliveira, P. S. (2021). pyKVFinder: an efficient and integrable Python package for biomolecular cavity detection and characterization in data science. BMC bioinformatics, 22(1), 607. https://doi.org/10.1186/s12859-021-04519-4.

- (manuscript in preparation) Guerra, J. V. S., Jara, G. E. & Szalóki, G. (2025) Modellization of confined nanoparticles.

## License

The software is licensed under the terms of the MIT License and is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the MIT License for more details.
