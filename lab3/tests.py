import numpy as np
import pandas as pd
from lab3 import make_samples, get_iris, stats, group_stats, best_pair, bootstrap


def run_tests():
    np.random.seed(67)
    samples = make_samples()
    assert samples.shape == (1000, 3)
    assert samples["B"].min() >= -3
    assert samples["B"].max() <= 3
    assert stats(samples)["std"].idxmax() == "C"

    data = pd.DataFrame({"x": [1, 2, 3, 4, 5]})
    table = stats(data)
    assert table.loc["x", "mean"] == 3
    assert table.loc["x", "50%"] == 3
    assert table.loc["x", "R"] == 4
    assert table.loc["x", "IQR"] == 2

    df = get_iris()
    assert df.shape == (150, 5)
    assert df.isna().sum().sum() == 0
    table = group_stats(df)
    for name in ["setosa", "versicolor", "virginica"]:
        assert table.loc[name, "count"] == 50

    numbers = df.drop(columns="species")
    assert stats(numbers)["IQR"].idxmax() == "petal_length"
    pair, best = best_pair(numbers.corr())
    assert pair == ["petal_length", "petal_width"]
    assert round(best, 4) == 0.9629

    part = df[df["species"] == "versicolor"]
    x = part["petal_length"].values
    assert sum(x <= 4) == 16
    assert round(np.mean(x), 2) == 4.26
    assert round(np.median(x), 2) == 4.35

    boot = bootstrap(x)
    assert boot.shape == (1000, 2)
    assert round(boot["mean"].std(), 4) == 0.0653
    assert round(boot["median"].std(), 4) == 0.1063
    print("Все тесты пройдены")


if __name__ == "__main__":
    run_tests()
