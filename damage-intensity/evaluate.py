"""Functions to measure how good a model is."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, classification_report
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score

LABELS = ["Nil", "Low", "Medium", "High"]


def cv_score(model, X, y, groups):
    """Mean macro F1 from 5-fold cross-validation on training data only."""
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(model, X, y, groups=groups, cv=folds, scoring="f1_macro")
    return scores.mean()


def test_report(model, X_test, y_test):
    """Print test results and save the confusion matrix picture."""
    pred = model.predict(X_test)
    print("Accuracy:", round(accuracy_score(y_test, pred), 3))
    print(classification_report(y_test, pred, labels=LABELS, zero_division=0))
    ConfusionMatrixDisplay.from_predictions(y_test, pred, labels=LABELS)
    plt.title("Confusion Matrix (test data)")
    plt.savefig("confusion_matrix.png", dpi=150, bbox_inches="tight")
    plt.close()
