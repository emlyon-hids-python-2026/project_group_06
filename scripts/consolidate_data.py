import pandas as pd

# 1. Load the data
df1 = pd.read_csv("data/HospitalER-Part1.csv", sep=";")
df2 = pd.read_csv("data/HospitalER-Part2.csv", sep=";")
mapping = pd.read_excel("data/Mapping_Table_Hospital.xlsx")

# 2. Explore the datasets
print("PART 1")
print("Shape:", df1.shape)
print(df1.head())

print("\nPART 2")
print("Shape:", df2.shape)
print(df2.head())

print("\nMAPPING TABLE")
print("Shape:", mapping.shape)
print(mapping.head())

# 3. Combine the two hospital datasets
hospital_data = pd.concat([df1, df2], ignore_index=True)

# 4. Merge with the mapping table
hospital_data = pd.merge(hospital_data, mapping, on="patient_gender", how="left")

# 5. Explore the final dataset
print("\nFINAL DATASET")
print("Shape:", hospital_data.shape)
print(hospital_data.head())

# 6. Export the resulting table to Excel
hospital_data.to_excel("data/HospitalER_Complete.xlsx", index=False)

print("\nData processing completed!")
