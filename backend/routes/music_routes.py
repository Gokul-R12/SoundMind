import json
from datetime import datetime

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from services.youtube_service import search_youtube
from db.database import recent_songs_col


def get_json_data(request):
    try:
        return json.loads(request.body.decode("utf-8"))
    except Exception:
        return {}


def require_login(request):
    if "username" not in request.session:
        return JsonResponse({"success": False, "message": "Not authenticated"}, status=401)
    return None


def trending(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        import requests
        from config import YOUTUBE_API_KEY

        url = "https://www.googleapis.com/youtube/v3/videos"
        params = {
            "part": "snippet,status",
            "chart": "mostPopular",
            "regionCode": "IN",
            "videoCategoryId": "10",
            "maxResults": 50,
            "key": YOUTUBE_API_KEY,
        }

        resp = requests.get(url, params=params, timeout=10)
        data = resp.json()

        songs = []
        seen = set()

        south_keywords = [
            "tamil", "tamizh", "kollywood", "anirudh", "yuvan",
            "ar rahman", "a.r. rahman", "gv prakash", "santhosh narayanan",
            "sid sriram", "sidsriram", "dhanush", "vijay", "ajith",
            "suriya", "karthi", "vikram", "sivakarthikeyan", "sk",
            "thalapathy", "thalapathi", "ilaiyaraaja", "ilayaraja"
        ]

        bad_words = [
            "shorts", "trailer", "teaser", "live", "reaction",
            "review", "interview", "making"
        ]

        for item in data.get("items", []):
            video_id = item.get("id")
            snippet = item.get("snippet", {})
            status = item.get("status", {})

            if not video_id or video_id in seen:
                continue

            if not status.get("embeddable", False):
                continue

            title = snippet.get("title", "")
            channel = snippet.get("channelTitle", "")
            title_lower = title.lower()
            channel_lower = channel.lower()

            if any(word in title_lower for word in bad_words):
                continue

            matched = sum(
                1 for word in south_keywords
                if word in title_lower or word in channel_lower
            )

            if matched == 0:
                continue

            songs.append({
                "title": title or "Unknown",
                "channel": channel or "Unknown",
                "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url", ""),
                "video_id": video_id,
                "video_url": f"https://www.youtube.com/watch?v={video_id}",
                "embed_url": f"https://www.youtube.com/embed/{video_id}",
            })

            seen.add(video_id)

            if len(songs) >= 15:
                break

        if len(songs) < 15:
            fallback_songs = search_youtube(
                "New Tamil hit songs official video",
                max_results=15 - len(songs)
            )

            for song in fallback_songs:
                if song["video_id"] not in seen:
                    songs.append(song)
                    seen.add(song["video_id"])

                if len(songs) >= 15:
                    break

        return JsonResponse({"success": True, "songs": songs}, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def recommendations(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        mood = request.GET.get("mood", "happy")

        query_map = {
            "happy": "Latest Tamil happy songs official video",
            "sad": "Latest Tamil sad songs official video",
            "stressed": "Latest Tamil relaxing melody songs official",
            "calm": "Latest Tamil melody songs official",
            "energetic": "Latest Tamil dance songs official video",
            "romantic": "Latest Tamil romantic songs official video",
            "lonely": "Latest Tamil emotional songs official video",
            "nostalgic": "Latest Tamil old classic songs official video",
            "focused": "Latest Tamil instrumental music official",
            "angry": "Latest Tamil soothing melody songs official",
        }

        query = query_map.get(mood, "New Tamil hit songs official video")
        songs = search_youtube(query, max_results=15)

        return JsonResponse({
            "success": True,
            "songs": songs,
            "mood": mood
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def play(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        data = get_json_data(request)

        username = request.session["username"]
        video_id = data.get("video_id", "")

        if not video_id:
            return JsonResponse({"success": False, "message": "video_id required"}, status=400)

        song_doc = {
            "username": username,
            "title": data.get("title", ""),
            "channel": data.get("channel", ""),
            "thumbnail": data.get("thumbnail", ""),
            "video_id": video_id,
            "video_url": f"https://www.youtube.com/watch?v={video_id}",
            "embed_url": f"https://www.youtube.com/embed/{video_id}",
            "mood": data.get("mood", ""),
            "played_at": datetime.utcnow(),
        }

        recent_songs_col.delete_many({"username": username, "video_id": video_id})
        recent_songs_col.insert_one(song_doc)

        return JsonResponse({
            "success": True,
            "message": "Play recorded"
        }, status=201)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)