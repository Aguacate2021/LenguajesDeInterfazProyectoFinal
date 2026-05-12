"""
Vistas para users: autenticación, perfil, gestión por admin.
"""
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, LogoutView

from .forms import (BikerRegistrationForm, BikerLoginForm,
                    ProfileEditForm, AdminUserEditForm)
from .models import CustomUser


def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.role == CustomUser.Role.ADMIN)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    if request.method == 'POST':
        form = BikerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, '¡Bienvenido al club! Tu cuenta fue creada.')
            return redirect('core:dashboard')
    else:
        form = BikerRegistrationForm()
    return render(request, 'users/register.html', {'form': form})


class BikerLoginView(LoginView):
    template_name = 'users/login.html'
    authentication_form = BikerLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        messages.success(self.request, f'Bienvenido de nuevo, {self.request.user.username}.')
        return reverse_lazy('core:dashboard')


class BikerLogoutView(LogoutView):
    next_page = 'core:home'


@login_required
def profile_view(request, username=None):
    """Ver perfil propio o de otro miembro."""
    if username:
        profile_user = get_object_or_404(CustomUser, username=username)
    else:
        profile_user = request.user

    # ¿Puede el visitante actual ver datos sensibles de inscripción?
    # Reglas:
    #   - El dueño del perfil siempre los ve
    #   - Admin siempre los ve
    #   - Otros bikers aprobados los ven SOLO si el dueño está aprobado como biker
    viewer = request.user
    is_owner = viewer.id == profile_user.id
    can_view_enrollment = (
        is_owner
        or viewer.is_admin_role
        or (viewer.is_biker and profile_user.is_biker)
    )

    enrollment = None
    if can_view_enrollment:
        from enrollment.models import Enrollment
        enrollment = Enrollment.objects.filter(user=profile_user).first()

    return render(request, 'users/profile.html', {
        'profile_user': profile_user,
        'enrollment': enrollment,
        'can_view_enrollment': can_view_enrollment,
        'is_owner': is_owner,
    })


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('users:profile')
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'users/profile_edit.html', {'form': form})


@login_required
def request_biker_role(request):
    """
    Redirige al formulario completo de inscripción.
    El proceso anterior de "1 clic" fue reemplazado por la inscripción formal.
    """
    from enrollment.models import Enrollment
    existing = Enrollment.objects.filter(user=request.user).first()
    if existing:
        return redirect('enrollment:detail', pk=existing.pk)
    return redirect('enrollment:form')


# ---- Admin (gestión de usuarios desde el sitio) -----------------------

@user_passes_test(is_admin)
def admin_users_list(request):
    users = CustomUser.objects.all().order_by('-date_joined')
    return render(request, 'users/admin_users.html', {'users': users})


@user_passes_test(is_admin)
def admin_user_edit(request, pk):
    user_obj = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        form = AdminUserEditForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            messages.success(request, f'Usuario {user_obj.username} actualizado.')
            return redirect('users:admin_users')
    else:
        form = AdminUserEditForm(instance=user_obj)
    return render(request, 'users/admin_user_edit.html',
                  {'form': form, 'user_obj': user_obj})


@user_passes_test(is_admin)
def approve_biker(request, pk):
    user_obj = get_object_or_404(CustomUser, pk=pk)
    user_obj.is_approved = True
    if user_obj.role == CustomUser.Role.USER:
        user_obj.role = CustomUser.Role.BIKER
    user_obj.save()
    # Si el usuario tiene una inscripción, también marcarla como aprobada
    from enrollment.models import Enrollment
    from django.utils import timezone
    enrollment = Enrollment.objects.filter(user=user_obj).first()
    if enrollment and enrollment.status != Enrollment.Status.APPROVED:
        enrollment.status = Enrollment.Status.APPROVED
        enrollment.reviewed_at = timezone.now()
        enrollment.save()
    messages.success(request, f'{user_obj.username} ahora es Motociclista aprobado.')
    return redirect('users:admin_users')
