"""Tables and graphs for the report. Run select_model.py and baselines.py first.
Run:  python make_figures.py      Output: results/figures/*.png, results/sample_records.csv,
                                           results/dataset_summary.csv
"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

import train_dt
import train_rf
from evaluate import LEVELS, unseen_scores
from prepare import CATEGORY, NUMBER, ROAD, TARGET, columns, load_data

matplotlib.use("Agg")
FIGURES = Path("results/figures")
GREEN, ORANGE = "#2f8a63", "#d9822b"
LEVEL_COLOURS = {"Low": "#2e9d4f", "Medium": "#f2c200", "High": "#d7301f"}


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES / name, dpi=150)
    plt.close(fig)
    print("Saved", name)


def dataset_tables(df):
    """Sample records and the numbers about the data."""
    show = ["point_id", "lat", "lon", "landslide", "elevation", "slope", "rain_annual_mean",
            "ndvi", "river_distance", "road_distance", "landform", "soil_texture"]
    sample = pd.concat([df[df[TARGET] == 1].head(5), df[df[TARGET] == 0].head(5)])[show]
    sample.round(3).to_csv("results/sample_records.csv", index=False)
    summary = pd.DataFrame([
        ("Data instances (points)", len(df)),
        ("Landslide points (target = 1)", int((df[TARGET] == 1).sum())),
        ("Other points (target = 0)", int((df[TARGET] == 0).sum())),
        ("Features (factors)", len(NUMBER) - 2 + 1 + len(CATEGORY) + 1),
        ("Model input columns", len(columns())),
        ("Numeric columns", len(NUMBER) + len(ROAD)),
        ("Category columns", len(CATEGORY))], columns=["item", "value"])
    summary.to_csv("results/dataset_summary.csv", index=False)
    print(summary.to_string(index=False))


def class_balance(df):
    counts = df[TARGET].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(4.5, 3.5))
    bars = ax.bar(["Other (0)", "Landslide (1)"], counts.values, color=[ORANGE, GREEN])
    ax.bar_label(bars)
    ax.set_ylabel("Number of points")
    ax.set_title("Target variable")
    save(fig, "class_balance.png")


def feature_importance():
    df = load_data()
    model = train_rf.build_model(True).fit(df[columns()], df[TARGET])
    names = model[:-1].get_feature_names_out()
    names = [name.split("__", 1)[-1] for name in names]
    top = pd.Series(model[-1].feature_importances_, index=names).sort_values().tail(15)
    fig, ax = plt.subplots(figsize=(6.5, 5))
    ax.barh(top.index, top.values, color=GREEN)
    ax.set_xlabel("Importance (Random Forest, trained on all points)")
    ax.set_title("Top 15 features")
    save(fig, "feature_importance.png")


def roc(df):
    fig, ax = plt.subplots(figsize=(5.5, 5))
    for label, model, road in [("Random Forest, with road", train_rf.build_model(True), True),
                               ("Random Forest, no road", train_rf.build_model(False), False),
                               ("Decision Tree, with road", train_dt.build_model(True), True)]:
        score = unseen_scores(model, df, road)
        fpr, tpr, _ = roc_curve(df[TARGET], score)
        ax.plot(fpr, tpr, label=f"{label} (AUC {roc_auc_score(df[TARGET], score):.2f})")
    ax.plot([0, 1], [0, 1], "--", color="grey", label="Guessing")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate")
    ax.set_title("ROC curves (unseen 5 km blocks)")
    ax.legend(loc="lower right", fontsize=8)
    save(fig, "roc_curve.png")


def model_comparison():
    table = pd.read_csv("results/metrics.csv")
    table = table[table.test == "spatial"]
    table["name"] = table.model + "\n" + np.where(table.road_distance == "yes", "with road", "no road")
    measures = ["accuracy", "precision", "recall", "f1", "roc_auc"]
    fig, ax = plt.subplots(figsize=(8, 4))
    width = 0.16
    for i, measure in enumerate(measures):
        bars = ax.bar(np.arange(len(table)) + i * width, table[measure], width, label=measure)
        ax.bar_label(bars, fmt="%.2f", fontsize=6, rotation=90, padding=2)
    ax.set_xticks(np.arange(len(table)) + 2 * width, table.name, fontsize=8)
    ax.set_ylim(0, 1.05)
    ax.set_title("Models on unseen 5 km blocks (average of 10 repeats of 5-fold testing)")
    ax.legend(ncol=5, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.18))
    save(fig, "model_comparison.png")


def levels():
    table = pd.read_csv("results/level_summary.csv").set_index("level").reindex(LEVELS)
    fig, ax = plt.subplots(figsize=(5, 3.8))
    bars = ax.bar(table.index, table.landslide_share * 100,
                  color=[LEVEL_COLOURS[level] for level in table.index])
    ax.bar_label(bars, labels=[f"{share:.0%}\n({n} points)" for share, n in
                               zip(table.landslide_share, table.points)])
    ax.set_ylim(0, 110)
    ax.set_ylabel("Recorded landslide points in the level (%)")
    ax.set_title("Low, Medium and High (unseen blocks)")
    save(fig, "levels.png")


def feature_groups(df):
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.8))
    for ax, name, log in [(axes[0], "slope", False), (axes[1], "road_distance", True)]:
        data = [df.loc[df[TARGET] == 0, name].dropna(), df.loc[df[TARGET] == 1, name].dropna()]
        ax.boxplot(data, tick_labels=["Other", "Landslide"], showfliers=False)
        ax.set_title(name)
        if log:
            ax.set_yscale("log")
    save(fig, "slope_and_road.png")


def learning_curve():
    path = Path("results/learning_curve.csv")
    if not path.exists():
        print("Skipped learning curve: run baselines.py first")
        return
    table = pd.read_csv(path)
    fig, ax = plt.subplots(figsize=(5, 3.8))
    ax.plot(table.training_share * 100, table.accuracy, "o-", color=GREEN)
    ax.set_xlabel("Share of training points used (%)")
    ax.set_ylabel("Accuracy on unseen blocks")
    ax.set_title("Learning curve (Random Forest)")
    save(fig, "learning_curve.png")


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    df = load_data()
    dataset_tables(df)
    class_balance(df)
    feature_groups(df)
    feature_importance()
    roc(df)
    model_comparison()
    levels()
    learning_curve()


if __name__ == "__main__":
    main()
