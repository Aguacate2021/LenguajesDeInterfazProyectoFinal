"""Vistas del módulo de inscripción."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from users.models import CustomUser
from .forms import (PerfilForm, SaludForm, EmergenciaForm, VehiculoForm,
                    DocumentosForm, ConsentimientosForm, FirmaForm)
from .models import (Enrollment, PerfilMotociclista, Salud, Emergencia,
                     Vehiculo, Documentos, ConsentimientosLegales, FirmaDigital)


def _get_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def enrollment_form(request):
    """Formulario completo de inscripción. Accesible para visitantes también."""
    if request.user.is_authenticated:
        existing = Enrollment.objects.filter(user=request.user).first()
        if existing:
            return redirect('enrollment:detail', pk=existing.pk)

    # Storage temporal de archivos subidos en POSTs previos con errores
    # (los inputs file no pueden re-renderizarse con un valor, así que los preservamos)
    import os, uuid
    from django.core.files.storage import default_storage
    from django.core.files.base import ContentFile
    TEMP_KEY = 'enrollment_temp_files'
    temp_files = request.session.get(TEMP_KEY, {})

    if request.method == 'POST':
        # Combinar archivos nuevos con archivos previamente subidos
        merged_files = request.FILES.copy()
        for field_name, temp_path in list(temp_files.items()):
            if field_name not in merged_files and default_storage.exists(temp_path):
                # Si el usuario no subió nuevo archivo y hay uno previo, reusarlo
                from django.core.files.uploadedfile import SimpleUploadedFile
                with default_storage.open(temp_path, 'rb') as f:
                    file_data = f.read()
                original_name = os.path.basename(temp_path).split('__', 1)[-1]
                merged_files[field_name] = SimpleUploadedFile(
                    original_name, file_data,
                    content_type='application/octet-stream'
                )

        perfil_form = PerfilForm(request.POST, prefix='perfil')
        salud_form = SaludForm(request.POST, prefix='salud')
        emergencia_form = EmergenciaForm(request.POST, prefix='emergencia')
        vehiculo_form = VehiculoForm(request.POST, prefix='vehiculo')
        documentos_form = DocumentosForm(request.POST, merged_files, prefix='docs')
        consent_form = ConsentimientosForm(request.POST, prefix='consent')
        firma_form = FirmaForm(request.POST, prefix='firma')

        forms_list = [perfil_form, salud_form, emergencia_form, vehiculo_form,
                      documentos_form, consent_form, firma_form]

        if all(f.is_valid() for f in forms_list):
            with transaction.atomic():
                enrollment = Enrollment.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    status=Enrollment.Status.SUBMITTED,
                )
                for form in (perfil_form, salud_form, emergencia_form,
                             vehiculo_form, documentos_form):
                    obj = form.save(commit=False)
                    obj.enrollment = enrollment
                    obj.save()

                consent = consent_form.save(commit=False)
                consent.enrollment = enrollment
                consent.ip_aceptacion = _get_ip(request)
                consent.save()

                firma = firma_form.save(commit=False)
                firma.enrollment = enrollment
                firma.ip_firma = _get_ip(request)
                firma.save()

                if request.user.is_authenticated and request.user.role == CustomUser.Role.USER:
                    request.user.role = CustomUser.Role.BIKER
                    request.user.is_approved = False
                    request.user.save()

                # Limpiar archivos temporales
                for temp_path in temp_files.values():
                    try:
                        default_storage.delete(temp_path)
                    except Exception:
                        pass
                request.session.pop(TEMP_KEY, None)

            messages.success(request,
                '¡Inscripción enviada! Un administrador revisará tu solicitud y te notificará.')
            return redirect('enrollment:detail', pk=enrollment.pk)
        else:
            # Hay errores - guardar los archivos válidos para no perderlos
            for field_name in ['tarjeta_propiedad', 'soat', 'tecnomecanica',
                               'manifiesto_importacion', 'identificacion']:
                full_name = f'docs-{field_name}'
                uploaded = request.FILES.get(full_name)
                if uploaded:
                    # Validar individualmente antes de guardar
                    ext = os.path.splitext(uploaded.name)[1].lower().lstrip('.')
                    if ext in {'pdf', 'jpg', 'jpeg', 'png'} and uploaded.size <= 5 * 1024 * 1024:
                        # Eliminar el viejo si existía
                        old = temp_files.get(full_name)
                        if old and default_storage.exists(old):
                            try:
                                default_storage.delete(old)
                            except Exception:
                                pass
                        # Guardar el nuevo
                        unique = f'enrollment_tmp/{uuid.uuid4().hex}__{uploaded.name}'
                        saved_path = default_storage.save(unique, ContentFile(uploaded.read()))
                        temp_files[full_name] = saved_path
            request.session[TEMP_KEY] = temp_files
            request.session.modified = True

            messages.error(request,
                'Hay errores en el formulario. Revisa las secciones marcadas en rojo.')
    else:
        perfil_form = PerfilForm(prefix='perfil')
        salud_form = SaludForm(prefix='salud')
        emergencia_form = EmergenciaForm(prefix='emergencia')
        vehiculo_form = VehiculoForm(prefix='vehiculo')
        documentos_form = DocumentosForm(prefix='docs')
        consent_form = ConsentimientosForm(prefix='consent')
        firma_form = FirmaForm(prefix='firma')

    # Detectar sección con errores
    forms_list = [perfil_form, salud_form, emergencia_form, vehiculo_form,
                  documentos_form, consent_form, firma_form]
    error_section = None
    for idx, f in enumerate(forms_list, start=1):
        if f.is_bound and not f.is_valid():
            error_section = idx
            break

    # Construir info de archivos ya subidos (para mostrar al usuario)
    saved_files_info = {}
    for field_name, temp_path in temp_files.items():
        original = os.path.basename(temp_path).split('__', 1)[-1]
        saved_files_info[field_name] = original

    return render(request, 'enrollment/form.html', {
        'perfil_form': perfil_form,
        'salud_form': salud_form,
        'emergencia_form': emergencia_form,
        'vehiculo_form': vehiculo_form,
        'documentos_form': documentos_form,
        'consent_form': consent_form,
        'firma_form': firma_form,
        'error_section': error_section,
        'saved_files_info': saved_files_info,
    })


@login_required
def enrollment_detail(request, pk):
    """Detalle de inscripción - el dueño puede verla, los admin también."""
    enrollment = get_object_or_404(Enrollment, pk=pk)
    if not (request.user.is_admin_role or enrollment.user_id == request.user.id):
        messages.error(request, 'No tienes acceso a esta inscripción.')
        return redirect('core:dashboard')
    return render(request, 'enrollment/detail.html', {'enrollment': enrollment})


def _can_admin(user):
    return user.is_authenticated and user.is_admin_role


@user_passes_test(_can_admin)
def enrollment_list(request):
    enrollments = Enrollment.objects.select_related('perfil', 'user').all()
    return render(request, 'enrollment/list_admin.html', {'enrollments': enrollments})


@user_passes_test(_can_admin)
def enrollment_review(request, pk, action):
    """Aprobar o rechazar inscripción."""
    enrollment = get_object_or_404(Enrollment, pk=pk)
    if action == 'approve':
        enrollment.status = Enrollment.Status.APPROVED
        if enrollment.user:
            u = enrollment.user
            u.role = CustomUser.Role.BIKER
            u.is_approved = True
            # Sincronizar datos básicos del enrollment con el perfil del usuario
            # para que aparezcan en el directorio de miembros
            try:
                perfil = enrollment.perfil
                vehiculo = enrollment.vehiculo
                if not u.first_name and perfil.nombres:
                    u.first_name = perfil.nombres
                if not u.last_name and perfil.apellidos:
                    u.last_name = perfil.apellidos
                if not u.city and perfil.ciudad:
                    u.city = perfil.ciudad
                if not u.motorcycle and vehiculo.moto_modelo:
                    u.motorcycle = vehiculo.moto_modelo
            except Exception:
                pass
            u.save()
        messages.success(request, f'Inscripción de {enrollment} aprobada. El usuario ahora aparece en el directorio.')
    elif action == 'reject':
        enrollment.status = Enrollment.Status.REJECTED
        if enrollment.user:
            enrollment.user.is_approved = False
            enrollment.user.save()
        messages.info(request, f'Inscripción de {enrollment} rechazada.')
    enrollment.reviewed_at = timezone.now()
    enrollment.save()
    return redirect('enrollment:list_admin')
