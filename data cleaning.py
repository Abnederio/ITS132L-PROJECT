import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import emoji
import re

df = pd.read_csv('uncleaned_data.csv', encoding='utf-8')

# Convert 'published_at' to datetime and create a date_id column and its own dimension table

#Date Cleaning
df['published_at'] = pd.to_datetime(df['published_at'])
df['date_id'] = df['published_at'].dt.strftime('%Y%m%d').astype(int)

date_dim = df[['date_id']].drop_duplicates().copy()
date_dim['year'] = df['published_at'].dt.year
date_dim['month'] = df['published_at'].dt.month
date_dim['day'] = df['published_at'].dt.day
date_dim['day_name'] = df['published_at'].dt.day_name() 
date_dim['is_weekend'] = date_dim['day_name'].isin(['Saturday', 'Sunday'])

df.drop(columns=['published_at'], inplace=True)

date_dim.to_csv('date_dim.csv', index=False, encoding='utf-8')

# Video Details Dimension Table

video_details_dim = pd.read_csv('uncleaned_video_details.csv', encoding='utf-8')

# Drop 'tags' and 'description' columns for now
video_details_dim = video_details_dim.drop(columns=['tags', 'description'])

#Convert titles emojis to text
video_details_dim['title'] = video_details_dim['title'].apply(lambda x: emoji.demojize(x, delimiters=(' ',' ')))
#remove special characters from title
video_details_dim['title'] = video_details_dim['title'].apply(lambda x: re.sub(r'[^a-zA-Z0-9\s]', '', x))

#Putting the video details into Date dimension table
video_details_dim['published_at'] = pd.to_datetime(video_details_dim['published_at'])
video_details_dim['date_id'] = video_details_dim['published_at'].dt.strftime('%Y%m%d').astype(int)

video_details_dim.drop(columns=['published_at'], inplace=True)
video_details_dim.drop(columns=['channel_title'], inplace=True)

new_date_ids = set(video_details_dim['date_id']) - set(date_dim['date_id'])

#If the new date_ids are not in the date_dim, we will add them
if new_date_ids:
    new_dates_df = pd.DataFrame({'date_id': list(new_date_ids)})
    new_dates_df['date'] = pd.to_datetime(new_dates_df['date_id'].astype(str), format='%Y%m%d')
    new_dates_df['year'] = new_dates_df['date'].dt.year
    new_dates_df['month'] = new_dates_df['date'].dt.month
    new_dates_df['day'] = new_dates_df['date'].dt.day
    new_dates_df['day_name'] = new_dates_df['date'].dt.day_name()
    new_dates_df['is_weekend'] = new_dates_df['day_name'].isin(['Saturday', 'Sunday'])
    new_dates_df = new_dates_df.drop(columns=['date'])  

    # Append new dates to date_dim
    date_dim = pd.concat([date_dim, new_dates_df], ignore_index=True)

print("Date Dimension Table:")
print(date_dim.head())

date_dim.to_csv('date_dim.csv', index=False, encoding='utf-8')

print("\nVideo Details Dimension Table:")
print(video_details_dim.head())

video_details_dim.to_csv('video_details_dim.csv', index=False, encoding='utf-8')

# Comments Cleaning

df['comment'] = df['text'].astype(str).str.lower()


df['has_url'] = df['comment'].str.contains(r'http|httpswww', na=False)
df['comment'] = df['comment'].apply(lambda x: re.sub(r'[^a-z0-9\s]', '', x))
stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

# Remove stopwords + lemmatize
df['comment'] = df['comment'].apply(lambda x: ' '.join(
    lemmatizer.lemmatize(word) for word in x.split() if word not in stop_words
))

# Create a fact table
print("\nFact Table:")
print(df.head())
df = df.drop(columns=['text'])
df = df.drop_duplicates()
print("Number of comments:", len(df))
df.to_csv('fact_table.csv', index=False, encoding='utf-8')