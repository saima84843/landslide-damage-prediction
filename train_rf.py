"""Random Forest model."""
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from evaluate import cross_validation
from prepare import load_data, preprocessor


def build_model(road=True):
    return Pipeline([
        ("prepare", preprocessor(road)),
        ("model", RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                         random_state=42, n_jobs=-1))])


if __name__ == "__main__":
    print(cross_validation(build_model(), load_data()))
