import requests
from config import YOUTUBE_API_KEY

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"


def is_bad_title(title: str) -> bool:
    bad_words = [
        "jukebox", "playlist", "full album", "full movie", "trailer",
        "teaser", "shorts", "live", "reaction", "review", "mix",
        "compilation", "top 10", "best of", "audio jukebox",
        "audio launch", "bgm", "scene", "dialogue", "status",
        "promo", "making", "interview", "announcement", "karaoke"
    ]
    t = title.lower()
    return any(word in t for word in bad_words)


def search_youtube(query, max_results=8):
    if not YOUTUBE_API_KEY:
        print("YouTube API key missing")
        return []

    try:
        search_params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": max_results + 25,
            "key": YOUTUBE_API_KEY,
            "videoCategoryId": "10",
            "videoEmbeddable": "true",
        }

        search_resp = requests.get(YOUTUBE_SEARCH_URL, params=search_params, timeout=10)
        print("YouTube search status:", search_resp.status_code)
        search_data = search_resp.json()

        raw_items = search_data.get("items", [])
        candidate_ids = []
        candidate_snippets = {}

        for item in raw_items:
            video_id = item.get("id", {}).get("videoId")
            snippet = item.get("snippet", {})
            title = snippet.get("title", "")

            if not video_id:
                continue
            if is_bad_title(title):
                continue

            candidate_ids.append(video_id)
            candidate_snippets[video_id] = snippet

        if not candidate_ids:
            return []

        videos_params = {
            "part": "status,snippet",
            "id": ",".join(candidate_ids),
            "key": YOUTUBE_API_KEY,
        }

        videos_resp = requests.get(YOUTUBE_VIDEOS_URL, params=videos_params, timeout=10)
        print("YouTube videos status:", videos_resp.status_code)
        videos_data = videos_resp.json()

        songs = []
        seen = set()

        for item in videos_data.get("items", []):
            video_id = item.get("id")
            snippet = item.get("snippet", {})
            status = item.get("status", {})

            if not video_id or video_id in seen:
                continue

            title = snippet.get("title", "")
            if is_bad_title(title):
                continue

            if not status.get("embeddable", False):
                continue

            songs.append({
                "title": title or "Unknown",
                "channel": snippet.get("channelTitle", "Unknown"),
                "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url", ""),
                "video_id": video_id,
                "video_url": f"https://www.youtube.com/watch?v={video_id}",
                "embed_url": f"https://www.youtube.com/embed/{video_id}",
            })

            seen.add(video_id)

            if len(songs) >= max_results:
                break

        print("Filtered songs:", songs)
        return songs

    except Exception as e:
        print("YouTube API error:", e)
        return []