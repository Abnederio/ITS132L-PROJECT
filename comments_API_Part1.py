import googleapiclient.discovery
import googleapiclient.errors
import json
import time

# Youtube API setup
api_service_name = "youtube"
api_version = "v3"
DEVELOPER_KEY = "AIzaSyDLUGR5KwN1hZ2hdJFCnjSin-HVekWyFy0"  

youtube = googleapiclient.discovery.build(
    api_service_name, api_version, developerKey=DEVELOPER_KEY
)

# --- Channel and config ---
channel_id = "UC1KPy3cAAj0i0RIFC_SzjMg"  # Vitaly's channel
max_videos = 300  # Added Allowance but 201 videos are available
all_comments = []
existing_ids = set()
total_pages = 0

#Functions to fetch video IDs and comments
def get_recent_video_ids(channel_id, max_results=300):
    video_ids = []
    next_page_token = None

    while len(video_ids) < max_results:
        request = youtube.search().list(
            part="id",
            channelId=channel_id,
            maxResults=50,
            order="date",
            type="video",
            pageToken=next_page_token
        )
        response = request.execute()

        for item in response["items"]:
            if "videoId" in item["id"]:
                video_ids.append(item["id"]["videoId"])
                if len(video_ids) >= max_results:
                    break

        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break

    print(f"📺 Found {len(video_ids)} videos.")
    return video_ids

#Function to fetch comments for a specific video_id retrieved from get_recent_video_ids
def fetch_comments_for_video(video_id):
    new_comments = []
    next_page_token = None
    page_count = 0
    
    while True:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100,
            pageToken=next_page_token,
            textFormat="plainText"
        )
        response = request.execute()
        page_count += 1
        # Check if the response contains items
        for item in response['items']:
            snippet = item['snippet']['topLevelComment']['snippet']
            comment_id = item['snippet']['topLevelComment']['id']

            if comment_id not in existing_ids:
                new_comments.append({
                    'comment_id': comment_id,
                    'video_id': video_id,
                    'author_name': snippet['authorDisplayName'],
                    'published_at': snippet['publishedAt'],
                    'like_count': snippet['likeCount'],
                    'text': snippet['textDisplay']
                })
                existing_ids.add(comment_id)
        # Check if we have reached the end of the comments
        next_page_token = response.get('nextPageToken')
        if not next_page_token:
            break

    print(f"[{video_id}] {len(new_comments)} comments from {page_count} page(s).")
    return new_comments, page_count

# --- Main loop ---
video_ids = get_recent_video_ids(channel_id, max_videos)

for vid in video_ids:
    try:
        comments, pages = fetch_comments_for_video(vid)
        total_pages += pages
        all_comments.extend(comments)
        time.sleep(1)  # Avoid rate limiting
    except Exception as e:
        print(f"[{vid}] Error: {e}")

# Save all comments to a single JSON file
with open('vitalyzdTV_all_comments.json', 'w', encoding='utf-8') as f:
    json.dump(all_comments, f, indent=4, ensure_ascii=False)

print(f"\n Done! Collected {len(all_comments)} comments across {len(video_ids)} videos and {total_pages} pages.")



