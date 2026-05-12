"""
Módulo de inscripción de miembros.
Estructura: 7 modelos relacionados a través de Enrollment (cabecera).
"""
from django.conf import settings
from django.core.validators import RegexValidator, FileExtensionValidator
from django.db import models


PHONE_VALIDATOR = RegexValidator(
    regex=r'^\+?[0-9\s\-()]{7,20}$',
    message='Ingresa un teléfono válido (7-20 dígitos).',
)


class Enrollment(models.Model):
    """Cabecera de inscripción - une todas las secciones."""

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Borrador'
        SUBMITTED = 'submitted', 'Enviada'
        APPROVED = 'approved', 'Aprobada'
        REJECTED = 'rejected', 'Rechazada'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='enrollment',
        null=True, blank=True,
        verbose_name='Usuario asociado',
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.SUBMITTED
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewer_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Inscripción'
        verbose_name_plural = 'Inscripciones'

    def __str__(self):
        if hasattr(self, 'perfil'):
            return f'{self.perfil.nombres} {self.perfil.apellidos} ({self.get_status_display()})'
        return f'Inscripción #{self.pk}'


# ====== SECCIÓN 1: PERFIL ======
class PerfilMotociclista(models.Model):
    """Sección 1 - Datos personales + Sección 2 (datos profesionales) + Sección 3 (contacto)."""

    SEXO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Femenino'),
        ('O', 'Otro'),
        ('N', 'Prefiero no decir'),
    ]

    enrollment = models.OneToOneField(
        Enrollment, on_delete=models.CASCADE, related_name='perfil'
    )

    # --- Sección 1: Datos personales ---
    nombres = models.CharField(max_length=100, verbose_name='Nombres')
    apellidos = models.CharField(max_length=100, verbose_name='Apellidos')
    documento = models.CharField(max_length=30, verbose_name='Documento de identidad')
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, verbose_name='Sexo')
    edad = models.PositiveIntegerField(verbose_name='Edad')
    fecha_nacimiento = models.DateField(verbose_name='Fecha de nacimiento')
    lugar_nacimiento = models.CharField(max_length=120, verbose_name='Lugar de nacimiento')
    pais_nacimiento = models.CharField(max_length=80, verbose_name='País de nacimiento')

    # --- Sección 2: Datos profesionales ---
    ocupacion = models.CharField(max_length=120, verbose_name='Ocupación')
    telefono_trabajo = models.CharField(
        max_length=30, blank=True, validators=[PHONE_VALIDATOR],
        verbose_name='Teléfono de trabajo'
    )
    correo_trabajo = models.EmailField(blank=True, verbose_name='Correo de trabajo')
    comentarios_profesionales = models.TextField(blank=True, verbose_name='Comentarios adicionales')

    # --- Sección 3: Datos de contacto ---
    direccion = models.CharField(max_length=200, verbose_name='Dirección')
    barrio = models.CharField(max_length=100, verbose_name='Barrio')
    ciudad = models.CharField(max_length=100, verbose_name='Ciudad')
    pais_residencia = models.CharField(max_length=80, verbose_name='País de residencia')
    codigo_postal = models.CharField(max_length=15, verbose_name='Código postal')
    telefono_casa = models.CharField(
        max_length=30, blank=True, validators=[PHONE_VALIDATOR],
        verbose_name='Teléfono de habitación'
    )
    telefono_movil = models.CharField(
        max_length=30, validators=[PHONE_VALIDATOR],
        verbose_name='Teléfono móvil'
    )
    correo_personal = models.EmailField(verbose_name='Correo personal')

    class Meta:
        verbose_name = 'Perfil del motociclista'
        verbose_name_plural = 'Perfiles de motociclistas'

    def __str__(self):
        return f'{self.nombres} {self.apellidos}'


# ====== SECCIÓN 4: SALUD ======
class Salud(models.Model):
    """Registro médico del motociclista."""

    SI_NO = [('si', 'Sí'), ('no', 'No')]
    GRUPOS = [
        ('O+', 'O+'), ('O-', 'O-'),
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    ]

    enrollment = models.OneToOneField(
        Enrollment, on_delete=models.CASCADE, related_name='salud'
    )
    grupo_sanguineo = models.CharField(max_length=4, choices=GRUPOS, verbose_name='Grupo sanguíneo')

    es_alergico = models.CharField(max_length=2, choices=SI_NO, verbose_name='¿Es alérgico?')
    alergias_detalle = models.TextField(blank=True, verbose_name='Especifique alergias')

    padecimiento_fisico = models.CharField(max_length=2, choices=SI_NO, verbose_name='¿Sufre padecimiento físico?')
    padecimiento_detalle = models.TextField(blank=True, verbose_name='Especifique padecimiento')

    bajo_tratamiento = models.CharField(max_length=2, choices=SI_NO, verbose_name='¿Está bajo tratamiento médico?')
    tratamiento_detalle = models.TextField(blank=True, verbose_name='Especifique tratamiento')

    toma_medicamentos = models.CharField(max_length=2, choices=SI_NO, verbose_name='¿Toma medicamentos?')
    medicamentos_suministro = models.TextField(blank=True, verbose_name='Forma de suministro')

    seguro_medico = models.CharField(max_length=2, choices=SI_NO, verbose_name='¿Posee seguro médico?')
    seguro_detalle = models.TextField(blank=True, verbose_name='Especifique seguro')

    class Meta:
        verbose_name = 'Registro de salud'
        verbose_name_plural = 'Registros de salud'


# ====== SECCIÓN 5: EMERGENCIA ======
class Emergencia(models.Model):
    """Contactos en caso de emergencia."""
    enrollment = models.OneToOneField(
        Enrollment, on_delete=models.CASCADE, related_name='emergencia'
    )

    # Primer contacto
    c1_nombres = models.CharField(max_length=100, verbose_name='Nombres')
    c1_apellidos = models.CharField(max_length=100, verbose_name='Apellidos')
    c1_parentesco = models.CharField(max_length=60, verbose_name='Parentesco')
    c1_direccion = models.CharField(max_length=200, verbose_name='Dirección')
    c1_barrio = models.CharField(max_length=100, verbose_name='Barrio')
    c1_ciudad = models.CharField(max_length=100, verbose_name='Ciudad')
    c1_pais = models.CharField(max_length=80, verbose_name='País')
    c1_telefono = models.CharField(
        max_length=30, validators=[PHONE_VALIDATOR], verbose_name='Teléfono móvil'
    )

    # Segundo contacto alternativo
    c2_nombres = models.CharField(max_length=100, verbose_name='Nombres')
    c2_apellidos = models.CharField(max_length=100, verbose_name='Apellidos')
    c2_telefono = models.CharField(
        max_length=30, validators=[PHONE_VALIDATOR], verbose_name='Teléfono móvil'
    )

    class Meta:
        verbose_name = 'Contacto de emergencia'
        verbose_name_plural = 'Contactos de emergencia'


# ====== SECCIÓN 6: VEHÍCULO ======
class Vehiculo(models.Model):
    """Información del vehículo y moto."""
    enrollment = models.OneToOneField(
        Enrollment, on_delete=models.CASCADE, related_name='vehiculo'
    )
    vehiculo_modelo = models.CharField(max_length=120, blank=True, verbose_name='Vehículo modelo')
    vehiculo_placa = models.CharField(max_length=20, blank=True, verbose_name='Vehículo placa')
    moto_modelo = models.CharField(max_length=120, verbose_name='Moto modelo')
    moto_placa = models.CharField(max_length=20, verbose_name='Moto placa')

    class Meta:
        verbose_name = 'Vehículo'
        verbose_name_plural = 'Vehículos'


# ====== SECCIÓN 7: DOCUMENTOS ======
def doc_upload_path(instance, filename):
    return f'enrollment/{instance.enrollment_id}/docs/{filename}'


ALLOWED_DOC = FileExtensionValidator(allowed_extensions=['pdf', 'jpg', 'jpeg', 'png'])


class Documentos(models.Model):
    """Documentos legales del motociclista."""
    enrollment = models.OneToOneField(
        Enrollment, on_delete=models.CASCADE, related_name='documentos'
    )
    tarjeta_propiedad = models.FileField(
        upload_to=doc_upload_path, validators=[ALLOWED_DOC],
        verbose_name='Tarjeta de propiedad',
    )
    soat = models.FileField(
        upload_to=doc_upload_path, validators=[ALLOWED_DOC],
        verbose_name='SOAT',
    )
    tecnomecanica = models.FileField(
        upload_to=doc_upload_path, validators=[ALLOWED_DOC],
        verbose_name='Revisión tecnomecánica',
    )
    manifiesto_importacion = models.FileField(
        upload_to=doc_upload_path, validators=[ALLOWED_DOC],
        verbose_name='Manifiesto de importación',
        blank=True, null=True,
    )
    identificacion = models.FileField(
        upload_to=doc_upload_path, validators=[ALLOWED_DOC],
        verbose_name='Identificación oficial',
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Documento'
        verbose_name_plural = 'Documentos'


# ====== SECCIÓN 8: CONSENTIMIENTOS ======
class ConsentimientosLegales(models.Model):
    """Aceptación de cláusulas legales."""
    enrollment = models.OneToOneField(
        Enrollment, on_delete=models.CASCADE, related_name='consentimientos'
    )
    liberacion_responsabilidad = models.BooleanField(default=False)
    tratamiento_datos = models.BooleanField(default=False)
    politica_privacidad = models.BooleanField(default=False)
    permiso_fotografias = models.BooleanField(default=False)
    aceptado_en = models.DateTimeField(auto_now_add=True)
    ip_aceptacion = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = 'Consentimientos legales'
        verbose_name_plural = 'Consentimientos legales'

    @property
    def todos_aceptados(self):
        return all([
            self.liberacion_responsabilidad,
            self.tratamiento_datos,
            self.politica_privacidad,
            self.permiso_fotografias,
        ])


# ====== SECCIÓN 9: FIRMA DIGITAL ======
class FirmaDigital(models.Model):
    """Firma digital capturada por canvas."""
    enrollment = models.OneToOneField(
        Enrollment, on_delete=models.CASCADE, related_name='firma'
    )
    # PNG base64 de la firma
    firma_data = models.TextField(
        verbose_name='Firma (base64)',
        help_text='Imagen PNG codificada en base64.'
    )
    firmado_en = models.DateTimeField(auto_now_add=True)
    ip_firma = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = 'Firma digital'
        verbose_name_plural = 'Firmas digitales'
