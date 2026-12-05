from django.urls import path

from . import views

app_name = 'catalogo'

urlpatterns = [
    # Categorías
    path('categorias/', views.CategoriaListar.as_view(), name='categoria_listar'),
    path('categorias/nueva/', views.CategoriaCrear.as_view(), name='categoria_crear'),
    path('categorias/<int:pk>/editar/', views.CategoriaEditar.as_view(), name='categoria_editar'),
    path('categorias/<int:pk>/eliminar/', views.CategoriaEliminar.as_view(), name='categoria_eliminar'),
    path('categorias/<int:pk>/estado/', views.CategoriaEstado.as_view(), name='categoria_estado'),

    # Países
    path('paises/', views.PaisListar.as_view(), name='pais_listar'),
    path('paises/nuevo/', views.PaisCrear.as_view(), name='pais_crear'),
    path('paises/<int:pk>/editar/', views.PaisEditar.as_view(), name='pais_editar'),
    path('paises/<int:pk>/eliminar/', views.PaisEliminar.as_view(), name='pais_eliminar'),
    path('paises/<int:pk>/estado/', views.PaisEstado.as_view(), name='pais_estado'),

    # API JSON para formularios (la usa frontend/src/select-loader.ts)
    path('api/categorias/', views.CategoriaOpcionesApi.as_view(), name='api_categorias'),
    path('api/categorias/<int:pk>/dependencias/', views.CategoriaDependenciasApi.as_view(),
         name='api_categoria_dependencias'),
    path('api/paises/', views.PaisOpcionesApi.as_view(), name='api_paises'),
    path('api/paises/<int:pk>/dependencias/', views.PaisDependenciasApi.as_view(),
         name='api_pais_dependencias'),
]
