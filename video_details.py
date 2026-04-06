import json
from googleapiclient.discovery import build

# Load merged comments
with open('vitalyzdTV_full_comments.json', 'r', encoding='utf-8') as f:
    comments = json.load(f)

# Unique video IDs from comments extraction
video_ids = list({comment['video_id'] for comment in comments})

#YouTube API
api_key = 'AIzaSyDLUGR5KwN1hZ2hdJFCnjSin-HVekWyFy0'  
youtube = build('youtube', 'v3', developerKey=api_key)

# Fetch video details in batches
video_details = []

for i in range(0, len(video_ids), 50):
    batch = video_ids[i:i + 50]
    request = youtube.videos().list(
        part='snippet,statistics',
        id=','.join(batch)
    )
    response = request.execute()

    for item in response.get('items', []):
        details = {
            "video_id": item['id'],
            "category": item['snippet'].get('categoryId'),
            "title": item['snippet']['title'],
            "description": item['snippet'].get('description', ''),
            "tags" : item['snippet'].get('tags', []),
            "published_at": item['snippet']['publishedAt'],
            "channel_title": item['snippet']['channelTitle'],
            "view_count": int(item['statistics'].get('viewCount', 0)),
            "like_count": int(item['statistics'].get('likeCount', 0)),
            "comment_count": int(item['statistics'].get('commentCount', 0))
        }
        video_details.append(details)

# Save clean video details
with open('vitalyzdTV_video_details.json', 'w', encoding='utf-8') as out:
    json.dump(video_details, out, indent=2, ensure_ascii=False)

print(f" Retrieved and saved details for {len(video_details)} videos.")
