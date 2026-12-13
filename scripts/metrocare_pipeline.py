# ==========================================
# METROCARE ANALYSIS – GROUP PROJECT
# ==========================================

# %% Import libraries

import matplotlib.pyplot as plt
import pandas as pd

# ==========================================
# OBJECTIVE 1 – DATA CONSOLIDATION
# ==========================================

# %% 1. Load the data

df1 = pd.read_csv("../data/HospitalER-Part1.csv", sep=";")
df2 = pd.read_csv("../data/HospitalER-Part2.csv", sep=";")
mapping = pd.read_excel("../data/Mapping_Table_Hospital.xlsx")

# %% 2. Check datasets before combining

print("\nPART 1")
print("Shape:", df1.shape)

print("\nPART 2")
print("Shape:", df2.shape)

print("\nMAPPING TABLE")
print("Shape:", mapping.shape)

# %% 3. Combine the two hospital datasets and check size

hospital_data = pd.concat([df1, df2], ignore_index=True)
print("\nCOMBINED DATASET")
print("Shape:", hospital_data.shape)

# %% 4. Merge with the mapping table and check size

hospital_data = pd.merge(hospital_data, mapping, on="patient_gender", how="left")
print("\nMERGED DATASET")
print("Shape:", hospital_data.shape)

# %% 5. Export the resulting table to Excel

hospital_data.to_excel("../data/HospitalER_Complete.xlsx", index=False)
print("\nData processing completed!")

# ==========================================
# OBJECTIVE 2 – DATA ANALYSIS
# ==========================================

# Technical Questions

# %% 1. Dataset dimensions (rows and columns)

print("- Technical questions from the Data Team:")

print(
    "\n1. What is the number of lines and columns in our original datasets and in our final dataset?"
)
print("\nAnswer:")

nb_lines_df1 = df1.shape
print("\nShape of HospitalER-Part1:", nb_lines_df1)

nb_lines_df2 = df2.shape
print("\nShape of HospitalER-Part2:", nb_lines_df2)

nb_lines_mapping = mapping.shape
print("\nMapping:", nb_lines_mapping)

nb_lines_final = hospital_data.shape
print("\nFinal dataset:", nb_lines_final)

# %% 2. Column names

print("\n2. What are the column names in the final dataset?")

print("\nAnswer:")

nb_columns = hospital_data.columns
print(nb_columns)

# %% 3. First 5 rows

print("\n3. What are the top 5 lines of our dataset?")
print("\nAnswer:")

top_5_lines = hospital_data.head(5)
print(top_5_lines)

# %% 4. Last 5 rows

print("\n4. What are the last 5 lines of our dataset?")
print("\nAnswer:")

last_5_lines = hospital_data.tail(5)
print(last_5_lines)

# %% 5. Statistical description

print("\n5. Make a general statistical description of all the dataset.")
print("\nAnswer:")

statistical_description = hospital_data.describe(include="all")
print(statistical_description)

# BUSINESS QUESTIONS

# %% 1. Total number of visits

print("- Business questions from the operational team:")

print("\n1. How many visits were there at the hospital?")
print(f"Answer: {len(hospital_data)}")

# %% 2. Number of visits per gender

print("\n2. How many visits per gender (M/F) do we have at the hospital?")
print("\nAnswer:")
print(f"Male: {len(hospital_data[hospital_data['patient_gender'] == 'M'])}")
print(f"Female: {len(hospital_data[hospital_data['patient_gender'] == 'F'])}")

# %% 3. Top 3 departments by number of visits

print("\n3. What are the top 3 departments with the most visits?")
print("\nAnswer:")
top_3_departments = hospital_data["department_referral"].value_counts().head(3)
print(top_3_departments.to_string(header=False))

# %% 4. Average patient satisfaction

print("\n4. What is the average satisfaction of the patient?")
print(f"Answer: {hospital_data['patient_sat_score_on_20'].mean():.2f}")

# %% 5. Average waiting time

print("\n5. What is the average waiting time of the patient?")
print(f"Answer: {hospital_data['patient_waittime'].mean():.2f}")

# ==========================================
# OBJECTIVE 3 – DATA VISUALISATION
# ==========================================

# 1. Number of visits per gender

gender_counts = hospital_data["patient_gender"].value_counts()

plt.figure(figsize=(8, 5))
gender_counts.plot(kind="bar")

plt.title("Number of Visits per Gender")
plt.xlabel("Gender")
plt.ylabel("Number of Visits")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("../data/visits_per_gender.png", dpi=300, bbox_inches="tight")
plt.show()


# 2. Number of visits per department

department_counts = hospital_data["department_referral"].value_counts()

plt.figure(figsize=(10, 6))
department_counts.plot(kind="bar")

plt.title("Number of Visits per Department")
plt.xlabel("Department")
plt.ylabel("Number of Visits")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("../data/visits_per_department.png", dpi=300, bbox_inches="tight")
plt.show()

# ==========================================
# OBJECTIVE 4 – EXPORT RESULTS
# ==========================================

# 1. Export analysis tables to Excel

# Create a dictionary to store the analysis results
dict_analysis = {
    "How many visits were there at the hospital?": len(hospital_data),
    "How many visits per male patient?": len(
        hospital_data[hospital_data["patient_gender"] == "M"]
    ),
    "How many visits per female patient?": len(
        hospital_data[hospital_data["patient_gender"] == "F"]
    ),
    "What are the top 3 departments with the most visits?": str(
        top_3_departments.to_dict()
    ),
    "What is the average patient satisfaction?": hospital_data[
        "patient_sat_score_on_20"
    ].mean(),
    "What is the average waiting time?": hospital_data["patient_waittime"].mean(),
}

# Convert dictionary to a DataFrame
df_analysis = pd.DataFrame(list(dict_analysis.items()), columns=["Question", "Answer"])

# Export DataFrame to Excel
df_analysis.to_excel("../data/MetroCare_Analysis.xlsx", index=False)

# 2. Export graphs to PNG

# %%
