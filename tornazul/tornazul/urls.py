from django.contrib import admin
from django.urls import include, path

from .views import (
    home,
    logint,
    registeruse,
    logoutuser,

    proinsertar,
    Proeditar,
    Proeliminar,

    Produinsertar,
    Produmostrar,
    Produeditar,
    Produeliminar,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Usuarios
    path('user/login', logint),
    path('user/registro', registeruse),
    path('user/salir', logoutuser),
    path('', home),

    # Proveedores
    path('proveedor/insertar', proinsertar),
    path('proveedor/mostrar', Produmostrar),
    path('proveedor/editar/<str:idpro>', Proeditar),
    
    
    path('proveedor/eliminar/<str:idpro>', Proeliminar),

    # Productos
    path('producto/insertar', Produinsertar),
    path('producto/mostrar', Produmostrar),
    path('producto/editar/<str:idpro>', Produeditar),
    path('producto/eliminar', Produeliminar),

    # Catálogos: categorías y países
    path('catalogo/', include('catalogo.urls')),

    
]
