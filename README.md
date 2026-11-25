# <ins>N</ins>ano-<ins>P</ins>article <ins>Guests</ins> <ins>in</ins> <ins>S</ins>upra<ins>M</ins>olecular <ins>C</ins>ages analysis

![GitHub tag (latest by date)](https://img.shields.io/github/v/tag/cnpem/NPGuestsInSMC)
![GitHub](https://img.shields.io/github/license/cnpem/NPGuestsInSMC)

This repository contains code and data for the project Nano-Particle Guests in Supramolecular Cages (NPGuestInSMC) analysis.

The project investigates the encapsulation of nanoparticles within supramolecular cages using computational approaches to predict and validate nanoparticle sizes against experimental data. Specifically, it explores a collection of supramolecular cages hosting nanoparticle (NP) guests, supported by experimental measurements of NP sizes.

For each supramolecular cage (`data/*`), the study involves:

- Detecting and characterizing cavities in supramolecular cages, using the [pyKVFinder](https://pypi.org/project/pyKVFinder/) (`>=v0.9.0`) package;
- Fitting [nanoclusters](https://wiki.fysik.dtu.dk/ase/ase/cluster/cluster.html) within supramolecular cages and characterizing their properties, using [AtomPacker](https://pypi.org/project/AtomPacker/) (`>=v0.6.2`) package;
- Comparing computational predictions with experimental data.

For further details on the methodology, please to the detailed report provided in `docs/article.pdf`.

> Pt: HCP a: 2.89 Å, c: 4.32 Å
> Liu et al. (2023): https://doi.org/10.1038/s41467-023-38018-2
> NOTE: This ultra-thin hcp Pt phase forms as a coherent skin on hcp Ni
> nanobranches. It’s stabilized only by the Ni substrate and reverts to
> fcc upon removal.

## Requirements

This project uses [uv](https://docs.astral.sh/uv/) package and project manager to set up the environment and manage dependencies.

To install the required dependencies, run:

```bash
make install
```

## Usage

### Workstation

To reproduce the benchmarking analysis, run:

```bash
make experiments
```

This runs the four strategies (`base`, `clash`, `opt`, `optclash`) in order and overwrites the results in `experiments/parameters/<strategy>/`. `base` and `clash` take a few minutes; `opt` and `optclash` take about 11 h each on 32 threads (AMD Ryzen 9 3950X). Optional variables:

- `NTHREADS=<n>`: fixed thread count (default: all CPUs).
- `RESUME=1`: skip conditions that already have `properties.csv`, to continue an interrupted run.

```bash
make experiments NTHREADS=16 RESUME=1
```

Other targets:

```bash
make benchmark   # static-packing timings: 3 warm-up passes + 5 timed repeats -> experiments/benchmark/
make analyze     # Table 2 data (experiments/table2.csv) and checks against the committed results
```

To perform a custom analysis, run:

```bash
uv run main.py --config config.json --verbose
```

Each condition writes `<basedir>/<condition>/time.csv` (total and per-stage time, threads, CPU, package versions); `performance.csv` and `summary.csv` are rebuilt from all condition folders, so running one condition (`--index <i>`) keeps the others. Unknown or misplaced keys in `config.json` raise `ValueError` (check a configuration with `--dry-run`).

### Slurm

`run.sh` runs the whole pipeline in one job (the Slurm equivalent of `make experiments`, resumable after preemption):

```bash
mkdir -p experiments/logs
sbatch run.sh
```

To run strategies in parallel on separate nodes instead, use `experiments/run_condition.sh`, which runs one strategy as a job array (one condition per task, one task at a time, with `--resume`, so a preempted or failed task can be resubmitted), and `experiments/run_benchmark.sh` runs the timing benchmark. Adjust the `#SBATCH` partition, CPUs and memory to your cluster, then from the repository root:

```bash
mkdir -p experiments/logs
sbatch --job-name=opt --nodelist=<node> --array=0-12%1 experiments/run_condition.sh opt
sbatch --nodelist=<node> experiments/run_benchmark.sh
```

Logs go to `experiments/logs/`. The thread count comes from `--cpus-per-task` (`$SLURM_CPUS_PER_TASK`).

> [!IMPORTANT]
> Configuration files are located in `NPGuestsInSMC/experiments/parameters/` (e.g., under the `/base` directory). These `config.json` files are provided as examples and **must be adapted** for your specific directory structure, supramolecular cage system, and analysis conditions of each experiment.

## Citation

- Guerra, J. V. S., Ribeiro-Filho, H. V., Jara, G. E., Bortot, L. O., Pereira, J. G. C., & Lopes-de-Oliveira, P. S. (2021). pyKVFinder: an efficient and integrable Python package for biomolecular cavity detection and characterization in data science. BMC bioinformatics, 22(1), 607. <https://doi.org/10.1186/s12859-021-04519-4>.

- (manuscript in preparation) Guerra, J. V. S., Jara, G. E., Hokama, R. H., Bourissou, D. & Szalóki, G. (2026) AtomPacker: a Python Package for the Modellization of Confined Nanoparticles.

## License

The software is licensed under the terms of the GNU General Public License version 3 (GPL3) and is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
