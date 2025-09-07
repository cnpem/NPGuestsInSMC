#!/bin/bash
#SBATCH --job-name=NPGuestsInSMC
#SBATCH --output=logs/job_%A_%a.log
#SBATCH --error=logs/job_%A_%a.log
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --partition=short-cpu
#SBATCH --mem-per-cpu=5GB
#SBATCH --array=0-13

source .venv/bin/activate
srun uv run main.py --index $SLURM_ARRAY_TASK_ID --verbose
