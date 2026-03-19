import streamlit as st

st.set_page_config(page_title="Methodology", page_icon="📚")

st.title("Research Methodology")

st.markdown("""
### Objective
To develop an **Adaptive Sustainable Urbanization Index (ASUI)** using SDG indicators.

### Data Sources
The analysis uses SDG datasets including:

- SDG 6 – Clean Water
- SDG 7 – Clean Energy
- SDG 11 – Sustainable Cities
- SDG 12 – Responsible Consumption
- SDG 13 – Climate Action
- Composite SDG Score

### Methodology Steps

1. Data Collection  
2. Data Cleaning and Preprocessing  
3. Indicator Selection  
4. Index Construction using weighted aggregation  
5. Adaptive Weighting using variance-based weighting  
6. State Clustering using K-Means  

### Machine Learning Component
K-Means clustering groups states into sustainability categories.

### Output
The platform provides:

- Sustainability rankings
- State-level profiles
- Adaptive sustainability index
- Clustering analysis
""")