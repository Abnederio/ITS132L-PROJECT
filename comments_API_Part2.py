import json
import time
from googleapiclient.discovery import build

# Youtube API setup
api_key = 'AIzaSyCV7Xl3vuwyrtHb8Ag2oR2ZL2zjnfUlBYM'
channel_id = 'UC1KPy3cAAj0i0RIFC_SzjMg'  
start_video_id = 'PSZZq2WNHHU'  #We started here because this is the last video ID from Part 1
output_file = 'vitalyzdTV_part2_comments.json'

youtube = build('youtube', 'v3', developerKey=api_key)

#Same setup as Part 1, but with a different channel ID and start video ID
# This script will continue fetching comments from the last video ID processed in Part 1
def get_all_video_ids(channel_id):
    video_ids = []
    next_page_token = None

    while True:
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

        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break

    return video_ids

def fetch_comments(video_id, existing_ids):
    comments = []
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

        for item in response.get("items", []):
            snippet = item['snippet']['topLevelComment']['snippet']
            comment_id = item['snippet']['topLevelComment']['id']

            if comment_id not in existing_ids:
                comments.append({
                    'comment_id': comment_id,
                    'video_id': video_id,
                    'author_name': snippet['authorDisplayName'],
                    'published_at': snippet['publishedAt'],
                    'like_count': snippet['likeCount'],
                    'text': snippet['textDisplay']
                })
                existing_ids.add(comment_id)

        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break

    return comments, page_count

def main():
    all_comments = []
    existing_ids = set()

    all_video_ids = get_all_video_ids(channel_id)
    print(f"📺 Found {len(all_video_ids)} total videos.")

    try:
        start_index = all_video_ids.index(start_video_id)
    except ValueError:
        print(f" Start video ID {start_video_id} not found.")
        return

    videos_to_process = all_video_ids[start_index:]

    for i, video_id in enumerate(videos_to_process, start=1):
        try:
            print(f"[{i}/{len(videos_to_process)}] Processing video: {video_id}")
            comments, page_count = fetch_comments(video_id, existing_ids)
            all_comments.extend(comments)
            print(f"[{video_id}]  {len(comments)} comments from {page_count} page(s).")
            time.sleep(1)
        except Exception as e:
            print(f"[{video_id}] Error: {e}")

    with open('vitalyzdTV_part2_comments.json', 'w', encoding='utf-8') as f:
        json.dump(all_comments, f, indent=4, ensure_ascii=False)

    print(f"\n Done! Saved {len(all_comments)} comments to {'vitalyzdTV_part2_comments.json'}")

if __name__ == "__main__":
    main()
