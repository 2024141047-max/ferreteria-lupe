from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Perfil


@receiver(post_save, sender=User)
def crear_perfil(sender, instance, created, **kwargs):
    """Cada vez que se crea un User, se le crea automaticamente un Perfil con rol CLIENTE por defecto."""
    if created:
        Perfil.objects.get_or_create(user=instance)
