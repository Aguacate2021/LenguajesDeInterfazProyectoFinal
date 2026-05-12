from django.contrib import admin
from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'location', 'is_public', 'created_by')
    list_filter = ('is_public', 'date')
    search_fields = ('title', 'location')
    filter_horizontal = ('participants',)
