from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('historia/', views.history, name='history'),
    path('contacto/', views.contact, name='contact'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-panel/messages/', views.admin_messages, name='admin_messages'),
]
