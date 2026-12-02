
from django.contrib import admin
from django.urls import path,include


from tornazul.views import home, logint, registeruse, logoutuser
from tornazul.views import proinsertar, Produmostrar, Produeditar, Produeliminar



from .views import (
    home,
    logint,
    registeruse,
    logoutuser,
    
    proinsertar,
    Produmostrar,
    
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

    
]
