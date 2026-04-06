import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Load the dataset with explicit NA handling
df = pd.read_csv('video_details_dim.csv', 
                 na_values=['', 'NA', 'NaN', 'null', 'NULL', 'None'])

# 1. Basic null and empty string checks
print("=== Initial Data Quality Checks ===")
print("Null Value Count:\n", df.isnull().sum())
print("\nEmpty String Count:\n", (df == '').sum())

# 2. Enhanced Data Quality Report
def video_quality_report(df):
    report = pd.DataFrame(index=df.columns)
    
    # Basic metrics
    report['dtype'] = df.dtypes
    report['missing'] = df.isna().sum()
    report['missing_pct'] = (df.isna().mean() * 100).round(2)
    report['unique'] = df.nunique()
    report['empty_strings'] = (df == '').sum()
    
    # Video-specific metrics
    report['zeros'] = df.apply(lambda x: (x == 0).sum())
    
    # Engagement ratio checks
    if all(col in df.columns for col in ['view_count', 'like_count', 'comment_count']):
        df['like_ratio'] = df['like_count'] / df['view_count']
        df['comment_ratio'] = df['comment_count'] / df['view_count']
        report.loc['like_ratio', 'avg'] = df['like_ratio'].mean()
        report.loc['comment_ratio', 'avg'] = df['comment_ratio'].mean()
    
    return report

print("\n=== Video Metadata Quality Report ===")
quality_report = video_quality_report(df)
print(quality_report)

# 4. Specific Issue Detection
print("\n=== Critical Issues ===")

# A. Zero values in metrics
zero_views = df[df['view_count'] == 0]
if not zero_views.empty:
    print(f"\n1. Videos with zero views ({len(zero_views)} found):")
    print("- Impacts: Will distort engagement ratio calculations")
    print("- Solution: Filter before analysis:\n  df = df[df['view_count'] > 0]")

# B. Outlier detection
Q1 = df['like_ratio'].quantile(0.25)
Q3 = df['like_ratio'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['like_ratio'] < (Q1 - 1.5*IQR)) | (df['like_ratio'] > (Q3 + 1.5*IQR))]
if not outliers.empty:
    print(f"\n2. Engagement outliers ({len(outliers)} videos):")
    print("- Example outlier:")
    print(outliers[['title', 'view_count', 'like_count', 'like_ratio']].head(1))
    print("- Potential causes: Viral videos or metadata errors")

# C. Date validation
try:
    df['upload_date'] = pd.to_datetime(df['date_id'], format='%Y%m%d')
    date_range = df['upload_date'].max() - df['upload_date'].min()
    print(f"\n3. Temporal Coverage: {date_range.days} days from {df['upload_date'].min().date()} to {df['upload_date'].max().date()}")
except Exception as e:
    print("\n3. Date Validation Error:", str(e))


