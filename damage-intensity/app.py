"""Streamlit dashboard."""
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from prepare import CATEGORY, load_data

st.title("Landslide Damage Intensity Prediction")
st.caption("Academic prototype based on past records (2001-2017). Not a warning system.")

if not Path("model.joblib").exists():
    st.error("First run: python select_model.py")
    st.stop()

model = joblib.load("model.joblib")
df = load_data()

values = {col: st.selectbox(col, sorted(df[col].unique())) for col in CATEGORY}
values["Area_m2"] = st.number_input("Landslide area (square metre)", min_value=1.0, value=150.0)

if st.button("Predict"):
    result = model.predict(pd.DataFrame([values]))[0]
    st.subheader(f"Predicted settlement damage: {result}")
