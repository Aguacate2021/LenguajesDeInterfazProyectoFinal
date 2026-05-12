"""
Vistas de la app members.

Ahora el "directorio de miembros" se construye automáticamente con los
usuarios que tienen rol BIKER + is_approved=True.
Ya no hay creación manual de miembros por el admin: los bikers aparecen
aquí cuando el admin aprueba su inscripción.
"""
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from users.models import CustomUser


def member_list(request):
    """Listado público: usuarios con rol biker aprobado."""
    members = CustomUser.objects.filter(
        role=CustomUser.Role.BIKER,
        is_approved=True,
        is_active=True,
    ).order_by('-years_in_club', 'username')
    return render(request, 'members/member_list.html', {'members': members})


def member_detail(request, pk):
    """
    Detalle de un miembro.
    Aplica control de acceso por rol:
    - Owner/admin: ve todo
    - Otros bikers aprobados: ven todo
    - User regular / no logueado: ve perfil básico + bloqueo en info de inscripción
    """
    member = get_object_or_404(
        CustomUser, pk=pk,
        role=CustomUser.Role.BIKER, is_approved=True
    )

    viewer = request.user
    is_owner = viewer.is_authenticated and viewer.id == member.id
    can_view_enrollment = viewer.is_authenticated and (
        is_owner or viewer.is_admin_role or viewer.is_biker
    )

    enrollment = None
    if can_view_enrollment:
        from enrollment.models import Enrollment
        enrollment = Enrollment.objects.filter(user=member).first()

    return render(request, 'members/member_detail.html', {
        'member': member,
        'enrollment': enrollment,
        'can_view_enrollment': can_view_enrollment,
        'is_owner': is_owner,
    })
