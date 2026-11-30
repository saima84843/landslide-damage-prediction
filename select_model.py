"""Compare the models, then save the best one for the app. Takes a few minutes."""
from pathlib import Path

import joblib
import matplotlib
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay

import train_dt
import train_rf
from evaluate import LEVELS, cross_validation, risk_level, unseen_scores
from prepare import TARGET, columns, load_data

matplotlib.use("Agg")


def main():
    df = load_data()
    print("Points:", len(df), df[TARGET].value_counts().to_dict())
    Path("results").mkdir(exist_ok=True)

    candidates = {"Decision Tree": train_dt, "Random Forest": train_rf}
    rows = []
    for name, module in candidates.items():
        for road in (True, False):
            for spatial in (True, False):
                print("Testing", name, "road" if road else "no road",
                      "spatial" if spatial else "random", flush=True)
                score = cross_validation(module.build_model(road), df, road, spatial)
                rows.append({"model": name, "road_distance": "yes" if road else "no",
                             "test": "spatial" if spatial else "random", **score})
    table = pd.DataFrame(rows)
    table.to_csv("results/metrics.csv", index=False)
    print("\n" + table.to_string(index=False))

    main_rows = table[(table.road_distance == "yes") & (table.test == "spatial")]
    best = main_rows.loc[main_rows.accuracy.idxmax(), "model"]
    print("\nBest model:", best)
    model = candidates[best].build_model()

    df["score"] = unseen_scores(model, df)
    df["level"] = df.score.apply(risk_level)
    df[["point_id", "lat", "lon", TARGET, "score", "level"]].to_csv(
        "results/point_risk.csv", index=False)
    summary = df.groupby("level")[TARGET].agg(points="size", landslides="sum").reindex(LEVELS)
    summary["landslide_share"] = (summary.landslides / summary.points).round(3)
    summary.to_csv("results/level_summary.csv")
    print("\nRecorded landslides in each level (unseen blocks):\n", summary)

    plot = ConfusionMatrixDisplay.from_predictions(
        df[TARGET], (df.score >= 0.5).astype(int),
        display_labels=["No record", "Landslide"], colorbar=False)
    plot.figure_.savefig("results/confusion_matrix.png", dpi=150, bbox_inches="tight")

    joblib.dump(model.fit(df[columns()], df[TARGET]), "model.joblib")
    print("\nSaved model.joblib and the results folder")


if __name__ == "__main__":
    main()
