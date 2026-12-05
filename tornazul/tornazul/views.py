import logging

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from django.db import connection
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalogo.models import Categoria, Pais
from clientes.models import Cliente
from ventas.models import Venta

from .forms import ProductoForm, ProveedorForm, ServicioForm, imagen_producto_url
from .models import Proveedor, Servicio, producto as Producto


logger = logging.getLogger(__name__)
solo_personal = user_passes_test(lambda usuario: usuario.is_staff)


def home(request):
    productos = list(Producto.objects.select_related('categoria').order_by('-id'))
    for item in productos:
        item.imagen_url = imagen_producto_url(item)
    servicios_disponibles = Servicio._meta.db_table in connection.introspection.table_names()
    if servicios_disponibles:
        servicios = Servicio.objects.filter(activo=True)
    else:
        logger.warning('No se muestra la sección de servicios: falta la tabla %s.', Servicio._meta.db_table)
        servicios = []
    return render(request, 'proveedor/home.html', {
        'productos': productos,
        'servicios': servicios,
        'servicios_disponibles': servicios_disponibles,
        'storefront': True,
    })


@solo_personal
def panel_administrador(request):
    return render(request, 'proveedor/panel_admin.html', {
        'total_productos': Producto.objects.count(),
        'total_proveedores': Proveedor.objects.count(),
        'total_categorias': Categoria.objects.count(),
        'total_paises': Pais.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_ventas': Venta.objects.count(),
        'total_servicios': Servicio.objects.count(),
        'total_usuarios': User.objects.count(),
    })


def logint(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('panel_admin')
        return render(request, 'usuarios/login.html', {
            'mensajeerror': 'Tu cuenta no tiene permisos para ingresar al panel administrativo.',
        })
    if request.method == 'POST':
        usuario = request.POST.get('usu', '').strip()
        contrasena = request.POST.get('pass', '')
        user = authenticate(request, username=usuario, password=contrasena)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('panel_admin')
        if user is not None:
            mensajeerror = 'Tu cuenta no tiene permisos para ingresar al panel administrativo.'
        else:
            mensajeerror = 'Usuario o contraseña incorrecta, intente de nuevo.'
        return render(request, 'usuarios/login.html', {
            'mensajeerror': mensajeerror,
        })
    return render(request, 'usuarios/login.html')


def registeruse(request):
    if request.method == 'POST':
        username = request.POST.get('user', '').strip()
        password = request.POST.get('pass', '')
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('nombre', '').strip()
        last_name = request.POST.get('apellido', '').strip()
        if not all((username, password, email, first_name, last_name)):
            return render(request, 'usuarios/login.html', {
                'mensajeerror': 'Todos los campos son obligatorios para crear la cuenta.',
            })
        if User.objects.filter(username__iexact=username).exists():
            return render(request, 'usuarios/login.html', {
                'mensajeerror': 'Ese nombre de usuario ya está registrado.',
            })
        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = first_name
        user.last_name = last_name
        user.save(update_fields=['first_name', 'last_name'])
        messages.success(request, 'La cuenta fue creada. Ya puedes iniciar sesión.')
    return redirect('login')


@require_POST
def logoutuser(request):
    logout(request)
    return redirect('login')


@solo_personal
def proinsertar(request):
    form = ProveedorForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        proveedor = form.save(commit=False)
        proveedor.estado = 'Activo'
        proveedor.save()
        messages.success(request, 'El proveedor fue registrado correctamente.')
        return redirect('proveedor_listar')
    return render(request, 'proveedor/formulario.html', {'form': form, 'titulo': 'Registrar proveedor'})


@solo_personal
def proveedores_mostrar(request):
    proveedores = Proveedor.objects.select_related('pais').order_by('nombre')
    return render(request, 'proveedor/listar.html', {'mostrar': proveedores})


@solo_personal
def Proeditar(request, idpro):
    proveedor = get_object_or_404(Proveedor, pk=idpro)
    form = ProveedorForm(request.POST or None, instance=proveedor)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'El proveedor fue actualizado correctamente.')
        return redirect('proveedor_listar')
    return render(request, 'proveedor/formulario.html', {
        'form': form,
        'titulo': f'Editar proveedor: {proveedor.nombre}',
    })


@solo_personal
@require_POST
def Proeliminar(request, idpro):
    proveedor = get_object_or_404(Proveedor, pk=idpro)
    try:
        proveedor.delete()
    except ProtectedError:
        messages.error(request, 'No se puede eliminar el proveedor porque tiene productos asociados.')
    else:
        messages.success(request, 'El proveedor fue eliminado correctamente.')
    return redirect('proveedor_listar')


@solo_personal
def Produinsertar(request):
    form = ProductoForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'El producto fue registrado correctamente.')
        return redirect('producto_listar')
    return render(request, 'productos/formulario.html', {'form': form, 'titulo': 'Registrar producto'})


@solo_personal
def productos_mostrar(request):
    productos = list(
        Producto.objects.select_related('Proveedor', 'categoria').order_by('nombre')
    )
    for item in productos:
        item.imagen_url = imagen_producto_url(item)
    return render(request, 'productos/listar.html', {'mostrar': productos})


@solo_personal
def Produeditar(request, idpro):
    producto = get_object_or_404(Producto, pk=idpro)
    form = ProductoForm(request.POST or None, request.FILES or None, instance=producto)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'El producto fue actualizado correctamente.')
        return redirect('producto_listar')
    return render(request, 'productos/formulario.html', {
        'form': form,
        'titulo': f'Editar producto: {producto.nombre}',
        'producto': producto,
        'imagen_url': imagen_producto_url(producto),
    })


@solo_personal
@require_POST
def Produeliminar(request):
    producto = get_object_or_404(Producto, pk=request.POST.get('idprover'))
    imagen = producto.foto.name
    try:
        producto.delete()
    except ProtectedError:
        messages.error(request, 'No se puede eliminar un producto incluido en ventas registradas.')
    else:
        if imagen.startswith('productos/'):
            default_storage.delete(imagen)
        messages.success(request, 'El producto fue eliminado correctamente.')
    return redirect('producto_listar')


@solo_personal
def servicios_mostrar(request):
    return render(request, 'servicios/listar.html', {
        'servicios': Servicio.objects.order_by('nombre'),
    })


@solo_personal
def servicio_crear(request):
    form = ServicioForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'El servicio fue registrado correctamente.')
        return redirect('servicio_listar')
    return render(request, 'servicios/formulario.html', {'form': form, 'titulo': 'Registrar servicio'})


@solo_personal
def servicio_editar(request, pk):
    servicio = get_object_or_404(Servicio, pk=pk)
    form = ServicioForm(request.POST or None, request.FILES or None, instance=servicio)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'El servicio fue actualizado correctamente.')
        return redirect('servicio_listar')
    return render(request, 'servicios/formulario.html', {
        'form': form,
        'titulo': f'Editar servicio: {servicio.nombre}',
        'servicio': servicio,
    })


@solo_personal
@require_POST
def servicio_eliminar(request, pk):
    servicio = get_object_or_404(Servicio, pk=pk)
    servicio.delete()
    messages.success(request, 'El servicio fue eliminado correctamente.')
    return redirect('servicio_listar')
