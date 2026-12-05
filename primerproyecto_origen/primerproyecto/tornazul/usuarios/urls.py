from django.urls import path

from . import views

app_name = 'usuarios'

urlpatterns = [
    path('', views.listar, name='listar'),
    path('nuevo/', views.crear, name='crear'),
    path('<int:pk>/editar/', views.editar, name='editar'),
    path('<int:pk>/eliminar/', views.eliminar, name='eliminar'),
]
