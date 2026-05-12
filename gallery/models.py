"""Modelos para la galería."""
from django.conf import settings
from django.db import models


class GalleryImage(models.Model):
    class Category(models.TextChoices):
        BIKES = 'bikes', 'Motocicletas'
        EVENTS = 'events', 'Eventos'
        ROUTES = 'routes', 'Rutas'
        BROTHERHOOD = 'brotherhood', 'Hermandad'
        OTHER = 'other', 'Otro'

    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(blank=True, verbose_name='Descripción')
    image = models.ImageField(upload_to='gallery/', verbose_name='Imagen')
    is_public = models.BooleanField(default=True, verbose_name='¿Pública?')
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.OTHER
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='gallery_uploads',
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Imagen de galería'
        verbose_name_plural = 'Imágenes de galería'

    def __str__(self):
        return self.title
