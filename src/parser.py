import json
import os

import pandas

__all__ = ["load_config"]


def load_config(filename: str = "config.json") -> dict:
    """
    Loads the configuration from a JSON file.

    Parameters
    ----------
    filename : str, optional
        The path to the configuration file, by default "config.json".

    Returns
    -------
    dict
        The configuration dictionary.
    """
    # Check if config file exists
    if not os.path.exists(filename):
        msg = f"Configuration file '{filename}' not found."
        raise FileNotFoundError(msg)

    # Load and return the configuration
    with open(filename, "r") as f:
        config: dict = json.load(f)

    return config


def summarize(basedir: str = "results") -> None:
    """
    Summarize all simulation results into a single CSV file after running
    multiple configurations.

    Parameters
    ----------
    basedir : str, optional
        The base directory where results are stored, by default "results".
    """
    summary = pandas.DataFrame()

    # Run for each condition in results directory
    for condition in sorted(os.listdir(basedir)):
        if not os.path.isdir(os.path.join(basedir, condition)):
            continue

        # Get the properties file
        properties_file = os.path.join(basedir, condition, "properties.csv")
        # Check if run was performed and completed
        if not os.path.exists(properties_file):
            print(
                f"Warning: Properties file not found for condition '{condition}'. Skipping."
            )
            continue

        # Read properties
        properties = pandas.read_csv(properties_file, index_col=0)

        # Add condition as a prefix to the columns
        properties.columns = [f"{condition}-{col}" for col in properties.columns]

        # Append to summary DataFrame
        summary = pandas.concat([summary, properties], axis=1)

    # Save summary to file
    summary.to_csv(os.path.join(basedir, "summary.csv"))
