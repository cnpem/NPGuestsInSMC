import json
import os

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
        raise FileNotFoundError(f"Configuration file '{filename}' not found.")

    # Load and return the configuration
    with open(filename, "r") as f:
        config = json.load(f)

    return config
