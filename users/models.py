"""
Modelos para la app users: usuario personalizado con sistema de roles.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Usuario extendido con roles propios del club."""

    class Role(models.TextChoices):
        VISITOR = 'visitor', 'Visitante'
        USER = 'user', 'Usuario'
        BIKER = 'biker', 'Motociclista'
        ADMIN = 'admin', 'Administrador'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER,
        verbose_name='Rol',
    )
    profile_image = models.ImageField(
        upload_to='profiles/', blank=True, null=True, verbose_name='Foto de perfil'
    )
    bio = models.TextField(blank=True, verbose_name='Biografía biker')
    city = models.CharField(max_length=100, blank=True, verbose_name='Ciudad')
    motorcycle = models.CharField(max_length=120, blank=True, verbose_name='Motocicleta')
    displacement = models.CharField(max_length=50, blank=True, verbose_name='Cilindrada')
    years_in_club = models.PositiveIntegerField(default=0, verbose_name='Años en el club')
    is_approved = models.BooleanField(
        default=False,
        verbose_name='Aprobado',
        help_text='Indica si un motociclista ha sido aprobado por un admin.',
    )

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    @property
    def is_biker(self):
        return self.role == self.Role.BIKER and self.is_approved

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    @property
    def is_basic_user(self):
        return self.role == self.Role.USER

    def get_role_display_badge(self):
        return {
            self.Role.ADMIN: 'badge-admin',
            self.Role.BIKER: 'badge-biker',
            self.Role.USER: 'badge-user',
            self.Role.VISITOR: 'badge-visitor',
        }.get(self.role, 'badge-user')

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'
