from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from PIL import Image


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    age = models.PositiveSmallIntegerField(default=18)
    city = models.CharField(max_length=80, default="Kwara")
    bio = models.TextField(blank=True, max_length=300)
    photo = models.ImageField(upload_to="profile_pics/", blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)  # never shown to others
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.age}, {self.city})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.photo:
            try:
                img = Image.open(self.photo.path)
                if img.height > 600 or img.width > 600:
                    img.thumbnail((600, 600))
                    img.save(self.photo.path)
            except Exception:
                pass


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile_for_new_user(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
