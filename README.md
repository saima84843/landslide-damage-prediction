# A Machine Learning-Based Landslide Damage Intensity Prediction System for Chattogram

**Course:** CSE-466, Python Based Project  
**Submitted to:** Sourav Adhikary, Lecturer, East Delta University

## Project Overview
Landslides are common in the Chattogram region, especially during the monsoon. This academic prototype will use historical landslide records of the Chittagong Hilly Areas to estimate settlement damage intensity and show the result in a simple web dashboard.

**Status:** First working version.

## How to Run
```
pip install -r requirements.txt
python select_model.py
python -m streamlit run app.py
```

## Current Results
Random Forest test accuracy is 43.2% and macro F1 is 0.31. The model is still weak because the data is small and imbalanced.

## Planned Features
- Cleaning and preparation of historical landslide records
- Damage intensity prediction (Low, Medium, High). The dataset also has a "Nil" (no damage) class; the final class setup will be decided before training.
- Comparison of Decision Tree and Random Forest classifiers
- Evaluation with Accuracy, Precision, Recall, F1-Score and Confusion Matrix
- Streamlit web dashboard

## Technologies
- Python
- Pandas, NumPy
- Scikit-learn
- Streamlit
- VS Code, Google Colab or Jupyter Notebook

## Dataset
Rabby, Y. W. and Li, Y. *Landslide Inventory (2001-2017) of Chittagong Hilly Areas, Bangladesh*. Data, 5(1), 4. https://doi.org/10.3390/data5010004 (License: CC-BY)

It has 730 records from Chattogram, Rangamati, Bandarban, Cox's Bazar and Khagrachari. 459 records have a settlement damage label. It has no rainfall or slope column.

## Documents
- [Project Proposal](docs/Project_Proposal_CSE-466.pdf)
- [System Workflow Flowchart](docs/flowchart.md)

## Team
| Name | ID | Section |
|---|---|---|
| Saima Ajim | 233032112 | 05 |
| Kazi Elin Sanjida | 233015912 | 05 |
