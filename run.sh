#!/bin/bash
#SBATCH --job-name=NPGuestsInSMC
#SBATCH --output=logs/job_%A_%a.log
#SBATCH --error=logs/job_%A_%a.log
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --partition=short-cpu
#SBATCH --mem-per-cpu=5GB
#SBATCH --array=0-12
#SBATCH --time=12:00:00

module load uv
srun uv run main.py --config config.json --index $SLURM_ARRAY_TASK_ID --basedir predictions/ --verbose
