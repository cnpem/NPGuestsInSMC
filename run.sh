#!/bin/bash
#SBATCH --job-name=NPGuestsInSMC
#SBATCH --output=logs/job_%J.log
#SBATCH --error=logs/job_%J.log
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --partition=lbc
#SBATCH --nodelist=dgpu01
#SBATCH --exclusive
#SBATCH --mem=124GB
#SBATCH --time=64:00:00

module load uv
make experiments
