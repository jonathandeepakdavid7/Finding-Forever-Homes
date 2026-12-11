# Finding Forever Homes
## Adoption Patterns at the Austin Animal Center

CS7510 — Communication and Presentation for Data Science  
Fall 2026

### Project Overview

This project examines recorded dog and cat shelter outcomes at the Austin Animal Center from 2019 through 2024.

The analysis investigates:

- Adoption shares over time
- Adoption shares across animal age groups
- Differences between shelter outcome categories
- Annual outcome volumes
- Monthly adoption patterns
- Breed-related adoption differences
- Sex and reproductive-status categories
- Classification model performance

An interactive Streamlit dashboard allows users to explore these patterns by selecting different years and animal types.

### Live Dashboard

The interactive Streamlit dashboard is available here:

https://finding-forever-homes-gcxd65pmujxwzuqrbhxycq.streamlit.app/

### Data Source

The dataset was obtained from the City of Austin Open Data Portal:

https://data.austintexas.gov/d/9t4d-g238

The project includes the cleaned dataset, `animal_shelter_clean.csv`, for reproducing the analysis and dashboard.

### Dataset

**Source:** City of Austin, Austin Animal Center Outcomes

The cleaned dataset contains **72,147 known outcome records**, including **41,157 recorded adoptions**.

Adoption share is the percentage of known outcomes classified as "Adoption." It is not an individual animal's probability of adoption.

The analysis focuses on dog and cat outcomes recorded from 2019 through 2024.

### Project Files

- `Animal_Shelter_Analysis.ipynb` — Data cleaning, exploratory analysis, classification models, and evaluation
- `animal_shelter_clean.csv` — Cleaned dataset
- `finding_forever_homes.py` — Interactive Streamlit dashboard
- `requirements.txt` — Required Python libraries
- Four HTML files — Interactive visualizations
- `model_results.json` — Original Logistic Regression evaluation results
- `model_comparison.json` — Classification model comparison results

### Running the Streamlit Dashboard

Open Terminal in the project folder and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run finding_forever_homes.py
```

Streamlit will provide a local browser address, usually <http://localhost:8501>.

### Exploratory Data Analysis

The final project expands the original analysis with interactive visualizations examining:

- Adoption counts and shares over time
- Monthly adoption patterns
- Age-related adoption differences
- Breed-related adoption differences
- Sex and reproductive-status categories
- Different shelter outcomes for dogs and cats

The visualizations allow users to investigate historical patterns without modifying the underlying Python code.

### Classification Models and Methodology

Three classification models were evaluated to investigate whether nonlinear approaches improve classification performance:

1. Logistic Regression
2. Decision Tree
3. Random Forest

An always-adoption baseline was included for comparison.

**Input features:** Animal Type, Age Group, and Breed.

Categorical features were converted into numerical indicators using `OneHotEncoder` and `ColumnTransformer`.

All models used the same training and testing periods:

- **Training:** 2019–2023 (60,912 records)
- **Testing:** 2024 (11,235 records)

Sex upon Outcome was excluded because reproductive status measured at exit could introduce information leakage.

### Model Performance Comparison

All results below were calculated using the fixed 2024 test dataset.

| Model | Accuracy | Balanced Accuracy | F1 Score |
|---|---:|---:|---:|
| Always-Adoption Baseline | 64.79% | 50.00% | 78.63% |
| Logistic Regression | 61.55% | 56.99% | 70.93% |
| Decision Tree | 61.89% | 56.28% | 71.89% |
| Random Forest | 64.99% | 51.22% | 78.35% |

**Key findings:**

Random Forest achieved the highest overall accuracy (64.99%), slightly exceeding the always-adoption baseline (64.79%). However, Random Forest correctly identified 97.79% of adoption outcomes but only 4.65% of other outcomes, indicating a strong tendency to classify records as adoption.

Logistic Regression achieved the highest balanced accuracy (56.99%) and provided better recognition of both outcome classes than the tested tree-based models.

These results show that a nonlinear model does not necessarily improve balanced classification performance and that overall accuracy alone can be misleading.

### Feature Importance

Permutation importance was calculated for the original Logistic Regression model using balanced accuracy. The three selected features ranked as follows:

- Age Group: 4.70 percentage points
- Breed: 2.66 percentage points
- Animal Type: 0.54 percentage points

These values represent decreases in balanced accuracy when features were shuffled. They do not establish causal effects or measure changes in adoption probability.

### Limitations and Future Improvements

The dataset contains recorded shelter outcomes, not necessarily unique animals. The analysis identifies historical patterns and associations but does not establish their causes.

The classification models use only three selected animal characteristics. Detailed breed categories and differences in outcome frequencies may limit predictive performance.

Although multiple classification methods were compared, none demonstrated strong performance across both outcome classes. Further work could investigate additional appropriate predictors, hyperparameter tuning, and approaches to class imbalance.

The models are exploratory and should not be used to predict individual animals' future adoption outcomes.

The Streamlit dashboard includes exploratory visualizations, a model performance comparison, and the original Logistic Regression confusion matrix and feature-importance chart.

## AI Use and Disclosure

I used OpenAI's ChatGPT to assist with planning, Python code development, debugging, Streamlit dashboard design, Plotly visualizations, model comparisons, and reviewing the final report.

AI assistance was used in portions of `Animal_Shelter_Analysis.ipynb` and `finding_forever_homes.py`, including data preparation, classification models, and evaluation. ChatGPT also helped improve the organization and clarity of the project's documentation.

I reviewed the code, tested the notebook and Streamlit application, checked the calculations and visualizations, and made decisions about the analysis and presentation. I remain responsible for the project's findings, interpretations, and final submitted work.
