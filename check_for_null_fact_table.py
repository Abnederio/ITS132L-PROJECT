import pandas as pd

# Load the dataset
df = pd.read_csv('fact_table_with_sentiment.csv')  # Replace with your file path

# 1. Check for null values
null_check = df.isnull().sum()
print("Null Value Count:\n", null_check)

# 2. Check for empty strings
empty_strings = (df == '').sum()
print("\nEmpty String Count:\n", empty_strings)

# 3. Comprehensive data quality report
def data_quality_report(df):
    import numpy as np
    metrics = pd.DataFrame(index=df.columns)
    metrics['dtype'] = df.dtypes
    metrics['missing'] = df.isnull().sum()
    metrics['missing_pct'] = (df.isnull().mean() * 100).round(2)
    metrics['unique'] = df.nunique()
    metrics['empty_strings'] = (df == '').sum()
    return metrics

print("\nData Quality Report:")
print(data_quality_report(df))

