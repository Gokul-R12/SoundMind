from django.http import JsonResponse

from db.database import users_col, recent_songs_col, chat_history_col, favorites_col


def require_admin(request):
    if request.session.get("role") != "admin":
        return JsonResponse({"success": False, "message": "Admin access required"}, status=403)
    return None


def get_users(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_admin(request)
    if err:
        return err

    try:
        users = list(users_col.find({}, {"password_hash": 0, "_id": 0}))

        for u in users:
            u["created_at"] = str(u.get("created_at", ""))

        return JsonResponse({
            "success": True,
            "users": users,
            "total": len(users)
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def get_analytics(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_admin(request)
    if err:
        return err

    try:
        total_users = users_col.count_documents({})
        total_plays = recent_songs_col.count_documents({})
        total_chats = chat_history_col.count_documents({})
        total_favorites = favorites_col.count_documents({})

        return JsonResponse({
            "success": True,
            "analytics": {
                "total_users": total_users,
                "total_plays": total_plays,
                "total_chats": total_chats,
                "total_favorites": total_favorites,
            }
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def recent_activity(request):
    if request.method != "GET":
        return JsonResponse({"success": False, "message": "Only GET method allowed"}, status=405)

    err = require_admin(request)
    if err:
        return err

    try:
        recent_plays = list(
            recent_songs_col.find({}, {"_id": 0})
            .sort("played_at", -1)
            .limit(20)
        )

        for r in recent_plays:
            r["played_at"] = str(r.get("played_at", ""))

        recent_chats = list(
            chat_history_col.find({}, {"_id": 0, "recommended_songs": 0})
            .sort("created_at", -1)
            .limit(20)
        )

        for c in recent_chats:
            c["created_at"] = str(c.get("created_at", ""))

        return JsonResponse({
            "success": True,
            "recent_plays": recent_plays,
            "recent_chats": recent_chats,
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)