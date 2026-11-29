from django.contrib import admin
from .models import Like, Match, Message


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("from_user", "to_user", "is_read", "created_at")
    list_filter = ("is_read",)
    search_fields = ("from_user__username", "to_user__username")


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("user1", "user2", "created_at")
    search_fields = ("user1__username", "user2__username")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("match", "sender", "body", "is_read", "created_at")
    list_filter = ("is_read",)
    search_fields = ("sender__username", "body")
