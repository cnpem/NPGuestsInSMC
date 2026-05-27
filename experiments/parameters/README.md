# Experiments

This directory contains the parameters used for the experiments in the paper. Each subdirectory corresponds to a specific experiment and contains the relevant configuration files and scripts.

- `base`: no optimization, no steric clashing tolerance
- `clash`: no optimization, with steric clashing tolerance
- `opt`: with optimization, no steric clashing tolerance
- `opt_clash`: with optimization, with steric clashing tolerance

Parameters are set in the `config.json` files within each subdirectory.

## Usage

To run all experiments, navigate to the project root directory and execute:

```bash
make experiments
```
