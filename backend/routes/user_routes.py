import json
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from db.database import users_col, recent_songs_col, favorites_col


def get_json_data(request):
    try:
        return json.loads(request.body.decode("utf-8"))
    except Exception:
        return {}


def require_login(request):
    if "username" not in request.session:
        return JsonResponse({"success": False, "message": "Not authenticated"}, status=401)
    return None


def get_profile(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        username = request.session["username"]
        user = users_col.find_one({"username": username}, {"password_hash": 0, "_id": 0})

        if not user:
            return JsonResponse({"success": False, "message": "User not found"}, status=404)

        user["created_at"] = str(user.get("created_at", ""))

        return JsonResponse({"success": True, "user": user}, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def get_recent_songs(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        username = request.session["username"]

        songs = list(
            recent_songs_col.find({"username": username}, {"_id": 0})
            .sort("played_at", -1)
            .limit(10)
        )

        for s in songs:
            s["played_at"] = str(s.get("played_at", ""))

        return JsonResponse({"success": True, "songs": songs}, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def get_favorites(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        username = request.session["username"]

        favs = list(
            favorites_col.find({"username": username}, {"_id": 0})
            .sort("added_at", -1)
            .limit(20)
        )

        for f in favs:
            f["added_at"] = str(f.get("added_at", ""))

        return JsonResponse({"success": True, "favorites": favs}, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def add_favorite(request):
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

        existing = favorites_col.find_one({"username": username, "video_id": video_id})

        if existing:
            return JsonResponse({"success": False, "message": "Already in favorites"}, status=200)

        fav = {
            "username": username,
            "title": data.get("title", ""),
            "channel": data.get("channel", ""),
            "thumbnail": data.get("thumbnail", ""),
            "video_id": video_id,
            "video_url": data.get("video_url", ""),
            "embed_url": f"https://www.youtube.com/embed/{video_id}",
            "added_at": datetime.utcnow(),
        }

        favorites_col.insert_one(fav)

        return JsonResponse({"success": True, "message": "Added to favorites"}, status=201)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def remove_favorite(request):
    if request.method != "DELETE":
        return JsonResponse({"success": False, "message": "Only DELETE method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        data = get_json_data(request)

        username = request.session["username"]
        video_id = data.get("video_id", "")

        if not video_id:
            return JsonResponse({"success": False, "message": "video_id required"}, status=400)

        favorites_col.delete_one({"username": username, "video_id": video_id})

        return JsonResponse({"success": True, "message": "Removed from favorites"}, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)