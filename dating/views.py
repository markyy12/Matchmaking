from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import Like, Match, Message


@login_required
def profiles(request):
    qs = (
        User.objects.select_related("profile")
        .exclude(id=request.user.id)
        .filter(profile__isnull=False)
    )

    q = request.GET.get("q", "").strip()
    city = request.GET.get("city", "").strip()
    age_range = request.GET.get("age", "").strip()

    if q:
        qs = qs.filter(
            Q(username__icontains=q)
            | Q(profile__city__icontains=q)
            | Q(profile__bio__icontains=q)
        )
    if city and city.lower() != "all":
        qs = qs.filter(profile__city__iexact=city)

    if age_range == "18-21":
        qs = qs.filter(profile__age__gte=18, profile__age__lte=21)
    elif age_range == "21-25":
        qs = qs.filter(profile__age__gte=21, profile__age__lte=25)
    elif age_range == "25+":
        qs = qs.filter(profile__age__gte=25)

    liked_ids = set(
        Like.objects.filter(from_user=request.user).values_list("to_user_id", flat=True)
    )

    matched_ids = set()
    for m in Match.objects.filter(Q(user1=request.user) | Q(user2=request.user)):
        matched_ids.add(m.other_user(request.user).id)

    context = {
        "people": qs.order_by("username"),
        "liked_ids": liked_ids,
        "matched_ids": matched_ids,
        "q": q,
        "city": city,
        "age": age_range,
    }
    return render(request, "dating/profiles.html", context)


@login_required
@require_POST
def like_user(request, user_id):
    target = get_object_or_404(User, id=user_id)
    if target == request.user:
        return JsonResponse(
            {"ok": False, "error": "You can't like yourself."}, status=400
        )

    like, created = Like.objects.get_or_create(from_user=request.user, to_user=target)

    mutual = Like.objects.filter(from_user=target, to_user=request.user).exists()
    match_id = None
    if mutual:
        m = Match.ensure_for(request.user, target)
        match_id = m.id

    return JsonResponse(
        {
            "ok": True,
            "created": created,
            "liked": True,
            "matched": mutual,
            "match_id": match_id,
        }
    )


@login_required
@require_POST
def unlike_user(request, user_id):
    Like.objects.filter(from_user=request.user, to_user_id=user_id).delete()
    return JsonResponse({"ok": True, "liked": False})


@login_required
def notifications(request):
    likes = (
        Like.objects.filter(to_user=request.user)
        .select_related("from_user__profile")
        .order_by("-created_at")
    )
    return render(request, "dating/notifications.html", {"likes": likes})


@login_required
def notifications_feed(request):
    unread = (
        Like.objects.filter(to_user=request.user, is_read=False)
        .select_related("from_user__profile")
        .order_by("-created_at")
    )
    data = [
        {
            "id": l.id,
            "from": l.from_user.username,
            "city": l.from_user.profile.city,
            "age": l.from_user.profile.age,
            "photo": l.from_user.profile.photo.url if l.from_user.profile.photo else "",
        }
        for l in unread
    ]
    return JsonResponse({"unread_count": len(data), "items": data})


@login_required
@require_POST
def mark_notifications_read(request):
    Like.objects.filter(to_user=request.user, is_read=False).update(is_read=True)
    return JsonResponse({"ok": True})


@login_required
def matches(request):
    matches_qs = (
        Match.objects.filter(Q(user1=request.user) | Q(user2=request.user))
        .select_related("user1__profile", "user2__profile")
        .prefetch_related("messages")
    )

    items = []
    for m in matches_qs:
        other = m.other_user(request.user)
        last = m.messages.last()
        unread = m.messages.filter(is_read=False).exclude(sender=request.user).count()
        items.append({"match": m, "other": other, "last": last, "unread": unread})

    return render(request, "dating/matches.html", {"items": items})


@login_required
def chat_room(request, match_id):
    match = get_object_or_404(
        Match.objects.select_related("user1__profile", "user2__profile"), id=match_id
    )
    if not match.has_user(request.user):
        return HttpResponseForbidden("You are not part of this match.")

    Message.objects.filter(match=match, is_read=False).exclude(
        sender=request.user
    ).update(is_read=True)

    other = match.other_user(request.user)
    return render(
        request,
        "dating/chat.html",
        {"match": match, "other": other, "me": request.user},
    )


@login_required
def match_history(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    if not match.has_user(request.user):
        return JsonResponse({"ok": False}, status=403)

    msgs = match.messages.select_related("sender").order_by("created_at")[:200]
    return JsonResponse(
        {
            "ok": True,
            "messages": [
                {
                    "id": m.id,
                    "sender_id": m.sender_id,
                    "sender": m.sender.username,
                    "body": m.body,
                    "created_at": m.created_at.isoformat(),
                }
                for m in msgs
            ],
        }
    )
