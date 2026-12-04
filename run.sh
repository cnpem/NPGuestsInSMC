#!/bin/bash
# Run the full pipeline (base, clash, opt, optclash) in one Slurm job: the
# Slurm equivalent of `make experiments`. Resumable: on preemption the job is
# requeued and skips conditions that already have properties.csv.
# For one strategy per node in parallel, use experiments/run_condition.sh.
#
# Usage (from the repository root):  mkdir -p experiments/logs && sbatch run.sh
#SBATCH --job-name=NPGuestsInSMC
#SBATCH --output=experiments/logs/job_%j.log
#SBATCH --error=experiments/logs/job_%j.log
#SBATCH --open-mode=append
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --partition=lbc-preempt
#SBATCH --requeue
#SBATCH --exclusive
#SBATCH --mem=120G
#SBATCH --time=64:00:00

set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
module load uv
make experiments RESUME=1
