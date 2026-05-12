from django.contrib import admin
from .models import (Enrollment, PerfilMotociclista, Salud, Emergencia,
                     Vehiculo, Documentos, ConsentimientosLegales, FirmaDigital)


class PerfilInline(admin.StackedInline):
    model = PerfilMotociclista; extra = 0; can_delete = False


class SaludInline(admin.StackedInline):
    model = Salud; extra = 0; can_delete = False


class EmergenciaInline(admin.StackedInline):
    model = Emergencia; extra = 0; can_delete = False


class VehiculoInline(admin.StackedInline):
    model = Vehiculo; extra = 0; can_delete = False


class DocumentosInline(admin.StackedInline):
    model = Documentos; extra = 0; can_delete = False


class ConsentInline(admin.StackedInline):
    model = ConsentimientosLegales; extra = 0; can_delete = False


class FirmaInline(admin.StackedInline):
    model = FirmaDigital; extra = 0; can_delete = False
    readonly_fields = ('firma_data', 'firmado_en', 'ip_firma')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'status', 'submitted_at', 'reviewed_at')
    list_filter = ('status',)
    search_fields = ('perfil__nombres', 'perfil__apellidos', 'perfil__documento')
    inlines = [PerfilInline, SaludInline, EmergenciaInline, VehiculoInline,
               DocumentosInline, ConsentInline, FirmaInline]
