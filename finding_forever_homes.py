import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

# 1. App setup and data loading
# Configure the Streamlit application
st.set_page_config(
    page_title="Finding Forever Homes",
    page_icon="🐾",
    layout="wide"
)

# Load the cleaned animal shelter dataset
@st.cache_data
def load_data():
    data_path = Path(__file__).with_name("animal_shelter_clean.csv")

    data = pd.read_csv(
        data_path,
        parse_dates=["Outcome Date"]
    )

    data["Year"] = data["Outcome Date"].dt.year

    data["Is Adoption"] = (
        data["Outcome Type Clean"] == "Adoption"
    )

    return data


df = load_data()

# 2. Introduction and interactive filters
# Application introduction
st.title("🐾 Finding Forever Homes")
st.subheader("Adoption Patterns at the Austin Animal Center")

st.write(
    "Explore how recorded adoption outcomes differed "
    "between dogs and cats from 2019 through 2024."
)

st.info(
    "Adoption share represents the percentage of known "
    "shelter outcomes classified as Adoption. "
    "It does not represent an individual animal's "
    "probability of being adopted."
)

# Interactive sidebar filters
st.sidebar.header("Explore the Data")

year_range = st.sidebar.slider(
    "Select years",
    min_value=2019,
    max_value=2024,
    value=(2019, 2024)
)

animal_selection = st.sidebar.multiselect(
    "Select animal types",
    options=["Cat", "Dog"],
    default=["Cat", "Dog"]
)

# Apply filters
filtered_df = df[
    df["Year"].between(*year_range) &
    df["Animal Type"].isin(animal_selection)
].copy()

if filtered_df.empty:
    st.warning("Please select at least one animal type.")
    st.stop()

# 3. Overview and central finding
# Display summary metrics
st.header("Shelter Outcomes Overview")

col1, col2, col3 = st.columns(3)

total_outcomes = len(filtered_df)
total_adoptions = filtered_df["Is Adoption"].sum()

adoption_share = (
    total_adoptions / total_outcomes * 100
)

col1.metric("Known Outcomes", f"{total_outcomes:,}")
col2.metric("Adoptions", f"{total_adoptions:,}")
col3.metric("Adoption Share", f"{adoption_share:.2f}%")

# Put the most important verified comparison near the beginning of the story.
# Use the current filters so the text never contradicts the charts.
st.subheader("The Story Behind the Numbers")

story_summary = (
    filtered_df.groupby("Year")
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
    .sort_values("Year")
)
story_summary["Adoption Share"] = (
    story_summary["Adoptions"] / story_summary["Known_Outcomes"] * 100
)

if len(story_summary) >= 2:
    first = story_summary.iloc[0]
    last = story_summary.iloc[-1]
    share_change = last["Adoption Share"] - first["Adoption Share"]
    count_change = int(last["Adoptions"] - first["Adoptions"])

    st.write(
        f"**Key finding ({int(first['Year'])}–{int(last['Year'])}):** "
        f"Adoption share moved from {first['Adoption Share']:.2f}% "
        f"to {last['Adoption Share']:.2f}% "
        f"({share_change:+.2f} percentage points). "
        f"Recorded adoptions changed from {int(first['Adoptions']):,} "
        f"to {int(last['Adoptions']):,} "
        f"({count_change:+,} outcomes)."
    )

    if share_change > 0 and count_change < 0:
        st.write(
            "**Why it matters:** A larger share of recorded outcomes were "
            "adoptions even though the number of adoptions fell. "
            "Shelter supporters should consider counts and percentages together "
            "before drawing conclusions."
        )
    else:
        st.write(
            "**Why it matters:** Comparing the percentage and number of "
            "adoptions shows whether the two measures tell the same story. "
            "Both are useful context for shelter volunteers and supporters."
        )
else:
    only_year = int(story_summary.iloc[0]["Year"])
    st.write(
        f"**{only_year} snapshot:** "
        f"{total_adoptions:,} of {total_outcomes:,} recorded known outcomes "
        f"were adoptions ({adoption_share:.2f}%). "
        "Select multiple years to explore how this changed over time."
    )


# 4. Adoption-share trends over time
# Calculate annual adoption shares
st.header("How Have Adoption Shares Changed Over Time?")

annual = (
    filtered_df.groupby(["Year", "Animal Type"])
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
)

annual["Adoption Share (%)"] = (
    annual["Adoptions"] /
    annual["Known_Outcomes"] * 100
)

# Create the interactive Plotly chart
fig = px.line(
    annual,
    x="Year",
    y="Adoption Share (%)",
    color="Animal Type",
    markers=True,
    color_discrete_map={
        "Dog": "#3978A8",
        "Cat": "#D58E47"
    },
    custom_data=["Adoptions", "Known_Outcomes"]
)

fig.update_traces(
    hovertemplate=(
        "Year: %{x}<br>"
        "Adoption share: %{y:.2f}%<br>"
        "Adoptions: %{customdata[0]:,}<br>"
        "Known outcomes: %{customdata[1]:,}"
        "<extra>%{fullData.name}</extra>"
    )
)

fig.update_layout(
    template="plotly_white",
    height=480,
    xaxis_title="Year",
    yaxis_title="Adoption Share (%)",
    legend_title_text="Animal Type"
)

# Show only years included in the selected data
fig.update_xaxes(
    tickmode="array",
    tickvals=sorted(annual["Year"].unique()),
    range=[
        annual["Year"].min() - 0.5,
        annual["Year"].max() + 0.5
    ]
)

fig.update_yaxes(range=[0, 100], ticksuffix="%")

st.plotly_chart(fig, use_container_width=True)

# 5. Adoption shares by age group

st.divider()

st.header("How Does Adoption Share Differ by Age?")

st.write(
    "Compare recorded adoption shares across four age groups "
    "for dogs and cats. The chart responds to the selected "
    "year range and animal types."
)

# Define the age-group order
age_order = [
    "Under 1 year",
    "1–2 years",
    "3–6 years",
    "7+ years"
]

# Exclude invalid ages only from this comparison
age_filtered = filtered_df.dropna(
    subset=["Age Group"]
).copy()

# Calculate adoption shares by age group
age_summary = (
    age_filtered
    .groupby(["Animal Type", "Age Group"])
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
)

age_summary["Adoption Share (%)"] = (
    age_summary["Adoptions"] /
    age_summary["Known_Outcomes"] * 100
)

# Create the interactive grouped bar chart
fig_age = px.bar(
    age_summary,
    x="Age Group",
    y="Adoption Share (%)",
    color="Animal Type",
    barmode="group",
    category_orders={"Age Group": age_order},
    color_discrete_map={
        "Dog": "#3978A8",
        "Cat": "#D58E47"
    },
    text="Adoption Share (%)",
    custom_data=["Known_Outcomes", "Adoptions"]
)

# Add percentage labels and hover information
fig_age.update_traces(
    texttemplate="%{text:.1f}%",
    textposition="outside",
    hovertemplate=(
        "Age group: %{x}<br>"
        "Adoption share: %{y:.2f}%<br>"
        "Known outcomes: %{customdata[0]:,}<br>"
        "Adoptions: %{customdata[1]:,}"
        "<extra>%{fullData.name}</extra>"
    )
)

# Improve readability
fig_age.update_layout(
    template="plotly_white",
    font=dict(size=15),
    height=500,
    xaxis_title="Age Group",
    yaxis_title="Adoption Share (%)",
    legend_title_text="Animal Type"
)

fig_age.update_yaxes(
    range=[0, 100],
    ticksuffix="%"
)

st.plotly_chart(fig_age, use_container_width=True)

# Explain age-data limitations
excluded_ages = len(filtered_df) - len(age_filtered)

st.caption(
    f"Age comparison uses {len(age_filtered):,} records "
    f"with valid ages. {excluded_ages:,} records with "
    f"invalid or missing ages are excluded from this chart."
)

# 6. Recorded outcome categories

st.divider()

st.header("How Do Shelter Outcomes Differ Between Dogs and Cats?")

st.write(
    "Adoption is only one type of shelter outcome. "
    "This chart compares the distribution of adoptions, "
    "transfers, returns to owners, and other outcomes "
    "for the selected animals and years."
)

# Group less common outcomes for readability
main_categories = [
    "Adoption",
    "Transfer",
    "Return to Owner"
]

outcome_filtered = filtered_df.copy()

outcome_filtered["Outcome Category"] = (
    outcome_filtered["Outcome Type Clean"].where(
        outcome_filtered["Outcome Type Clean"].isin(
            main_categories
        ),
        "Other Recorded Outcomes"
    )
)

# Calculate outcome counts
outcome_app_summary = (
    outcome_filtered
    .groupby(["Animal Type", "Outcome Category"])
    .size()
    .reset_index(name="Outcome Count")
)

# Calculate total outcomes for each animal type
outcome_app_summary["Total Outcomes"] = (
    outcome_app_summary
    .groupby("Animal Type")["Outcome Count"]
    .transform("sum")
)

# Calculate percentages
outcome_app_summary["Outcome Share (%)"] = (
    outcome_app_summary["Outcome Count"] /
    outcome_app_summary["Total Outcomes"] * 100
)

# Create the interactive chart
fig_outcome_app = px.bar(
    outcome_app_summary,
    x="Outcome Share (%)",
    y="Animal Type",
    color="Outcome Category",
    orientation="h",
    title="Distribution of Shelter Outcomes",
    category_orders={
        "Animal Type": ["Dog", "Cat"],
        "Outcome Category": [
            "Adoption",
            "Transfer",
            "Return to Owner",
            "Other Recorded Outcomes"
        ]
    },
    color_discrete_map={
        "Adoption": "#2E7D32",
        "Transfer": "#7E57C2",
        "Return to Owner": "#E69F00",
        "Other Recorded Outcomes": "#9E9E9E"
    },
    custom_data=["Outcome Count", "Total Outcomes"]
)

# Add hover information
fig_outcome_app.update_traces(
    hovertemplate=(
        "Share: %{x:.2f}%<br>"
        "Outcome count: %{customdata[0]:,}<br>"
        "Total known outcomes: %{customdata[1]:,}"
        "<extra>%{fullData.name}</extra>"
    )
)

# Improve appearance
fig_outcome_app.update_layout(
    template="plotly_white",
    barmode="stack",
    font=dict(size=15),
    height=450,
    xaxis_title="Share of Known Outcomes (%)",
    yaxis_title="Animal Type",
    legend_title_text="Outcome Category"
)

fig_outcome_app.update_xaxes(
    range=[0, 100],
    dtick=20,
    ticksuffix="%"
)

st.plotly_chart(
    fig_outcome_app,
    use_container_width=True
)

st.caption(
    "Less frequent outcome categories are grouped as "
    "'Other Recorded Outcomes' for readability. "
    "Percentages are calculated separately for each "
    "animal type using known outcomes."
)

# 7. Annual outcome volume (counts)

st.divider()

st.header("How Has Shelter Outcome Volume Changed Over Time?")

st.write(
    "Adoption percentages tell only part of the story. "
    "This chart shows how many known dog and cat outcomes "
    "were recorded each year. Comparing counts with adoption "
    "shares helps us avoid misleading conclusions."
)

# Calculate annual outcome counts and adoptions
annual_volume_app = (
    filtered_df
    .groupby(["Year", "Animal Type"])
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
)

annual_volume_app = annual_volume_app.rename(
    columns={"Known_Outcomes": "Known Outcomes"}
)

# Create grouped bar chart
fig_volume_app = px.bar(
    annual_volume_app,
    x="Year",
    y="Known Outcomes",
    color="Animal Type",
    barmode="group",
    title="Annual Shelter Outcome Volume (2019–2024)",
    color_discrete_map={
        "Dog": "#3978A8",
        "Cat": "#D58E47"
    },
    text="Known Outcomes",
    custom_data=["Adoptions"]
)

# Improve hover information and labels
fig_volume_app.update_traces(
    texttemplate="%{text:,}",
    textposition="outside",
    hovertemplate=(
        "Year: %{x}<br>"
        "Known outcomes: %{y:,}<br>"
        "Adoptions: %{customdata[0]:,}"
        "<extra>%{fullData.name}</extra>"
    )
)

# Improve appearance
fig_volume_app.update_layout(
    template="plotly_white",
    font=dict(size=15),
    height=520,
    xaxis_title="Year",
    yaxis_title="Number of Known Outcome Records",
    legend_title_text="Animal Type",
    bargap=0.2
)

fig_volume_app.update_xaxes(
    tickmode="array",
    tickvals=sorted(annual_volume_app["Year"].unique()),
    range=[
        annual_volume_app["Year"].min() - 0.5,
        annual_volume_app["Year"].max() + 0.5
    ]
)
fig_volume_app.update_yaxes(
    rangemode="tozero",
    tickformat=","
)

st.plotly_chart(
    fig_volume_app,
    use_container_width=True
)

st.caption(
    "Counts represent recorded shelter outcomes, "
    "not necessarily unique animals. The chart responds "
    "to the selected years and animal types."
)

# 8. Monthly adoption patterns

st.divider()
st.header("Do Adoption Shares Vary by Month?")

st.write(
    "Explore monthly adoption patterns for dogs and cats. "
    "Percentages are calculated from known outcomes "
    "recorded in each month across the selected years."
)

# Count outcomes and adoptions by month and animal type
monthly_summary = (
    filtered_df
    .groupby(["Month", "Animal Type"])
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
)

# Calculate the adoption percentage for each group
monthly_summary["Adoption Share (%)"] = (
    monthly_summary["Adoptions"]
    / monthly_summary["Known_Outcomes"] * 100
)

# Create an interactive line chart
fig_month = px.line(
    monthly_summary,
    x="Month",
    y="Adoption Share (%)",
    color="Animal Type",
    markers=True,
    color_discrete_map={
        "Dog": "#3978A8",
        "Cat": "#D58E47"
    },
    custom_data=["Known_Outcomes", "Adoptions"]
)

fig_month.update_traces(
    hovertemplate=(
        "Month number: %{x}<br>"
        "Adoption share: %{y:.2f}%<br>"
        "Known outcomes: %{customdata[0]:,}<br>"
        "Adoptions: %{customdata[1]:,}"
        "<extra>%{fullData.name}</extra>"
    )
)

fig_month.update_xaxes(
    tickmode="array",
    tickvals=list(range(1, 13)),
    ticktext=[
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ],
    title="Month"
)

fig_month.update_yaxes(
    range=[0, 100],
    ticksuffix="%",
    title="Adoption Share (%)"
)

fig_month.update_layout(
    template="plotly_white",
    height=480,
    legend_title_text="Animal Type"
)

st.plotly_chart(fig_month, use_container_width=True)

st.caption(
    "Monthly percentages combine records across the "
    "selected years. These patterns do not establish "
    "that season causes a particular outcome."
)

# 9. Adoption patterns by sex upon outcome

st.divider()
st.header("How Do Adoption Shares Differ by Sex and Reproductive Status?")

st.write(
    "Compare recorded adoption shares across sex and "
    "reproductive-status categories for dogs and cats."
)

# Summarize outcomes and adoptions for each category
sex_summary = (
    filtered_df
    .groupby(["Sex upon Outcome", "Animal Type"])
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
)

# Calculate adoption percentages
sex_summary["Adoption Share (%)"] = (
    sex_summary["Adoptions"]
    / sex_summary["Known_Outcomes"] * 100
)

# Create a grouped bar chart
fig_sex = px.bar(
    sex_summary,
    x="Sex upon Outcome",
    y="Adoption Share (%)",
    color="Animal Type",
    barmode="group",
    color_discrete_map={
        "Dog": "#3978A8",
        "Cat": "#D58E47"
    },
    category_orders={
        "Sex upon Outcome": [
            "Neutered Male",
            "Spayed Female",
            "Intact Male",
            "Intact Female",
            "Unknown"
        ]
    },
    custom_data=["Known_Outcomes", "Adoptions"]
)

fig_sex.update_traces(
    hovertemplate=(
        "Adoption share: %{y:.2f}%<br>"
        "Known outcomes: %{customdata[0]:,}<br>"
        "Adoptions: %{customdata[1]:,}"
        "<extra>%{fullData.name}</extra>"
    )
)

fig_sex.update_yaxes(
    range=[0, 100],
    title="Adoption Share (%)",
    ticksuffix="%"
)

fig_sex.update_layout(
    template="plotly_white",
    height=480,
    legend_title_text="Animal Type"
)

st.plotly_chart(fig_sex, use_container_width=True)

st.caption(
    "Categories reflect sex and reproductive status "
    "recorded at outcome. Differences are associations, "
    "not evidence that sterilization causes adoption."
)

# 10. Adoption patterns by breed

st.divider()
st.header("How Do Adoption Shares Differ by Breed?")

st.write(
    "Compare adoption shares among the ten most frequently "
    "recorded breed labels for dogs or cats."
)

# Let the user choose an animal type
breed_animal = st.selectbox(
    "Select animal type",
    sorted(filtered_df["Animal Type"].dropna().unique()),
    key="breed_animal_selector"
)

# Keep records for the selected animal type
breed_data = filtered_df[
    filtered_df["Animal Type"] == breed_animal
].dropna(subset=["Breed"])

# Count outcomes and adoptions for each breed
breed_summary = (
    breed_data
    .groupby("Breed")
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
)

# Select the ten most frequently recorded breed labels
top_breeds = breed_summary.nlargest(
    10, "Known_Outcomes"
).copy()

# Calculate adoption percentages
top_breeds["Adoption Share (%)"] = (
    top_breeds["Adoptions"]
    / top_breeds["Known_Outcomes"] * 100
)

# Sort the chart by adoption share
top_breeds = top_breeds.sort_values(
    "Adoption Share (%)"
)

# Create a horizontal bar chart
fig_breed = px.bar(
    top_breeds,
    x="Adoption Share (%)",
    y="Breed",
    orientation="h",
    color_discrete_sequence=[
        "#3978A8" if breed_animal == "Dog" else "#D58E47"
    ],
    custom_data=["Known_Outcomes", "Adoptions"]
)

fig_breed.update_traces(
    hovertemplate=(
        "Breed: %{y}<br>"
        "Adoption share: %{x:.2f}%<br>"
        "Known outcomes: %{customdata[0]:,}<br>"
        "Adoptions: %{customdata[1]:,}"
        "<extra></extra>"
    )
)

fig_breed.update_xaxes(
    range=[0, 100],
    ticksuffix="%",
    title="Adoption Share (%)"
)

fig_breed.update_layout(
    template="plotly_white",
    height=550,
    yaxis_title="Breed",
    title=f"Common {breed_animal} Breeds"
)

st.plotly_chart(fig_breed, use_container_width=True)

st.caption(
    "The chart shows the ten most frequent recorded breed "
    "labels, not necessarily the breeds with the highest "
    "adoption shares. Breed associations do not establish causation."
)
 
# 11. Adoption counts by age group

st.divider()
st.header("How Many Adoptions Occurred in Each Age Group?")

st.write(
    "Compare the number of recorded adoptions across "
    "age groups for dogs and cats."
)

# Keep records with valid age groups
age_count_data = filtered_df.dropna(subset=["Age Group"])

# Count outcomes and adoptions by age group and animal type
age_count_summary = (
    age_count_data
    .groupby(["Age Group", "Animal Type"])
    .agg(
        Known_Outcomes=("Is Adoption", "size"),
        Adoptions=("Is Adoption", "sum")
    )
    .reset_index()
)

# Create a grouped bar chart
fig_age_counts = px.bar(
    age_count_summary,
    x="Age Group",
    y="Adoptions",
    color="Animal Type",
    barmode="group",
    color_discrete_map={
        "Dog": "#3978A8",
        "Cat": "#D58E47"
    },
    custom_data=["Known_Outcomes"]
)

fig_age_counts.update_traces(
    hovertemplate=(
        "Age group: %{x}<br>"
        "Adoptions: %{y:,}<br>"
        "Known outcomes: %{customdata[0]:,}"
        "<extra>%{fullData.name}</extra>"
    )
)

fig_age_counts.update_yaxes(
    title="Number of Recorded Adoptions"
)

fig_age_counts.update_xaxes(
    title="Age Group",
    categoryorder="array",
    categoryarray=[
        "Under 1 year",
        "1–2 years",
        "3–6 years",
        "7+ years"
    ]
)


fig_age_counts.update_layout(
    template="plotly_white",
    height=480,
    legend_title_text="Animal Type"
)

st.plotly_chart(fig_age_counts, use_container_width=True)

st.caption(
    "Counts represent recorded adoption outcomes, "
    "not necessarily unique animals. Groups with more "
    "outcome records may also have more adoptions."
)

# 12. Classification model results

import json

st.divider()
st.header("Classification Model: Adoption Outcomes")

st.write(
    "A logistic regression model was trained on records "
    "from 2019–2023 and evaluated on 2024 outcomes. "
    "The model uses animal type, age group, and breed."
)

# Load the model evaluation results
with open("model_results.json", "r") as file:
    model_results = json.load(file)

# Display performance metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Model Accuracy",
        f"{model_results['Accuracy']:.2%}"
    )

with col2:
    st.metric(
        "Baseline Accuracy",
        f"{model_results['Baseline Accuracy']:.2%}"
    )

with col3:
    st.metric(
        "Balanced Accuracy",
        f"{model_results['Balanced Accuracy']:.2%}"
    )

with col4:
    st.metric(
        "F1 Score",
        f"{model_results['F1 Score']:.2%}"
    )

st.info(
    "The model's accuracy is below the majority-class "
    "baseline. These results illustrate historical "
    "associations and should not be used to predict "
    "individual animals' future adoption outcomes."
)

# 13. Classification model performance comparison

st.subheader("How Do Different Classification Models Compare?")

st.write(
    "Three classification models were evaluated using the "
    "same 2024 testing dataset: Logistic Regression, "
    "Decision Tree, and Random Forest. An always-adoption "
    "baseline is included for comparison."
)

# Load the model comparison results exported from Jupyter
with open("model_comparison.json", "r") as file:
    comparison_results = json.load(file)

# Convert saved results into a DataFrame
comparison_df = pd.DataFrame(
    comparison_results["Performance Comparison"]
)

# Prepare accuracy and balanced accuracy for visualization
comparison_chart = comparison_df.melt(
    id_vars="Model",
    value_vars=[
        "Accuracy (%)",
        "Balanced Accuracy (%)"
    ],
    var_name="Evaluation Metric",
    value_name="Score (%)"
)

# Create a grouped bar chart
fig_comparison = px.bar(
    comparison_chart,
    x="Model",
    y="Score (%)",
    color="Evaluation Metric",
    barmode="group",
    text="Score (%)",
    color_discrete_map={
        "Accuracy (%)": "#3978A8",
        "Balanced Accuracy (%)": "#D58E47"
    }
)

# Format the graph
fig_comparison.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig_comparison.update_layout(
    title="Classification Model Performance (2024)",
    xaxis_title="Classification Model",
    yaxis_title="Score (%)",
    yaxis_range=[0, 105],
    template="plotly_white",
    height=500,
    legend_title_text="Evaluation Metric"
)

st.plotly_chart(fig_comparison, use_container_width=True)

# Explain the results
st.write(
    "**Key finding:** Random Forest achieved the highest "
    "overall accuracy (64.99%), but only slightly exceeded "
    "the always-adoption baseline (64.79%). Logistic Regression "
    "achieved the highest balanced accuracy (56.99%), "
    "indicating better recognition of both outcome classes."
)

st.caption(
    "All results use the fixed 2024 test dataset. "
    "These scores do not change with the dashboard filters. "
    "Higher overall accuracy does not necessarily mean "
    "better classification of both outcome classes."
)

# 14. Classification model confusion matrix

import plotly.graph_objects as go

st.subheader("How Well Did Logistic Regression Classify Outcomes?")

st.write(
    "The confusion matrix compares the model's predictions "
    "with the actual recorded outcomes from 2024."
)

# Retrieve the confusion matrix saved in Jupyter
cm = model_results["Confusion Matrix"]

# Create an interactive heatmap
fig_cm = go.Figure(
    data=go.Heatmap(
        z=cm,
        x=["Predicted Other", "Predicted Adoption"],
        y=["Actual Other", "Actual Adoption"],
        text=cm,
        texttemplate="%{text:,}",
        textfont={"size": 20},
        colorscale="Blues",
        showscale=True
    )
)

fig_cm.update_layout(
    title="Logistic Regression: Confusion Matrix (2024)",
    xaxis_title="Predicted Outcome",
    yaxis_title="Actual Outcome",
    height=450,
    template="plotly_white"
)

fig_cm.update_yaxes(autorange="reversed")

st.plotly_chart(fig_cm, use_container_width=True)

st.caption(
    "The model correctly identified 5,271 adoption outcomes "
    "and 1,644 other outcomes, but also made 4,320 "
    "incorrect classifications."
)

# 15. Classification model feature importance

st.subheader("Which Features Contribute Most to Logistic Regression?")

st.write(
    "Permutation importance measures how much the model's "
    "balanced accuracy decreases when each feature is "
    "randomly shuffled."
)

# Retrieve feature importance results from Jupyter
importance_data = model_results["Feature Importance"]

# Convert the saved dictionary into a DataFrame
importance_chart = pd.DataFrame(
    list(importance_data.items()),
    columns=["Feature", "Importance (pp)"]
)

# Sort features by importance
importance_chart = importance_chart.sort_values(
    "Importance (pp)"
)

# Create the horizontal bar chart
fig_importance = px.bar(
    importance_chart,
    x="Importance (pp)",
    y="Feature",
    orientation="h",
    text="Importance (pp)",
    color_discrete_sequence=["#3978A8"]
)

fig_importance.update_traces(
    texttemplate="%{text:.2f} pp",
    textposition="outside"
)

fig_importance.update_layout(
    template="plotly_white",
    height=400,
    xaxis_title="Decrease in Balanced Accuracy (Percentage Points)",
    yaxis_title="Feature"
)

fig_importance.update_xaxes(range=[0, 6])

st.plotly_chart(fig_importance, use_container_width=True)

st.caption(
    "Importance was measured on the fixed 2024 test dataset. "
    "These results describe predictive contributions, "
    "not causal effects or changes in adoption probability."
)

# 16. Conclusions and limitations

st.divider()
st.header("What Can Shelter Supporters Learn?")

# Show full-period findings only when all data is selected
if year_range == (2019, 2024) and set(animal_selection) == {"Cat", "Dog"}:

    st.write(
        "**Age-related differences:** Dogs under one year had a "
        "65.24% adoption share, compared with 37.20% for dogs "
        "aged seven or older. Outcomes for older dogs deserve "
        "closer attention."
    )

    st.write(
        "**Different outcome patterns:** Cats had a higher "
        "transfer share (32.49%), while dogs had a higher "
        "return-to-owner share (18.11%, compared with 3.37% "
        "for cats). Shelter outcomes extend beyond adoption."
    )

    st.write(
        "**Breed-related patterns:** German Shepherd Mix had "
        "a 65.95% adoption share, compared with 47.15% for "
        "Chihuahua Shorthair. These differences suggest that "
        "breed-related patterns deserve further investigation."
    )

    st.write(
        "**Monthly patterns:** Cats had a 75.32% adoption "
        "share in December, with 1,947 adoptions among "
        "2,585 known outcomes across 2019–2024. Monthly "
        "patterns varied between dogs and cats."
    )

    st.write(
        "**Sex and reproductive status:** Adoption shares "
        "differed substantially by recorded reproductive "
        "status. However, status was measured at the time "
        "of outcome and may reflect the adoption process."
    )

else:
    st.write(
        "The selected data reveal differences across animal "
        "types, age groups, breeds, months, and outcome "
        "categories. Explore the charts above to identify "
        "patterns within the selected records."
    )

# Model results are fixed to the 2024 test set
st.write(
    "**Classification model:** Logistic regression identified "
    "Age Group as the strongest predictive contributor among "
    "the three features examined, followed by Breed and "
    "Animal Type. However, model accuracy was 61.55%, below "
    "the 64.79% majority-class baseline on 2024 records."
)

st.write(
    "**Why it matters:** Shelter volunteers and animal welfare "
    "supporters can use these findings to investigate which "
    "animal populations may benefit from additional attention "
    "and outreach."
)

st.write(
    "**Important limitations:** Records represent shelter "
    "outcomes, not necessarily unique animals. The findings "
    "show associations rather than causes. The classification "
    "model is exploratory and should not be used to predict "
    "individual animals' future adoption outcomes."
)

