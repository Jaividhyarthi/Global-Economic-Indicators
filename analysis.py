import pandas as pd

data = pd.read_csv(r"/workspaces/Global-Economic-Indicators/master_macro_data.csv")
print(data.columns)

import pandas as pd

# Step 1: Load your dataset
data = pd.read_csv(r"/workspaces/Global-Economic-Indicators/master_macro_data.csv")

# Step 2: Define the countries and columns you want
countries = ['United States', 'Canada', 'United Kingdom', 'Germany', 'Italy', 'Japan']
years = list(range(2010, 2026))  # 2010-2025

# Columns in your dataset
columns_to_extract = [
    'GDP (Current USD)',
    'Inflation (CPI %)',
    'Unemployment Rate (%)',
    'Interest Rate (Real, %)',
    'Public Debt (% of GDP)'
]

# Step 3: Filter the data
filtered_data = data[
    (data['country_name'].isin(countries)) & 
    (data['year'].isin(years))
][['country_name', 'year'] + columns_to_extract]

# Step 4: Rename the columns
filtered_data = filtered_data.rename(columns={
    'GDP (Current USD)': 'GDP',
    'Inflation (CPI %)': 'Inflation Rate',
    'Unemployment Rate (%)': 'Unemployment',
    'Interest Rate (Real, %)': 'Interest Rate',
    'Public Debt (% of GDP)': 'Govt. Debts'
})
# Clean column names (remove leading/trailing spaces and special chars)
data.columns = data.columns.str.strip()
data.columns = data.columns.str.replace('\xa0', ' ', regex=True)  # replace non-breaking spaces
print(data.columns.tolist())  # check cleaned names


# Step 5: Save to a new CSV
filtered_data.to_csv(r"/workspaces/Global-Economic-Indicators/Filtered_data.csv", index=False)

print("Filtered data saved successfully!")
