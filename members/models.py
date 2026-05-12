"""
Modelo Member: ficha pública/interna de motociclista del club.
Está separado del usuario para permitir miembros honorarios sin cuenta.
"""
from django.conf import settings
from django.db import models


class Member(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='member_profile',
        null=True, blank=True,
    )
    name = models.CharField(max_length=150, verbose_name='Nombre')
    motorcycle = models.CharField(max_length=120, verbose_name='Motocicleta')
    displacement = models.CharField(max_length=50, verbose_name='Cilindrada', blank=True)
    city = models.CharField(max_length=120, verbose_name='Ciudad')
    years_in_club = models.PositiveIntegerField(default=0, verbose_name='Años en el club')
    photo = models.ImageField(upload_to='members/', blank=True, null=True)
    nickname = models.CharField(max_length=80, blank=True, verbose_name='Apodo')
    role_in_club = models.CharField(
        max_length=80, blank=True, verbose_name='Cargo en el club',
        help_text='Ej: Presidente, Vicepresidente, Road Captain'
    )
    bio = models.TextField(blank=True)
    is_active_member = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-years_in_club', 'name']
        verbose_name = 'Miembro'
        verbose_name_plural = 'Miembros'

    def __str__(self):
        return self.name
