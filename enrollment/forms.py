"""
Forms para el módulo de inscripción.
Validación backend completa por cada sección.
"""
from datetime import date
from django import forms
from django.core.exceptions import ValidationError

from .models import (Enrollment, PerfilMotociclista, Salud, Emergencia,
                     Vehiculo, Documentos, ConsentimientosLegales, FirmaDigital)

# Tamaño máximo permitido por archivo (5 MB)
MAX_FILE_SIZE = 5 * 1024 * 1024


def _styled(field, css='form-control'):
    """Inyecta clase CSS y placeholder."""
    field.widget.attrs.setdefault('class', css)
    if not field.widget.attrs.get('placeholder') and field.label:
        field.widget.attrs['placeholder'] = field.label
    return field


class BikerFormMixin:
    """Aplica estilos uniformes a todos los campos."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            w = field.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs.setdefault('class', 'form-check')
            elif isinstance(w, forms.ClearableFileInput):
                w.attrs.setdefault('class', 'form-file')
            elif isinstance(w, forms.Select):
                w.attrs.setdefault('class', 'form-control')
            elif isinstance(w, forms.Textarea):
                w.attrs.setdefault('class', 'form-control')
                w.attrs.setdefault('rows', 3)
            else:
                _styled(field)


# ----------------- SECCIÓN 1, 2, 3: Perfil completo ------------------
class PerfilForm(BikerFormMixin, forms.ModelForm):
    fecha_nacimiento = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Fecha de nacimiento',
    )

    class Meta:
        model = PerfilMotociclista
        exclude = ('enrollment',)

    def clean_edad(self):
        edad = self.cleaned_data['edad']
        if edad < 18:
            raise ValidationError('Debes ser mayor de edad para inscribirte.')
        if edad > 100:
            raise ValidationError('Edad inválida.')
        return edad

    def clean_fecha_nacimiento(self):
        fn = self.cleaned_data['fecha_nacimiento']
        if fn > date.today():
            raise ValidationError('La fecha de nacimiento no puede ser futura.')
        return fn

    def clean_documento(self):
        doc = self.cleaned_data['documento'].strip()
        if len(doc) < 5:
            raise ValidationError('El documento debe tener al menos 5 caracteres.')
        return doc

    def clean(self):
        cleaned = super().clean()
        # Coherencia edad / fecha
        fn = cleaned.get('fecha_nacimiento')
        edad = cleaned.get('edad')
        if fn and edad:
            today = date.today()
            edad_calc = today.year - fn.year - (
                (today.month, today.day) < (fn.month, fn.day)
            )
            if abs(edad_calc - edad) > 1:
                self.add_error('edad', f'La edad no coincide con la fecha de nacimiento (calculada: {edad_calc}).')
        return cleaned


# ----------------- SECCIÓN 4: Salud ------------------
class SaludForm(BikerFormMixin, forms.ModelForm):
    class Meta:
        model = Salud
        exclude = ('enrollment',)

    # Validar que si la respuesta es "sí", la especificación esté presente
    DEPENDENCIES = [
        ('es_alergico', 'alergias_detalle', 'alergias'),
        ('padecimiento_fisico', 'padecimiento_detalle', 'padecimiento'),
        ('bajo_tratamiento', 'tratamiento_detalle', 'tratamiento'),
        ('toma_medicamentos', 'medicamentos_suministro', 'forma de suministro'),
        ('seguro_medico', 'seguro_detalle', 'detalles del seguro'),
    ]

    def clean(self):
        cleaned = super().clean()
        for trigger, detail, label in self.DEPENDENCIES:
            if cleaned.get(trigger) == 'si' and not cleaned.get(detail, '').strip():
                self.add_error(detail, f'Especifica: {label}.')
        return cleaned


# ----------------- SECCIÓN 5: Emergencia ------------------
class EmergenciaForm(BikerFormMixin, forms.ModelForm):
    class Meta:
        model = Emergencia
        exclude = ('enrollment',)


# ----------------- SECCIÓN 6: Vehículo ------------------
class VehiculoForm(BikerFormMixin, forms.ModelForm):
    class Meta:
        model = Vehiculo
        exclude = ('enrollment',)

    def clean_moto_placa(self):
        return self.cleaned_data['moto_placa'].strip().upper()

    def clean_vehiculo_placa(self):
        return self.cleaned_data.get('vehiculo_placa', '').strip().upper()


# ----------------- SECCIÓN 7: Documentos ------------------
class DocumentosForm(BikerFormMixin, forms.ModelForm):
    class Meta:
        model = Documentos
        exclude = ('enrollment', 'uploaded_at')

    def _validate_size(self, file, label):
        if file and file.size > MAX_FILE_SIZE:
            raise ValidationError(
                f'{label}: el archivo excede el tamaño máximo permitido (5 MB).'
            )
        return file

    def clean_tarjeta_propiedad(self):
        return self._validate_size(self.cleaned_data.get('tarjeta_propiedad'), 'Tarjeta de propiedad')

    def clean_soat(self):
        return self._validate_size(self.cleaned_data.get('soat'), 'SOAT')

    def clean_tecnomecanica(self):
        return self._validate_size(self.cleaned_data.get('tecnomecanica'), 'Tecnomecánica')

    def clean_manifiesto_importacion(self):
        return self._validate_size(self.cleaned_data.get('manifiesto_importacion'), 'Manifiesto')

    def clean_identificacion(self):
        return self._validate_size(self.cleaned_data.get('identificacion'), 'Identificación')


# ----------------- SECCIÓN 8: Consentimientos ------------------
class ConsentimientosForm(BikerFormMixin, forms.ModelForm):
    class Meta:
        model = ConsentimientosLegales
        fields = ('liberacion_responsabilidad', 'tratamiento_datos',
                  'politica_privacidad', 'permiso_fotografias')

    def clean(self):
        cleaned = super().clean()
        required = ['liberacion_responsabilidad', 'tratamiento_datos',
                    'politica_privacidad', 'permiso_fotografias']
        for f in required:
            if not cleaned.get(f):
                self.add_error(f, 'Debes aceptar este consentimiento para continuar.')
        return cleaned


# ----------------- SECCIÓN 9: Firma ------------------
class FirmaForm(BikerFormMixin, forms.ModelForm):
    firma_data = forms.CharField(
        widget=forms.HiddenInput(),
        required=True,
        error_messages={'required': 'Debes firmar antes de enviar.'},
    )

    class Meta:
        model = FirmaDigital
        fields = ('firma_data',)

    def clean_firma_data(self):
        data = self.cleaned_data.get('firma_data', '')
        if not data.startswith('data:image/png;base64,'):
            raise ValidationError('La firma no es válida.')
        if len(data) < 200:
            raise ValidationError('La firma está vacía o es demasiado simple.')
        return data
