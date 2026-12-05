from django.urls import path

from . import views

app_name = 'ventas'

urlpatterns = [
    path('', views.listar, name='listar'),
    path('nueva/', views.crear, name='crear'),
    path('<int:pk>/', views.detalle, name='detalle'),
]
