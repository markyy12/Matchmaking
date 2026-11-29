from django.urls import path
from . import views

app_name = "dating"

urlpatterns = [
    path("profiles/", views.profiles, name="profiles"),
    path("like/<int:user_id>/", views.like_user, name="like"),
    path("unlike/<int:user_id>/", views.unlike_user, name="unlike"),
    path("notifications/", views.notifications, name="notifications"),
    path("api/notifications/", views.notifications_feed, name="notifications_feed"),
    path(
        "api/notifications/read/",
        views.mark_notifications_read,
        name="mark_notifications_read",
    ),
    path("matches/", views.matches, name="matches"),
    path("chat/<int:match_id>/", views.chat_room, name="chat_room"),
    path("api/chat/<int:match_id>/", views.match_history, name="match_history"),
]
