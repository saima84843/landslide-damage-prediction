"""Decision Tree model."""
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from evaluate import cv_score
from prepare import preprocessor, split_data


def build_model():
    return Pipeline([
        ("prepare", preprocessor()),
        ("model", DecisionTreeClassifier(max_depth=5, class_weight="balanced", random_state=42)),
    ])


if __name__ == "__main__":
    X_train, _, y_train, _, groups = split_data()
    score = cv_score(build_model(), X_train, y_train, groups)
    print("Decision Tree, cross-validation macro F1:", round(score, 3))
