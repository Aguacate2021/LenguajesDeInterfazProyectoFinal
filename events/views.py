"""Vistas de events: listado, detalle, CRUD para admin/bikers."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404

from .models import Event
from .forms import EventForm
from users.models import CustomUser


def can_manage_events(user):
    return user.is_authenticated and (user.is_superuser or user.is_admin_role)


def event_list(request):
    """Eventos públicos para todos. Los privados solo para miembros."""
    if request.user.is_authenticated and (request.user.is_biker or request.user.is_admin_role):
        events = Event.objects.all()
    else:
        events = Event.objects.filter(is_public=True)
    return render(request, 'events/event_list.html', {'events': events})


def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    # control de acceso para eventos privados
    if not event.is_public:
        if not request.user.is_authenticated or not (
            request.user.is_biker or request.user.is_admin_role
        ):
            messages.error(request, 'Este evento es exclusivo para miembros.')
            return redirect('events:list')
    return render(request, 'events/event_detail.html', {'event': event})


@login_required
def event_join(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if not (request.user.is_biker or request.user.is_admin_role):
        messages.error(request, 'Solo motociclistas aprobados pueden unirse a eventos.')
        return redirect('events:detail', pk=pk)
    if request.user in event.participants.all():
        event.participants.remove(request.user)
        messages.info(request, 'Has salido del evento.')
    else:
        event.participants.add(request.user)
        messages.success(request, '¡Te has unido al evento!')
    return redirect('events:detail', pk=pk)


@user_passes_test(can_manage_events)
def event_create(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            messages.success(request, 'Evento creado correctamente.')
            return redirect('events:detail', pk=event.pk)
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Crear'})


@user_passes_test(can_manage_events)
def event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Evento actualizado.')
            return redirect('events:detail', pk=event.pk)
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html',
                  {'form': form, 'action': 'Editar', 'event': event})


@user_passes_test(can_manage_events)
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Evento eliminado.')
        return redirect('events:list')
    return render(request, 'events/event_confirm_delete.html', {'event': event})
