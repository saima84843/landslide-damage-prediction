# Proposed System Workflow (ML Pipeline)

```mermaid
flowchart TD
    A[Data Collection<br/>Landslide Inventory of Chittagong Hilly Areas] --> B[Data Cleaning and Preparation<br/>Pandas, NumPy]
    B --> C[Feature Selection and Target<br/>Damage Intensity]
    C --> D[Train-Test Split<br/>80% / 20%, check repeated locations]
    D --> E[Model Training<br/>Decision Tree and Random Forest]
    E --> F[Model Evaluation<br/>Accuracy, Precision, Recall, F1, Confusion Matrix]
    F --> G[Select Better Model]
    G --> H[Streamlit Web Dashboard<br/>Predicted Damage Intensity]
```
