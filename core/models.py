"""Modelos para la app core."""
from django.db import models


class ContactMessage(models.Model):
    name = models.CharField(max_length=120, verbose_name='Nombre')
    email = models.EmailField(verbose_name='Correo')
    message = models.TextField(verbose_name='Mensaje')
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Mensaje de contacto'
        verbose_name_plural = 'Mensajes de contacto'

    def __str__(self):
        return f'{self.name} - {self.email}'


class ClubHistory(models.Model):
    """Bloques editables de historia del club."""
    title = models.CharField(max_length=200)
    content = models.TextField()
    order = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='history/', blank=True, null=True)

    class Meta:
        ordering = ['order']
        verbose_name = 'Bloque de historia'
        verbose_name_plural = 'Bloques de historia'

    def __str__(self):
        return self.title
