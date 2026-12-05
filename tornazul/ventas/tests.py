from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from clientes.models import Cliente
from tornazul.models import Proveedor, producto as Producto

from .models import DetalleVenta, Venta


class VentaTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='ventas-admin',
            password='clave-segura-123',
            is_staff=True,
        )
        self.client.force_login(usuario)
        self.cliente = Cliente.objects.create(nombre='Ana Pérez', documento='123456')
        self.proveedor = Proveedor.objects.create(
            nombre='Pinturas del Valle',
            direccion='Calle 1',
            nit='900123',
            email='ventas@example.test',
            observaciones='',
            estado='Activo',
        )
        self.producto = Producto.objects.create(
            nombre='Pintura azul',
            precio=Decimal('42000.00'),
            foto='',
            cantidad=5,
            descripcion='Pintura para interiores',
            fecha=date.today(),
            Proveedor=self.proveedor,
        )

    def test_venta_registra_detalle_y_descuenta_inventario(self):
        respuesta = self.client.post(reverse('ventas:crear'), {
            'cliente': self.cliente.pk,
            'producto': self.producto.pk,
            'cantidad': 2,
        }, follow=True)

        self.assertEqual(respuesta.status_code, 200)
        self.producto.refresh_from_db()
        venta = Venta.objects.get()
        detalle = DetalleVenta.objects.get(venta=venta)
        self.assertEqual(self.producto.cantidad, 3)
        self.assertEqual(venta.total, Decimal('84000.00'))
        self.assertEqual(detalle.subtotal, Decimal('84000.00'))

    def test_venta_no_permite_vender_mas_existencias(self):
        respuesta = self.client.post(reverse('ventas:crear'), {
            'cliente': self.cliente.pk,
            'producto': self.producto.pk,
            'cantidad': 6,
        })

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Venta.objects.count(), 0)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 5)
        self.assertContains(respuesta, 'No hay existencias suficientes')

# Create your tests here.
