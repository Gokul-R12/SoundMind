from django.urls import path
from routes import auth_routes, user_routes, music_routes, chat_routes, admin_routes

urlpatterns = [

    # AUTH
    path("api/auth/register", auth_routes.register),
    path("api/auth/login", auth_routes.login),
    path("api/auth/admin-login", auth_routes.admin_login),
    path("api/auth/logout", auth_routes.logout),
    path("api/auth/forgot-password/verify", auth_routes.verify_recovery),
    path("api/auth/reset-password", auth_routes.reset_password),

    # USER
    path("api/user/profile", user_routes.get_profile),
    path("api/user/recent-songs", user_routes.get_recent_songs),
    path("api/user/favorites", user_routes.get_favorites),
    path("api/user/favorites/add", user_routes.add_favorite),
    path("api/user/favorites/remove", user_routes.remove_favorite),

    # MUSIC
    path("api/music/trending", music_routes.trending),
    path("api/music/recommendations", music_routes.recommendations),
    path("api/music/play", music_routes.play),

    # CHAT
    path("api/chat/analyze", chat_routes.analyze),
    path("api/chat/history", chat_routes.history),

    # ADMIN
    path("api/admin/users", admin_routes.get_users),
    path("api/admin/analytics", admin_routes.get_analytics),
    path("api/admin/recent-activity", admin_routes.recent_activity),
]