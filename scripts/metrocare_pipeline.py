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

# 1. Dataset dimensions (rows and columns)

# 2. Column names

# 3. First 5 rows

# 4. Last 5 rows

# 5. Statistical description

# BUSINESS QUESTIONS

# 6. Total number of visits

# 7. Number of visits per gender

# 8. Top 3 departments by number of visits

# 9. Average patient satisfaction

# 10. Average waiting time


# ==========================================
# OBJECTIVE 3 – DATA VISUALISATION
# ==========================================

# 1. Number of visits per gender

plt.figure()

# 2. Number of visits per department


# ==========================================
# OBJECTIVE 4 – EXPORT RESULTS
# ==========================================

# 1. Export analysis tables to Excel

# 2. Export graphs to PNG

# %%
