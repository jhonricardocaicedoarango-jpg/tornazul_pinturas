from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from .views import (
    home,
    logint,
    registeruse,
    logoutuser,
    panel_administrador,
    proinsertar,
    proveedores_mostrar,
    Proeditar,
    Proeliminar,
    Produinsertar,
    productos_mostrar,
    Produeditar,
    Produeliminar,
    servicios_mostrar,
    servicio_crear,
    servicio_editar,
    servicio_eliminar,
)

urlpatterns = [
    # Usuarios
    path('user/login', logint, name='login'),
    path('user/registro', registeruse, name='registro'),
    path('user/salir', logoutuser, name='logout'),
    path('panel/', panel_administrador, name='panel_admin'),
    path('', home, name='home'),

    # Proveedores
    path('proveedor/insertar', proinsertar, name='proveedor_crear'),
    path('proveedor/mostrar', proveedores_mostrar, name='proveedor_listar'),
    path('proveedor/editar/<int:idpro>', Proeditar, name='proveedor_editar'),
    path('proveedor/eliminar/<int:idpro>', Proeliminar, name='proveedor_eliminar'),

    # Productos
    path('producto/insertar', Produinsertar, name='producto_crear'),
    path('producto/mostrar', productos_mostrar, name='producto_listar'),
    path('producto/editar/<int:idpro>', Produeditar, name='producto_editar'),
    path('producto/eliminar', Produeliminar, name='producto_eliminar'),
    path('servicios/', servicios_mostrar, name='servicio_listar'),
    path('servicios/nuevo/', servicio_crear, name='servicio_crear'),
    path('servicios/<int:pk>/editar/', servicio_editar, name='servicio_editar'),
    path('servicios/<int:pk>/eliminar/', servicio_eliminar, name='servicio_eliminar'),

    # Catálogos: categorías y países
    path('catalogo/', include('catalogo.urls')),
    path('clientes/', include('clientes.urls')),
    path('ventas/', include('ventas.urls')),
    path('usuarios/', include('usuarios.urls')),

    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
