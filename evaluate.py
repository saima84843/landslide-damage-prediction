"""Testing and risk levels."""
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, cross_validate

from prepare import TARGET, blocks, columns

SCORES = ["accuracy", "precision", "recall", "f1", "roc_auc"]
LEVELS = ["Low", "Medium", "High"]


def risk_level(score):
    """Turn a model score (0-1) into Low, Medium or High."""
    return LEVELS[0] if score < 1 / 3 else LEVELS[1] if score < 2 / 3 else LEVELS[2]


def cross_validation(model, df, road=True, spatial=True, repeats=10, cols=None):
    """Average of repeated 5-fold tests. spatial=True tests on unseen 5 km blocks.
    cols: use only these columns (default: all model columns)."""
    results = []
    for seed in range(repeats):
        folds = StratifiedGroupKFold if spatial else StratifiedKFold
        s = cross_validate(model, df[cols or columns(road)], df[TARGET],
                           groups=blocks(df) if spatial else None,
                           cv=folds(5, shuffle=True, random_state=seed), scoring=SCORES)
        results.append([s["test_" + name].mean() for name in SCORES])
    return dict(zip(SCORES, np.mean(results, axis=0).round(3).tolist()))


def unseen_scores(model, df, road=True):
    """Score every point with a model that did not see its 5 km block."""
    X, y = df[columns(road)], df[TARGET]
    scores = np.zeros(len(df))
    folds = StratifiedGroupKFold(5, shuffle=True, random_state=42)
    for train, test in folds.split(X, y, blocks(df)):
        scores[test] = model.fit(X.iloc[train], y.iloc[train]).predict_proba(X.iloc[test])[:, 1]
    return scores
