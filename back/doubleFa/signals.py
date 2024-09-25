# Автоматически создает код, когда создается новый пользователь. Defines a signal that listens for the post_save signal of the UserProfile model
# When a new UserProfile is created, a corresponding Code object is also created for it
# The use of post_save signals is a Django feature that allows you to execute actions automatically after certain events (like saving a model).
from pong.models import UserProfile
from .models import Code
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=UserProfile)
def post_save_generate_code(sender, instance, created, *args, **kwargs):
	if created:
		Code.objects.create(user=instance)