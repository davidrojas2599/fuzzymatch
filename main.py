import pandas as pd
from thefuzz import fuzz, process

# 1. Load the spreadsheets
# Replace 'file1.xlsx' and 'file2.xlsx' with your actual file paths
df1 = pd.read_excel('file1.xlsx')
df2 = pd.read_excel('file2.xlsx')

# 2. Define the column names that contain the company names
# Replace these with the exact column headers from your sheets
company_col_file1 = 'Company Name' 
company_col_file2 = 'Organization'

# 3. Create a helper function to find the best match
def get_fuzzy_match(name, choices, threshold=80):
    if pd.isna(name):
        return None
    
    # process.extractOne finds the closest match in the list of choices
    # It returns a tuple: (matched_string, score)
    match, score = process.extractOne(str(name), choices, scorer=fuzz.token_sort_ratio)
    
    # Only return the match if it meets or exceeds your 80% threshold
    if score >= threshold:
        return match
    return None

# Get a unique list of company names from the second sheet to compare against
choices = df2[company_col_file2].dropna().unique().tolist()

print("Finding matches... This might take a moment depending on file size.")

# 4. Create a new column in df1 that contains the "matched" name from df2
df1['matched_name_for_df2'] = df1[company_col_file1].apply(
    lambda x: get_fuzzy_match(x, choices, threshold=80)
)

# 5. Merge the dataframes based on the match
# This performs an "inner" join, meaning it ONLY keeps rows that found a match
merged_df = pd.merge(
    df1, 
    df2, 
    left_on='matched_name_for_df2', 
    right_on=company_col_file2, 
    how='inner'
)

# Optional: Clean up the helper column we created
merged_df = merged_df.drop(columns=['matched_name_for_df2'])

# 6. Save the matched and merged data to a new Excel file
merged_df.to_excel('merged_companies.xlsx', index=False)

print(f"Success! Merged file saved with {len(merged_df)} matched records.")
