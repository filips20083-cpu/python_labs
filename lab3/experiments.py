import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
from lab3 import make_samples, get_iris, stats, group_stats, best_pair, bootstrap


def save(name):
    plt.tight_layout()
    plt.savefig(name + ".png", dpi=180)
    plt.close()


def save_stats(data, name):
    table = stats(data)
    print(table.round(4).to_string())
    table.to_csv(name + ".csv")


np.random.seed(67)
samples = make_samples()
a = samples["A"]
c = samples["C"]
samples.to_csv("samples.csv", index=False)

df = get_iris()
names = df["species"].unique()
df.to_csv("iris.csv", index=False)
print(df.head())
print(df.shape)
print(df.dtypes)
print(df.isna().sum())
counts = df["species"].value_counts()
print(counts)

numbers = df.drop(columns="species")
save_stats(samples, "sample_stats")
save_stats(numbers, "iris_stats")
table = group_stats(df)
print(table)
table.to_csv("groups.csv")
ordered = np.sort(a)
print(ordered[:5], ordered[-5:])
print("Максимум std:", samples.std().idxmax())
iqr = numbers.quantile(0.75) - numbers.quantile(0.25)
print("Максимум IQR:", iqr.idxmax())

edges = np.linspace(samples.min().min(), samples.max().max(), 21)
fig, axes = plt.subplots(1, 3, figsize=(11, 3.5))
for i in range(3):
    x = samples.iloc[:, i]
    ax = axes[i]
    ax.hist(x, bins=edges, color="steelblue", edgecolor="white")
    ax.axvline(x.mean(), color="darkred", label="Среднее")
    ax.axvline(x.median(), color="orange", linestyle="--", label="Медиана")
    ax.set_title("Выборка " + x.name)
    ax.set_xlabel("Значение")
    ax.set_ylabel("Число наблюдений")
    ax.legend(fontsize=8, loc="upper right")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.3)
save("samples")

bins = [5, 15, 40]
fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
for i in range(3):
    ax = axes[i]
    ax.hist(c, bins=bins[i], color="teal", edgecolor="white")
    ax.set_title("C, интервалов: " + str(bins[i]))
    ax.set_xlabel("Значение")
    ax.set_ylabel("Число наблюдений")
save("bins")

labels = []
for n in counts:
    labels.append(str(n) + " (" + str(round(n / len(df) * 100, 1)) + "%)")

colors = ["steelblue", "darkorange", "teal"]
plt.figure(figsize=(6, 3.5))
bars = plt.bar(counts.index, counts, color=colors)
plt.bar_label(bars, labels=labels, padding=4)
plt.ylim(0, counts.max() + 10)
plt.title("Число растений каждого вида")
plt.xlabel("Вид ириса")
plt.ylabel("Число растений")
save("species")

fig = px.bar(x=counts.index, y=counts.values, text=labels,
             title="Число растений каждого вида",
             labels={"x": "Вид ириса", "y": "Число растений"})
fig.write_html("species.html")

petals = {}
for name in names:
    part = df[df["species"] == name]
    petals[name] = part["petal_length"].values

plt.figure(figsize=(6, 3.5))
plt.boxplot(list(petals.values()), whis=1.5)
plt.xticks([1, 2, 3], names)
plt.title("Длина лепестка по видам")
plt.xlabel("Вид ириса")
plt.ylabel("Длина лепестка, см")
save("box")

titles = {"petal_length": "Длина лепестка, см",
          "petal_width": "Ширина лепестка, см", "species": "Вид"}
plt.figure(figsize=(6, 4))
for i in range(3):
    part = df[df["species"] == names[i]]
    plt.scatter(part["petal_length"], part["petal_width"],
                label=names[i], color=colors[i], alpha=0.7)
plt.title("Длина и ширина лепестка")
plt.xlabel(titles["petal_length"])
plt.ylabel(titles["petal_width"])
plt.legend()
save("scatter")

fig = px.scatter(df, x="petal_length", y="petal_width", color="species",
                 labels=titles, title="Длина и ширина лепестка",
                 color_discrete_sequence=colors)
fig.write_html("scatter.html")

corr = numbers.corr()
print(corr)
corr.to_csv("corr.csv")
pair, best = best_pair(corr)
print(pair, best)

fig = px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1,
                color_continuous_scale="RdBu_r", title="Корреляции Пирсона")
fig.update_layout(xaxis_title="Признак", yaxis_title="Признак")
fig.write_html("corr.html")

plt.figure(figsize=(6, 4))
plt.imshow(corr, vmin=-1, vmax=1, cmap="RdBu_r")
plt.colorbar(label="Коэффициент r")
plt.xticks(range(4), corr.columns, rotation=25, ha="right")
plt.yticks(range(4), corr.columns)
for i in range(4):
    for j in range(4):
        color = "black"
        if abs(corr.iloc[i, j]) > 0.65:
            color = "white"
        plt.text(j, i, format(corr.iloc[i, j], ".2f"), ha="center", va="center", color=color)
plt.title("Корреляции Пирсона")
plt.xlabel("Признак")
plt.ylabel("Признак")
save("corr")


def ecdf(data, title, xlabel, left, right, file):
    plt.figure(figsize=(8, 3.5))
    plt.axhline(0.5, color="gray", linestyle="--")
    if file == "iris_ecdf":
        plt.axvline(4, color="gray", linestyle=":")
    for i, name in enumerate(data):
        x = np.sort(data[name])
        n = len(x)
        y = np.arange(n + 1) / n
        plt.step([left] + list(x) + [right], list(y) + [1],
                 where="post", label=name, color=colors[i])
        plt.plot(np.median(x), 0.5, "o", color=colors[i], markersize=9 - 2 * i)
    plt.xlabel(xlabel)
    plt.ylabel("Накопленная доля")
    plt.title(title)
    plt.xlim(left, right)
    plt.ylim(-0.02, 1.02)
    plt.legend(loc="upper left")
    save(file)


ecdf(samples, "Эмпирические функции A, B и C", "Значение", -4, 4, "samples_ecdf")
ecdf(petals, "Распределение длины лепестка", "Длина лепестка, см", 0, 7.5, "iris_ecdf")
for name in names:
    x = petals[name]
    k = sum(x <= 4)
    print(name, k, k / len(x))

x = petals["versicolor"]
print("Исходные среднее и медиана:", np.mean(x), np.median(x))
boot = bootstrap(x)
boot.to_csv("bootstrap.csv", index=False)
print(boot.describe())

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
values = [np.mean(x), np.median(x)]
edges = np.arange(3.925, 4.626, 0.05)
for i in range(2):
    ax = axes[i]
    ax.hist(boot.iloc[:, i], bins=edges, color="steelblue", edgecolor="white")
    ax.axvline(values[i], color="darkred", label="Исходное значение")
    ax.set_title(["Среднее у versicolor", "Медиана у versicolor"][i])
    ax.set_xlabel("Длина лепестка, см")
    ax.set_ylabel("Число повторов")
    ax.legend(fontsize=8, loc="upper left")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
save("bootstrap")
