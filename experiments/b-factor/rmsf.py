import math

import pandas


def compute_rmsf(b):
    return math.sqrt(3.0 * b / (8.0 * math.pi**2))


if __name__ == "__main__":
    df = pandas.read_csv("b-factor.csv")
    df["RMSF"] = df["b"].apply(compute_rmsf)
    df["RMSF"] = df["RMSF"].round(2)
    df["b"] = df["b"].round(2)
    df.to_csv("rmsf.csv", index=False)
