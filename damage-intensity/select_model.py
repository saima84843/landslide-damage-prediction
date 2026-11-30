"""Compare both models, test the better one once, and save it."""
import joblib

import train_dt
import train_rf
from evaluate import cv_score, test_report
from prepare import split_data

X_train, X_test, y_train, y_test, groups = split_data()
models = {"Decision Tree": train_dt.build_model(), "Random Forest": train_rf.build_model()}

scores = {}
for name, model in models.items():
    scores[name] = cv_score(model, X_train, y_train, groups)
    print(name, "cross-validation macro F1:", round(scores[name], 3))

best_name = max(scores, key=scores.get)
best = models[best_name].fit(X_train, y_train)
print("\nSelected model:", best_name)
test_report(best, X_test, y_test)
joblib.dump(best, "model.joblib")
print("Saved model.joblib and confusion_matrix.png")
