#!/bin/bash
# Run one strategy (base | clash | opt | optclash) as a Slurm job array, one
# condition per task. Conditions with properties.csv are skipped, so a failed
# or timed-out task can simply be resubmitted. On preemption the task is
# requeued and resumes the same way.
#
# Usage (from the repository root):
#   sbatch --job-name=<strategy> --nodelist=<node> --array=0-12%1 \
#          experiments/run_condition.sh <strategy>
#SBATCH --output=experiments/logs/%x_%A_%a.log
#SBATCH --error=experiments/logs/%x_%A_%a.log
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --partition=lbc-preempt
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclusive
#SBATCH --mem=120G
#SBATCH --time=64:00:00

set -euo pipefail
strategy="$1"
cd "$SLURM_SUBMIT_DIR"
module load uv
echo "[$(date -Is)] host=$(hostname) job=${SLURM_JOB_ID} task=${SLURM_ARRAY_TASK_ID} strategy=${strategy} threads=${SLURM_CPUS_PER_TASK}"
uv run --frozen main.py \
  --config "experiments/parameters/${strategy}/config.json" \
  --basedir "experiments/parameters/${strategy}" \
  --index "${SLURM_ARRAY_TASK_ID}" --resume --verbose
echo "[$(date -Is)] done"
