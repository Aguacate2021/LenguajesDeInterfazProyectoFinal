from django.contrib import admin
from .models import Member


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'motorcycle', 'city', 'years_in_club',
                    'role_in_club', 'is_active_member')
    list_filter = ('is_active_member', 'city')
    search_fields = ('name', 'motorcycle', 'nickname')
