import datetime
import importlib.metadata
import json
import os
import platform
import socket

import pandas

__all__ = ["collect_performance", "environment_info", "load_config", "summarize", "write_time"]

STAGES = ("load", "cavity_detection", "openings", "packing")
_PACKAGES = ("AtomPacker", "pyKVFinder", "numpy", "pandas", "ase")


def _cpu_model() -> str:
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def environment_info(nthreads: int) -> dict:
    """Hardware/software metadata recorded with every timing."""
    info: dict = {
        "Threads": nthreads,
        "CPU": _cpu_model(),
        "Host": socket.gethostname(),
        "SlurmJobID": os.environ.get("SLURM_JOB_ID", ""),
        "Python": platform.python_version(),
    }
    for pkg in _PACKAGES:
        try:
            info[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            info[pkg] = ""
    info["Timestamp"] = datetime.datetime.now().isoformat(timespec="seconds")
    return info


def write_time(path: str, condition: str, total: float, stages: dict[str, float], nthreads: int) -> None:
    """Write one condition's total and per-stage timing plus metadata to time.csv."""
    row: dict = {"Condition": condition, "Time(s)": round(total, 4)}
    for stage in STAGES:
        row[f"{stage}(s)"] = round(stages.get(stage, float("nan")), 4)
    row.update(environment_info(nthreads))
    pandas.DataFrame([row]).to_csv(path, index=False)


def collect_performance(basedir: str = "results") -> None:
    """Build <basedir>/performance.csv from every <basedir>/<condition>/time.csv."""
    frames = []
    for condition in sorted(os.listdir(basedir)):
        time_file = os.path.join(basedir, condition, "time.csv")
        if os.path.isfile(time_file):
            frames.append(pandas.read_csv(time_file))
    if frames:
        pandas.concat(frames, ignore_index=True).to_csv(os.path.join(basedir, "performance.csv"), index=False)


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
    with open(filename) as f:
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
            print(f"Warning: Properties file not found for condition '{condition}'. Skipping.")
            continue

        # Read properties
        properties = pandas.read_csv(properties_file, index_col=0)

        # Add condition as a prefix to the columns
        properties.columns = [f"{condition}-{col}" for col in properties.columns]

        # Append to summary DataFrame
        summary = pandas.concat([summary, properties], axis=1)

    # Save summary to file
    summary.to_csv(os.path.join(basedir, "summary.csv"))
