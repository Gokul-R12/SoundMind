import json
from datetime import datetime

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from services.mood_service import detect_mood, get_mood_query, get_mood_reply
from services.youtube_service import search_youtube
from db.database import chat_history_col


def get_json_data(request):
    try:
        return json.loads(request.body.decode("utf-8"))
    except Exception:
        return {}


def require_login(request):
    if "username" not in request.session:
        return JsonResponse({"success": False, "message": "Not authenticated"}, status=401)
    return None


@csrf_exempt
def analyze(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        data = get_json_data(request)

        user_message = data.get("message", "").strip()

        if not user_message:
            return JsonResponse({"success": False, "message": "Message is required"}, status=400)

        username = request.session["username"]

        mood = detect_mood(user_message)
        reply = get_mood_reply(mood)
        query = get_mood_query(mood)
        songs = search_youtube(query, max_results=5)

        chat_doc = {
            "username": username,
            "user_message": user_message,
            "detected_mood": mood,
            "bot_reply": reply,
            "recommended_songs": songs,
            "created_at": datetime.utcnow(),
        }

        chat_history_col.insert_one(chat_doc)

        return JsonResponse({
            "success": True,
            "mood": mood,
            "reply": reply,
            "songs": songs,
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def history(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_login(request)
    if err:
        return err

    try:
        username = request.session["username"]

        chats = list(
            chat_history_col.find(
                {"username": username},
                {"_id": 0, "recommended_songs": 0}
            )
            .sort("created_at", -1)
            .limit(20)
        )

        for c in chats:
            c["created_at"] = str(c.get("created_at", ""))

        return JsonResponse({
            "success": True,
            "history": chats
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)