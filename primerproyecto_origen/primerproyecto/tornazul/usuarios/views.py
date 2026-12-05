from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import UsuarioCrearForm, UsuarioEditarForm


administradores = user_passes_test(lambda usuario: usuario.is_staff)


@administradores
def listar(request):
    usuarios = User.objects.order_by('username')
    return render(request, 'usuarios/listar.html', {'usuarios': usuarios})


@administradores
def crear(request):
    form = UsuarioCrearForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()
        messages.success(request, f'El usuario "{usuario.username}" fue creado correctamente.')
        return redirect('usuarios:listar')
    return render(request, 'usuarios/formulario.html', {'form': form, 'titulo': 'Crear usuario'})


@administradores
def editar(request, pk):
    usuario = get_object_or_404(User, pk=pk)
    if usuario.is_superuser and not request.user.is_superuser:
        messages.error(request, 'Solo un superusuario puede editar otra cuenta superusuario.')
        return redirect('usuarios:listar')
    form = UsuarioEditarForm(request.POST or None, instance=usuario)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'La cuenta fue actualizada correctamente.')
        return redirect('usuarios:listar')
    return render(request, 'usuarios/formulario.html', {
        'form': form,
        'titulo': f'Editar usuario: {usuario.username}',
    })


@administradores
@require_POST
def eliminar(request, pk):
    usuario = get_object_or_404(User, pk=pk)
    if usuario.pk == request.user.pk:
        messages.error(request, 'No puedes eliminar la cuenta con la que iniciaste sesión.')
    elif usuario.is_superuser and not request.user.is_superuser:
        messages.error(request, 'Solo un superusuario puede eliminar otra cuenta superusuario.')
    else:
        usuario.delete()
        messages.success(request, 'El usuario fue eliminado correctamente.')
    return redirect('usuarios:listar')
