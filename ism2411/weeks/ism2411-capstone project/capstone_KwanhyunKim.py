"""
ISM2411 Capstone - HR Dataset Analysis
Author: Kwanhyun Kim
Date: 12/6/26

Business Questions:
  1. Which department has the highest employee attrition rate?
  2. How does average salary differ by job level?
  3. Are more training hours associated with higher performance ratings?
  4. How are attrition rates affected by work location?

AI Disclosure: AI assistance was used to organize and add finishing touches to make the project neater.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data"
CHART_DIR = Path(__file__).resolve().parent / "charts"
CHART_DIR.mkdir(exist_ok=True)


# 1. LOAD
df = pd.read_csv(DATA_DIR / "capstone_hr.csv")
print("Raw shape:", df.shape)
print(df.head())
df.info()
print("\nMissing values:")
print(df.isna().sum())


# 2. CLEAN
# Standardize column names, making it easy to reference
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Standardize department names and fix the misspellings found in value_counts().
df["department"] = df["department"].str.strip().str.lower()
df["department"] = df["department"].replace({
    "customer suport": "customer support",
    "engneering": "engineering",
})
df["department"] = df["department"].str.title()

# Remove extra spaces and standardize capitalization in category columns.
for column in ["job_level", "left_company"]:
    df[column] = df[column].str.strip().str.title()

# Keep employees whose location is missing and mark the location as unknown.
df["location"] = df["location"].fillna("Unknown").str.strip()

# Convert salary and raise amounts from currency text to numeric values.
for column in ["annual_salary", "last_raise"]:
    df[column] = df[column].astype("string")
    df[column] = df[column].str.replace("$", "", regex=False)
    df[column] = df[column].str.replace(",", "", regex=False)
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Parse mixed date formats. Unreadable dates remain missing because hire date
# is not needed for these business questions, and the employee records are useful.
df["hire_date"] = pd.to_datetime(
    df["hire_date"], format="mixed", errors="coerce"
)

# Do not fill missing performance ratings with invented scores.
df["performance_rating"] = pd.to_numeric(
    df["performance_rating"], errors="coerce"
)

# The value 9,999 is a placeholder rather than a credible training-hours value.
df = df[df["training_hours"] != 9999]


df = df.drop_duplicates().reset_index(drop=True)
print("\nClean shape:", df.shape)
print("\nMissing values after cleaning:")
print(df.isna().sum())



print("\nDescriptive statistics:")
print(df.describe())


# BQ 1 (Business Question)
# Which department has the highest employee attrition rate?
df["left"] = df["left_company"] == "Yes"
department_attrition = (
    df.groupby("department")["left"]
    .mean()
    .mul(100)
    .sort_values(ascending=False)
)
print("\nAttrition rate by department (%):")
print(department_attrition.round(1).to_string())

plt.figure(figsize=(9, 6))
plt.bar(department_attrition.index, department_attrition.values)
plt.title("Employee Attrition Rate by Department")
plt.xlabel("Department")
plt.ylabel("Attrition Rate (%)")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(CHART_DIR / "attrition_by_department.png", dpi=150)
plt.close()

# Findings
# Customer Support had the highest attrition at 41.2%, compared with 18.9% in Marketing.

# BQ 2
# How does average salary differ by job level?
salary_by_level = (
    df.groupby("job_level")["annual_salary"]
    .mean()
    .sort_values(ascending=False)
)
print("\nAverage annual salary by job level ($):")
print(salary_by_level.round(2).to_string())

plt.figure(figsize=(9, 6))
plt.bar(salary_by_level.index, salary_by_level.values / 1000)
plt.title("Average Annual Salary by Job Level")
plt.xlabel("Job Level")
plt.ylabel("Average Salary ($ thousands)")
plt.tight_layout()
plt.savefig(CHART_DIR / "average_salary_by_job_level.png", dpi=150)
plt.close()

# Findings
# Directors averaged about $161,618 in salary, compared with about $49,862 for Entry staff.

# BQ 3
# Are more training hours associated with higher performance ratings?
rated_employees = df.dropna(subset=["performance_rating"])
training_by_rating = rated_employees.groupby("performance_rating")["training_hours"]
training_rating_rho = rated_employees["training_hours"].rank().corr(
    rated_employees["performance_rating"].rank()
)
print("\nTraining hours by performance rating:")
print(training_by_rating.agg(["mean", "median", "count"]).round(1).to_string())
print(f"\nSpearman rank correlation: {training_rating_rho:.3f}")

average_training_by_rating = training_by_rating.mean()
plt.figure(figsize=(9, 6))
plt.plot(
    average_training_by_rating.index,
    average_training_by_rating.values,
    marker="o",
    linewidth=2,
    color="seagreen",
)
plt.title("Average Training Hours by Performance Rating")
plt.xlabel("Performance Rating")
plt.ylabel("Average Training Hours")
plt.tight_layout()
plt.savefig(CHART_DIR / "training_by_performance.png", dpi=150)
plt.close()

# Findings
# Training hours had almost no rank association with performance ratings.

# BQ 4
# how are attrition rates affected by work location
location_attrition = (
    df.groupby("location")["left"]
    .mean()
    .mul(100)
    .sort_values(ascending=False)
)
print("\nAttrition rate by location (%):")
print(location_attrition.round(1).to_string())

plt.figure(figsize=(9, 6))
plt.bar(location_attrition.index, location_attrition.values)
plt.title("Employee Attrition Rate by Location")
plt.xlabel("Location")
plt.ylabel("Attrition Rate (%)")
plt.tight_layout()
plt.savefig(CHART_DIR / "attrition_by_location.png", dpi=150)
plt.close()

# Findings
# Tampa had 25.5% attrition, compared with 17.8% for Remote employees.


# Saving the cleaned data
df.drop(columns="left").to_csv(DATA_DIR / "cleaned_capstone_hr.csv", index=False)
print(f"\nClean data saved to {DATA_DIR / 'cleaned_capstone_hr.csv'}")
print(f"Charts saved to {CHART_DIR}")



# Conclusion - 
# Overall, this project cleaned 5000 employee records and examined attrition, saliries, and training
# within the community around me. Customer support has had higher attrition than other
# departments, and training hours showed almost no association with performance.
# These finds can help give leadership a start to investigate retention, and make better
# decisions within the work force. 

# Last Recommendations -
# If I were to recommend one business recommendation, it would be to investigate
# retention challenges in customer support because in here, it is where attrition
# is the highest.


