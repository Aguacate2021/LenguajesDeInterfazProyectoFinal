"""Vistas de la app core: páginas públicas y dashboard."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone

from events.models import Event
from gallery.models import GalleryImage
from members.models import Member
from users.models import CustomUser
from core.models import ClubHistory, ContactMessage
from .forms import ContactForm


def home(request):
    """Página de inicio pública."""
    recent_events = Event.objects.filter(is_public=True).order_by('-date')[:3]
    featured_images = GalleryImage.objects.filter(is_public=True).order_by('-uploaded_at')[:6]

    stats = {
        'members': CustomUser.objects.filter(role=CustomUser.Role.BIKER, is_approved=True).count(),
        'events': Event.objects.count(),
        'years': max(timezone.now().year - 2010, 1),
        'kilometers': 250000,
    }
    return render(request, 'core/home.html', {
        'recent_events': recent_events,
        'featured_images': featured_images,
        'stats': stats,
    })


def history(request):
    blocks = ClubHistory.objects.all()
    return render(request, 'core/history.html', {'blocks': blocks})


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mensaje enviado. Te contactaremos pronto.')
            return redirect('core:contact')
    else:
        form = ContactForm()
    return render(request, 'core/contact.html', {'form': form})


@login_required
def dashboard(request):
    """Dashboard que cambia según rol."""
    user = request.user

    context = {
        'recent_events': Event.objects.order_by('-date')[:5],
        'upcoming_events': Event.objects.filter(date__gte=timezone.now()).order_by('date')[:5],
    }

    if user.is_admin_role:
        from enrollment.models import Enrollment
        context.update({
            'total_users': CustomUser.objects.count(),
            'pending_bikers': CustomUser.objects.filter(
                role=CustomUser.Role.BIKER, is_approved=False
            ).count(),
            'pending_enrollments': Enrollment.objects.filter(
                status=Enrollment.Status.SUBMITTED
            ).count(),
            'total_events': Event.objects.count(),
            'total_images': GalleryImage.objects.count(),
            'unread_messages': ContactMessage.objects.filter(read=False).count(),
        })
        return render(request, 'core/dashboard_admin.html', context)

    if user.is_biker:
        context['private_gallery'] = GalleryImage.objects.filter(is_public=False).order_by('-uploaded_at')[:6]
        return render(request, 'core/dashboard_biker.html', context)

    # usuario básico
    return render(request, 'core/dashboard_user.html', context)


@login_required
def admin_messages(request):
    if not request.user.is_admin_role:
        return redirect('core:dashboard')
    msgs = ContactMessage.objects.all()
    return render(request, 'core/admin_messages.html', {'msgs': msgs})
