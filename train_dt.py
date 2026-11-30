"""Decision Tree model."""
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from evaluate import cross_validation
from prepare import load_data, preprocessor


def build_model(road=True):
    return Pipeline([
        ("prepare", preprocessor(road)),
        ("model", DecisionTreeClassifier(max_depth=5, random_state=42))])


if __name__ == "__main__":
    print(cross_validation(build_model(), load_data()))
