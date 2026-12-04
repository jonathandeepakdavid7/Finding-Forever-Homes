# Finding Forever Homes
## Adoption Patterns at the Austin Animal Center

CS7510 — Communication and Presentation for Data Science  
Fall 2026

### Project Overview
This project examines recorded dog and cat shelter outcomes at the Austin Animal Center from 2019 through 2024.

The analysis compares:
- Adoption shares over time
- Adoption shares across animal age groups
- Shelter outcome categories
- Annual outcome volumes

### Dataset
Source: City of Austin, Austin Animal Center Outcomes

The cleaned dataset contains 72,147 known outcome records.

Adoption share is the percentage of known outcomes classified as "Adoption." It is not an individual animal's probability of adoption.

### Project Files
- Animal_Shelter_Analysis.ipynb — Data cleaning, analysis, and visualizations
- animal_shelter_clean.csv — Cleaned dataset
- finding_forever_homes.py — Interactive Streamlit dashboard
- requirements.txt — Required Python libraries
- Four HTML files — Interactive visualizations

### Running the Streamlit Dashboard
Open Terminal in the project folder and run:

    python -m pip install -r requirements.txt
    python -m streamlit run finding_forever_homes.py

Streamlit will provide a local browser address, usually http://localhost:8501.

### Limitations
The dataset contains recorded shelter outcomes, not necessarily unique animals. The analysis identifies patterns but does not establish their causes.

### Final Project Expansion

The final project extends the original analysis with additional visualizations examining:

- Monthly adoption patterns
- Breed-related adoption differences
- Sex and reproductive-status categories
- Adoption counts across age groups

### Classification Model

A logistic regression model was trained on 2019–2023 records and evaluated on 2024 records.

Features:
- Animal Type
- Age Group
- Breed

Results:
- Model accuracy: 61.55%
- Majority-class baseline accuracy: 64.79%
- Balanced accuracy: 56.99%
- F1 score: 70.93%

Permutation importance identified Age Group as the strongest contributor among the three modeled features, followed by Breed and Animal Type.

The model performed below the majority-class accuracy baseline. Its findings are exploratory and should not be interpreted as reliable predictions of individual animals' future adoption outcomes.

The Streamlit dashboard includes the exploratory visualizations, model performance metrics, confusion matrix, and feature-importance chart.
