# Adaptive Sustainable Urbanization Index

State-level sustainability analytics for India using UN SDG data — 
built as a multi-page Streamlit dashboard with two scoring approaches.

---

## What this is

India's development data exists across 16 UN SDGs but there's no 
single number that tells you how a state is doing overall. This 
project builds that number — and then builds a smarter version of it.

**Standard index:** Each SDG is min-max normalised and scored with 
adjustable weights. States are ranked by composite score.

**Adaptive index:** Weights are assigned automatically using variance 
across states. SDGs where states differ most get higher weight — 
making the index sensitive to real gaps rather than treating all 
goals equally.

```python
adaptive_weight(SDG) = variance(SDG across states) / total_variance
```

---

## SDGs covered

SDG 1 through SDG 16 — from No Poverty and Zero Hunger to Climate 
Action and Peace & Justice. Composite scores are calculated across 
28 Indian states.

---

## Modules

- **Dashboard** — overview and headline metrics  
- **Data Explorer** — browse and filter raw SDG data  
- **Index Calculation** — weighted scoring with adjustable parameters  
- **State Rankings** — ranked table across all 28 states  
- **State Profile** — deep-dive into individual states  
- **Adaptive Index** — variance-based automatic weighting  
- **Cluster Analysis** — K-Means grouping by development pattern  
- **Policy Impact Simulator** — model what-if policy scenarios  
- **Export Results** — download findings  

---

## Stack

Python · Streamlit · Pandas · Scikit-learn

---

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

Raashika — B.Tech CSE (Data Science), Amity University
