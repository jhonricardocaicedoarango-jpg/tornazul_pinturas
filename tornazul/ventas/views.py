from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from tornazul.models import producto as Producto

from .forms import VentaForm
from .models import DetalleVenta, Venta


solo_personal = user_passes_test(lambda usuario: usuario.is_staff)


@solo_personal
def listar(request):
    ventas = Venta.objects.select_related('cliente').prefetch_related('detalles__producto')
    return render(request, 'ventas/listar.html', {'ventas': ventas})


@solo_personal
@require_http_methods(['GET', 'POST'])
def crear(request):
    form = VentaForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                producto = Producto.objects.select_for_update().get(
                    pk=form.cleaned_data['producto'].pk
                )
                cantidad = form.cleaned_data['cantidad']
                if producto.cantidad < cantidad:
                    form.add_error('cantidad', 'No hay existencias suficientes para esta venta.')
                    return render(request, 'ventas/formulario.html', {'form': form})

                subtotal = producto.precio * cantidad
                venta = Venta.objects.create(
                    cliente=form.cleaned_data['cliente'],
                    total=subtotal,
                )
                DetalleVenta.objects.create(
                    venta=venta,
                    producto=producto,
                    cantidad=cantidad,
                    precio_unitario=producto.precio,
                    subtotal=subtotal,
                )
                producto.cantidad -= cantidad
                producto.save(update_fields=['cantidad'])
        except Producto.DoesNotExist:
            form.add_error('producto', 'El producto seleccionado ya no está disponible.')
            return render(request, 'ventas/formulario.html', {'form': form})

        messages.success(request, f'La venta #{venta.pk} fue registrada por ${venta.total:,.0f}.')
        return redirect('ventas:listar')

    return render(request, 'ventas/formulario.html', {'form': form})


@solo_personal
def detalle(request, pk):
    venta = get_object_or_404(
        Venta.objects.select_related('cliente').prefetch_related('detalles__producto'),
        pk=pk,
    )
    return render(request, 'ventas/detalle.html', {'venta': venta})
