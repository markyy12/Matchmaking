from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "age", "city", "created_at")
    search_fields = ("user__username", "city")
    list_filter = ("city",)
