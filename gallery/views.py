"""Vistas de gallery."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404

from .models import GalleryImage
from .forms import GalleryImageForm


def public_gallery(request):
    images = GalleryImage.objects.filter(is_public=True)
    return render(request, 'gallery/public_gallery.html', {'images': images})


@login_required
def private_gallery(request):
    if not (request.user.is_biker or request.user.is_admin_role):
        messages.error(request, 'Galería exclusiva para motociclistas aprobados.')
        return redirect('gallery:public')
    images = GalleryImage.objects.filter(is_public=False)
    return render(request, 'gallery/private_gallery.html', {'images': images})


@login_required
def image_detail(request, pk):
    image = get_object_or_404(GalleryImage, pk=pk)
    if not image.is_public and not (request.user.is_biker or request.user.is_admin_role):
        messages.error(request, 'Imagen privada.')
        return redirect('gallery:public')
    return render(request, 'gallery/image_detail.html', {'image': image})


@login_required
def image_upload(request):
    if not (request.user.is_biker or request.user.is_admin_role):
        messages.error(request, 'Necesitas ser motociclista aprobado para subir fotos.')
        return redirect('gallery:public')
    if request.method == 'POST':
        form = GalleryImageForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            img = form.save(commit=False)
            img.uploaded_by = request.user
            img.save()
            destino = 'pública' if img.is_public else 'privada'
            messages.success(request, f'Imagen subida a galería {destino}.')
            return redirect('gallery:image_detail', pk=img.pk)
    else:
        form = GalleryImageForm(user=request.user)
    return render(request, 'gallery/image_upload.html', {'form': form})


def can_admin(user):
    return user.is_authenticated and user.is_admin_role


@user_passes_test(can_admin)
def image_delete(request, pk):
    img = get_object_or_404(GalleryImage, pk=pk)
    if request.method == 'POST':
        img.delete()
        messages.success(request, 'Imagen eliminada.')
        return redirect('gallery:public')
    return render(request, 'gallery/image_confirm_delete.html', {'image': img})
