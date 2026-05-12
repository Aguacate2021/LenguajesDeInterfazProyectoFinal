from django.contrib import admin
from .models import GalleryImage


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_public', 'uploaded_by', 'uploaded_at')
    list_filter = ('is_public', 'category')
    search_fields = ('title', 'description')
