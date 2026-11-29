"""Random Forest model."""
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier

from evaluate import cv_score
from prepare import preprocessor, split_data


def build_model():
    return Pipeline([
        ("prepare", preprocessor()),
        ("model", RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=42)),
    ])


if __name__ == "__main__":
    X_train, _, y_train, _, groups = split_data()
    score = cv_score(build_model(), X_train, y_train, groups)
    print("Random Forest, cross-validation macro F1:", round(score, 3))
