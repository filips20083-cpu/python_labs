import numpy as np
import pandas as pd
from sklearn.datasets import load_iris


def make_samples():
    a = np.random.normal(0, 1, 1000)
    b = np.random.uniform(-3, 3, 1000)
    c1 = np.random.normal(-2, 0.5, 500)
    c2 = np.random.normal(2, 0.5, 500)
    c = np.concatenate([c1, c2])
    np.random.shuffle(c)
    return pd.DataFrame({"A": a, "B": b, "C": c})


def get_iris():
    iris = load_iris(as_frame=True)
    df = iris.data.copy()
    df.columns = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
    df["species"] = iris.target_names[iris.target]
    return df


def stats(data):
    table = data.describe().T
    table["R"] = table["max"] - table["min"]
    table["IQR"] = table["75%"] - table["25%"]
    return table


def group_stats(df):
    groups = df.groupby("species")["petal_length"]
    table = groups.agg(["count", "mean", "median", "std", "min", "max"])
    table["IQR"] = groups.quantile(0.75) - groups.quantile(0.25)
    return table


def best_pair(corr):
    best = -1
    pair = []
    for i in range(len(corr)):
        for j in range(i):
            r = corr.iloc[i, j]
            if abs(r) > best:
                best = abs(r)
                pair = [corr.columns[j], corr.columns[i]]
    return pair, best


def bootstrap(x):
    means = []
    medians = []
    for i in range(1000):
        sample = np.random.choice(x, len(x), replace=True)
        means.append(np.mean(sample))
        medians.append(np.median(sample))
    return pd.DataFrame({"mean": means, "median": medians})
