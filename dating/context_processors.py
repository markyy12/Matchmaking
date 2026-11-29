from .models import Message


def unread_notifications(request):
    if not request.user.is_authenticated:
        return {"unread_likes_count": 0, "unread_messages_total": 0}

    unread_likes = request.user.likes_received.filter(is_read=False).count()
    unread_msgs = (
        Message.objects.filter(match__user1=request.user, is_read=False)
        .exclude(sender=request.user)
        .count()
        + Message.objects.filter(match__user2=request.user, is_read=False)
        .exclude(sender=request.user)
        .count()
    )
    return {
        "unread_likes_count": unread_likes,
        "unread_messages_total": unread_msgs,
    }
