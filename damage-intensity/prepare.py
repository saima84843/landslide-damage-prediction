"""Load the clean data and split it into training and test sets."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import OneHotEncoder

DATA = "data/landslide_clean_459.csv"
CATEGORY = ["District", "Fail_Type", "Water_Cont", "Material", "Trigger"]
NUMBER = ["Area_m2"]
TARGET = "Damage_Intensity"


def load_data():
    return pd.read_csv(DATA, encoding="utf-8-sig")


def split_data():
    """About 80/20 split. One location never appears in both sets."""
    df = load_data()
    X, y, groups = df[CATEGORY + NUMBER], df[TARGET], df["Location"]
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    train, test = next(splitter.split(X, y, groups))
    return (X.iloc[train], X.iloc[test], y.iloc[train], y.iloc[test],
            groups.iloc[train])


def preprocessor():
    """Text columns become 0/1 columns; missing area gets the training median."""
    return ColumnTransformer([
        ("category", OneHotEncoder(handle_unknown="ignore"), CATEGORY),
        ("number", SimpleImputer(strategy="median"), NUMBER),
    ])


if __name__ == "__main__":
    X_train, X_test, y_train, y_test, _ = split_data()
    print("Train rows:", len(X_train), " Test rows:", len(X_test))
    print("\nTrain classes:\n", y_train.value_counts(), sep="")
    print("\nTest classes:\n", y_test.value_counts(), sep="")
