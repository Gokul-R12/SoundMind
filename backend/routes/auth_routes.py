import json
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from werkzeug.security import generate_password_hash, check_password_hash

from db.database import users_col
from config import ADMIN_USERNAME, ADMIN_PASSWORD


def get_json_data(request):
    try:
        return json.loads(request.body.decode("utf-8"))
    except Exception:
        return {}


@csrf_exempt
def register(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    try:
        data = get_json_data(request)

        required = ["full_name", "username", "email", "password", "confirm_password"]
        for field in required:
            if not data.get(field, "").strip():
                return JsonResponse({"success": False, "message": f"{field} is required"}, status=400)

        if data["password"] != data["confirm_password"]:
            return JsonResponse({"success": False, "message": "Passwords do not match"}, status=400)

        if users_col.find_one({"username": data["username"].strip()}):
            return JsonResponse({"success": False, "message": "Username already taken"}, status=400)

        if users_col.find_one({"email": data["email"].strip()}):
            return JsonResponse({"success": False, "message": "Email already registered"}, status=400)

        user = {
            "full_name": data["full_name"].strip(),
            "username": data["username"].strip(),
            "email": data["email"].strip(),
            "password_hash": generate_password_hash(data["password"]),
            "favorite_artist": data.get("favorite_artist", "").strip(),
            "favorite_song": data.get("favorite_song", "").strip(),
            "favorite_genre": data.get("favorite_genre", "").strip(),
            "preferred_language": data.get("preferred_language", "Tamil").strip(),
            "role": "user",
            "created_at": datetime.utcnow(),
        }

        users_col.insert_one(user)

        return JsonResponse(
            {"success": True, "message": "Registration successful! Please log in."},
            status=201
        )

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def login(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    try:
        data = get_json_data(request)

        username = data.get("username", "").strip()
        password = data.get("password", "")

        if not username or not password:
            return JsonResponse({"success": False, "message": "Username and password required"}, status=400)

        user = users_col.find_one({"username": username})

        if not user or not check_password_hash(user["password_hash"], password):
            return JsonResponse({"success": False, "message": "Invalid credentials"}, status=401)

        request.session["username"] = username
        request.session["role"] = user.get("role", "user")

        return JsonResponse({
            "success": True,
            "message": "Login successful",
            "username": username,
            "full_name": user["full_name"]
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def admin_login(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    try:
        data = get_json_data(request)

        username = data.get("username", "").strip()
        password = data.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            request.session["username"] = ADMIN_USERNAME
            request.session["role"] = "admin"

            return JsonResponse({
                "success": True,
                "message": "Admin login successful"
            }, status=200)

        return JsonResponse({"success": False, "message": "Invalid admin credentials"}, status=401)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def logout(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    request.session.flush()

    return JsonResponse({
        "success": True,
        "message": "Logged out"
    }, status=200)


@csrf_exempt
def verify_recovery(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    try:
        data = get_json_data(request)

        username = data.get("username", "").strip()
        user = users_col.find_one({"username": username})

        if not user:
            return JsonResponse({"success": False, "message": "User not found"}, status=404)

        checks = [
            data.get("favorite_artist", "").strip().lower() == user.get("favorite_artist", "").lower(),
            data.get("favorite_song", "").strip().lower() == user.get("favorite_song", "").lower(),
            data.get("favorite_genre", "").strip().lower() == user.get("favorite_genre", "").lower(),
        ]

        if not all(checks):
            return JsonResponse({"success": False, "message": "Security answers do not match"}, status=401)

        request.session["reset_user"] = username

        return JsonResponse({
            "success": True,
            "message": "Verification successful"
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def reset_password(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST method allowed"}, status=405)

    try:
        reset_user = request.session.get("reset_user")

        if not reset_user:
            return JsonResponse({
                "success": False,
                "message": "Session expired. Please verify again."
            }, status=401)

        data = get_json_data(request)

        new_password = data.get("new_password", "")
        confirm = data.get("confirm_password", "")

        if not new_password or new_password != confirm:
            return JsonResponse({"success": False, "message": "Passwords do not match"}, status=400)

        users_col.update_one(
            {"username": reset_user},
            {"$set": {"password_hash": generate_password_hash(new_password)}}
        )

        request.session.pop("reset_user", None)

        return JsonResponse({
            "success": True,
            "message": "Password reset successful"
        }, status=200)

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)