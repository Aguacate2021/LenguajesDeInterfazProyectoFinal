from django.urls import path
from . import views

app_name = 'enrollment'

urlpatterns = [
    path('inscripcion/', views.enrollment_form, name='form'),
    path('inscripcion/<int:pk>/', views.enrollment_detail, name='detail'),
    path('admin-panel/inscripciones/', views.enrollment_list, name='list_admin'),
    path('admin-panel/inscripciones/<int:pk>/<str:action>/',
         views.enrollment_review, name='review'),
]
