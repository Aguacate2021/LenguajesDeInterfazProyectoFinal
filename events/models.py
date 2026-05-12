"""Modelos para la app events."""
from django.conf import settings
from django.db import models
from django.utils import timezone


class Event(models.Model):
    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    date = models.DateTimeField(verbose_name='Fecha')
    location = models.CharField(max_length=200, verbose_name='Ubicación')
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    is_public = models.BooleanField(default=True, verbose_name='¿Público?')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='events_created',
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='events_participating',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        verbose_name = 'Evento'
        verbose_name_plural = 'Eventos'

    @property
    def is_past(self):
        return self.date < timezone.now()

    @property
    def participants_count(self):
        return self.participants.count()

    def __str__(self):
        return self.title
