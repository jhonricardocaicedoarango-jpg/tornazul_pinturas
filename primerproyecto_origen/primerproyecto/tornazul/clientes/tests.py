from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Cliente


class ClienteCrudTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='cliente-admin',
            password='clave-segura-123',
            is_staff=True,
        )
        self.client.force_login(usuario)

    def test_crear_y_listar_cliente(self):
        respuesta = self.client.post(reverse('clientes:crear'), {
            'nombre': '  Ana   Pérez ',
            'documento': '123456',
            'telefono': '3001234567',
            'email': 'ana@example.test',
            'direccion': 'Calle 1',
        }, follow=True)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Ana Pérez')
        self.assertTrue(Cliente.objects.filter(documento='123456').exists())

    def test_documento_duplicado_muestra_error(self):
        Cliente.objects.create(nombre='Ana Pérez', documento='123456')
        respuesta = self.client.post(reverse('clientes:crear'), {
            'nombre': 'Otra persona',
            'documento': '123456',
        })

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Ya existe un/a Cliente')

    def test_eliminar_cliente_con_ventas_no_esta_permitido_por_get(self):
        cliente = Cliente.objects.create(nombre='Ana Pérez', documento='123456')
        respuesta = self.client.get(reverse('clientes:eliminar', args=[cliente.pk]))

        self.assertEqual(respuesta.status_code, 405)

# Create your tests here.
