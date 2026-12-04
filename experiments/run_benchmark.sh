#!/bin/bash
# Static-packing (base) timing benchmark: 3 warm-up passes + 5 timed repeats in one
# process on an exclusive node with a fixed thread count.
#
# Usage (from the repository root):
#   sbatch --nodelist=<node> experiments/run_benchmark.sh
#SBATCH --job-name=benchmark
#SBATCH --output=experiments/logs/%x_%j.log
#SBATCH --error=experiments/logs/%x_%j.log
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --partition=lbc-preempt
#SBATCH --exclusive
#SBATCH --mem=120G
#SBATCH --time=4:00:00

set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
module load uv
echo "[$(date -Is)] host=$(hostname) job=${SLURM_JOB_ID} threads=${SLURM_CPUS_PER_TASK}"
uv run --frozen experiments/benchmark.py --warmups 3 --repeats 5 --outdir experiments/benchmark
echo "[$(date -Is)] done"
