import pandas as pd
import json

# Load comments JSON
with open('vitalyzdTV_full_comments.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

df = pd.DataFrame(data)

print(df.head())

df.to_csv('uncleaned_data.csv', index=False, encoding='utf-8')

# Load video details JSON
with open('vitalyzdTV_video_details.json', 'r', encoding='utf-8') as f:
    video_data = json.load(f)

df_video_details = pd.DataFrame(video_data)

print(" Video details sample:")
print(df_video_details.head())

# Save to CSV
df_video_details.to_csv('uncleaned_video_details.csv', index=False, encoding='utf-8')



