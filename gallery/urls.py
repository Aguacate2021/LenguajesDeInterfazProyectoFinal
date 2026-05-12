from django.urls import path
from . import views

app_name = 'gallery'

urlpatterns = [
    path('', views.public_gallery, name='public'),
    path('privada/', views.private_gallery, name='private'),
    path('subir/', views.image_upload, name='upload'),
    path('<int:pk>/', views.image_detail, name='image_detail'),
    path('<int:pk>/eliminar/', views.image_delete, name='image_delete'),
]
