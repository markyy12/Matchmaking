from django.conf import settings
from django.db import models
from django.db.models import UniqueConstraint


class Like(models.Model):
    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes_sent"
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="likes_received",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        unique_together = ("from_user", "to_user")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.from_user} → {self.to_user}"


class Match(models.Model):
    user1 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="matches_as_user1",
    )
    user2 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="matches_as_user2",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            UniqueConstraint(fields=["user1", "user2"], name="unique_match_pair")
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user1} ↔ {self.user2}"

    @staticmethod
    def canonical_pair(a, b):
        return (a, b) if a.id < b.id else (b, a)

    @classmethod
    def ensure_for(cls, a, b):
        u1, u2 = cls.canonical_pair(a, b)
        obj, _ = cls.objects.get_or_create(user1=u1, user2=u2)
        return obj

    @classmethod
    def between(cls, a, b):
        u1, u2 = cls.canonical_pair(a, b)
        return cls.objects.filter(user1=u1, user2=u2).first()

    def other_user(self, me):
        return self.user2 if self.user1_id == me.id else self.user1

    def has_user(self, user):
        return user.id in (self.user1_id, self.user2_id)


class Message(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="messages_sent"
    )
    body = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["match", "created_at"])]

    def __str__(self):
        return f"{self.sender}: {self.body[:30]}"
