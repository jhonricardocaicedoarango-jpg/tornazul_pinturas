from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ClienteForm
from .models import Cliente


solo_personal = user_passes_test(lambda usuario: usuario.is_staff)


@solo_personal
def listar(request):
    busqueda = request.GET.get('q', '').strip()
    clientes = Cliente.objects.all()
    if busqueda:
        clientes = clientes.filter(
            Q(nombre__icontains=busqueda)
            | Q(documento__icontains=busqueda)
            | Q(email__icontains=busqueda)
        )
    return render(request, 'clientes/listar.html', {'clientes': clientes, 'busqueda': busqueda})


@solo_personal
def crear(request):
    form = ClienteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        cliente = form.save()
        messages.success(request, f'El cliente "{cliente.nombre}" fue creado correctamente.')
        return redirect('clientes:listar')
    return render(request, 'clientes/formulario.html', {'form': form, 'titulo': 'Registrar cliente'})


@solo_personal
def editar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    form = ClienteForm(request.POST or None, instance=cliente)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Los datos del cliente fueron actualizados.')
        return redirect('clientes:listar')
    return render(request, 'clientes/formulario.html', {
        'form': form,
        'titulo': f'Editar cliente: {cliente.nombre}',
    })


@solo_personal
@require_POST
def eliminar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if cliente.ventas.exists():
        messages.error(request, 'No se puede eliminar un cliente que tiene ventas registradas.')
    else:
        cliente.delete()
        messages.success(request, 'El cliente fue eliminado correctamente.')
    return redirect('clientes:listar')
