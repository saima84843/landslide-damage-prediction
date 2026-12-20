"""Simple comparisons for the Random Forest and a learning curve.
Same data, same 5 km block testing (5-fold, 10 repeats; the learning curve uses 5 repeats).
Run:  python baselines.py      Output: results/baselines.csv and results/learning_curve.csv
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import train_rf
from evaluate import cross_validation
from prepare import ROAD, TARGET, blocks, columns, load_data, preprocessor


def models():
    """name: (model, columns)"""
    return {
        "Always the larger class": (DummyClassifier(strategy="most_frequent"), columns()),
        "Road distance only (Random Forest)": (Pipeline([
            ("fill", SimpleImputer(strategy="median")),
            ("model", RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                             random_state=42, n_jobs=-1))]), ROAD),
        "Logistic Regression": (Pipeline([
            ("prepare", preprocessor(True)),
            ("scale", StandardScaler(with_mean=False)),
            ("model", LogisticRegression(max_iter=3000))]), columns()),
        "Random Forest (final model)": (train_rf.build_model(True), columns())}


def learning_curve(df, repeats=5, fractions=(0.25, 0.5, 0.75, 1.0)):
    """Accuracy on unseen blocks when the model sees only part of the training points."""
    X, y, groups = df[columns()], df[TARGET], blocks(df)
    rows = []
    for fraction in fractions:
        scores = []
        for seed in range(repeats):
            rng = np.random.default_rng(seed)
            folds = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
            for train, test in folds.split(X, y, groups):
                keep = rng.choice(train, size=int(len(train) * fraction), replace=False)
                model = train_rf.build_model(True).fit(X.iloc[keep], y.iloc[keep])
                scores.append(accuracy_score(y.iloc[test], model.predict(X.iloc[test])))
        rows.append({"training_share": fraction, "accuracy": round(float(np.mean(scores)), 3)})
    return pd.DataFrame(rows)


def main():
    warnings.filterwarnings("ignore")  # precision is undefined when a model never says landslide
    df = load_data()
    rows = []
    for name, (model, cols) in models().items():
        print("Testing", name, flush=True)
        rows.append({"model": name, **cross_validation(model, df, cols=cols)})
    table = pd.DataFrame(rows)
    table.to_csv("results/baselines.csv", index=False)
    print("\n" + table.to_string(index=False))
    print("\nLearning curve", flush=True)
    curve = learning_curve(df)
    curve.to_csv("results/learning_curve.csv", index=False)
    print(curve.to_string(index=False))


if __name__ == "__main__":
    main()
