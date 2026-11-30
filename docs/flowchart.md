# Workflow

```mermaid
flowchart TD
    A[Landslide inventory] --> B[Landslide and non-landslide points]
    B --> C[Features from Earth Engine and OpenStreetMap]
    C --> D[Remove water and no-data points]
    D --> E[Decision Tree and Random Forest]
    E --> F[Spatial block testing]
    F --> G[Best model]
    G --> H[Low / Medium / High]
    H --> I[Streamlit dashboard and map]
```
