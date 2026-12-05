from datetime import date
from decimal import Decimal
from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from catalogo.models import Categoria, Pais
from PIL import Image
from tornazul.models import Proveedor, Servicio, producto as Producto


class AdminDashboardTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username='panel-admin',
            password='test-password',
            is_staff=True,
        )
        self.client.force_login(user)

    def test_dashboard_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('panel_admin'))

        self.assertRedirects(
            response,
            '/user/login?next=/panel/',
            fetch_redirect_response=False,
        )

    def test_dashboard_requires_staff_permission(self):
        usuario = get_user_model().objects.create_user(
            username='usuario-normal',
            password='test-password-normal',
        )
        self.client.force_login(usuario)

        respuesta = self.client.get(reverse('panel_admin'))

        self.assertRedirects(
            respuesta,
            '/user/login?next=/panel/',
            fetch_redirect_response=False,
        )

    def test_usuario_registrado_no_obtiene_acceso_al_panel(self):
        usuario = get_user_model().objects.create_user(
            username='cuenta-publica',
            password='clave-segura-789',
        )
        self.client.logout()

        respuesta = self.client.post(reverse('login'), {
            'usu': usuario.username,
            'pass': 'clave-segura-789',
        })

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'no tiene permisos')
        self.assertIsNone(self.client.session.get('_auth_user_id'))

    def test_dashboard_shows_catalog_counts_and_management_links(self):
        pais = Pais.objects.create(
            nombre='Pais de prueba panel',
            codigo_iso='ZZ',
            indicativo='+999',
        )
        categoria = Categoria.objects.create(
            nombre='Categoria de prueba panel',
            descripcion='Categoria para probar el panel',
        )
        proveedor = Proveedor.objects.create(
            nombre='Proveedor de prueba panel',
            direccion='Calle 1',
            nit='PANEL-001',
            email='panel@example.test',
            observaciones='',
            estado='Activo',
            pais=pais,
        )
        Producto.objects.create(
            nombre='Pintura azul',
            precio=Decimal('42000.00'),
            foto='',
            cantidad=5,
            descripcion='Pintura para prueba',
            fecha=date.today(),
            Proveedor=proveedor,
            categoria=categoria,
        )

        response = self.client.get(reverse('panel_admin'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_productos'], 1)
        self.assertEqual(response.context['total_proveedores'], 1)
        self.assertGreaterEqual(response.context['total_categorias'], 1)
        self.assertGreaterEqual(response.context['total_paises'], 1)
        self.assertContains(response, 'Nuevo producto')
        self.assertContains(response, 'Nuevo proveedor')
        self.assertContains(response, 'Clientes')
        self.assertContains(response, 'Ventas')

    def test_supplier_and_product_list_routes_are_distinct(self):
        proveedor = Proveedor.objects.create(
            nombre='Proveedor ruta',
            direccion='Calle 1',
            nit='RUTA-001',
            email='ruta@example.test',
            observaciones='',
            estado='Activo',
        )
        Producto.objects.create(
            nombre='Producto ruta',
            precio=Decimal('1000.00'),
            foto='',
            cantidad=1,
            descripcion='Prueba de listado',
            fecha=date.today(),
            Proveedor=proveedor,
        )

        respuesta_proveedores = self.client.get(reverse('proveedor_listar'))
        respuesta_productos = self.client.get(reverse('producto_listar'))

        self.assertContains(respuesta_proveedores, 'Proveedor ruta')
        self.assertNotContains(respuesta_proveedores, 'Producto ruta')
        self.assertContains(respuesta_productos, 'Producto ruta')

    def test_crear_producto_exige_imagen_y_la_guarda_en_media(self):
        imagen = BytesIO()
        Image.new('RGB', (1, 1), color='blue').save(imagen, format='PNG')
        upload = SimpleUploadedFile('azul.png', imagen.getvalue(), content_type='image/png')
        proveedor = Proveedor.objects.create(
            nombre='Proveedor imagen',
            direccion='Calle 2',
            nit='IMG-001',
            email='imagen@example.test',
            observaciones='',
            estado='Activo',
        )
        datos = {
            'nombre': 'Pintura imagen',
            'precio': '12000.00',
            'cantidad': '4',
            'descripcion': 'Prueba de carga de imagen',
            'fecha': date.today().isoformat(),
            'Proveedor': proveedor.pk,
            'categoria': '',
        }

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                respuesta = self.client.post(reverse('producto_crear'), {
                    **datos,
                    'foto': upload,
                }, follow=True)

            self.assertEqual(respuesta.status_code, 200)
            producto = Producto.objects.get(nombre='Pintura imagen')
            self.assertTrue(producto.foto.name.startswith('productos/'))


class ServicioPublicoTests(TestCase):
    def test_home_muestra_todos_los_productos_si_no_existe_tabla_de_servicios(self):
        proveedor = Proveedor.objects.create(
            nombre='Proveedor escaparate',
            direccion='Calle 1',
            nit='HOME-001',
            email='home@example.test',
            observaciones='',
            estado='Activo',
        )
        nombres = [f'Pintura demostracion {numero}' for numero in range(1, 6)]
        for nombre in nombres:
            Producto.objects.create(
                nombre=nombre,
                precio=Decimal('50000.00'),
                foto='',
                cantidad=3,
                descripcion='Producto para la prueba del inicio',
                fecha=date.today(),
                Proveedor=proveedor,
            )

        with patch('tornazul.views.connection.introspection.table_names', return_value=[]):
            respuesta = self.client.get(reverse('home'))

        self.assertEqual(respuesta.status_code, 200)
        for nombre in nombres:
            self.assertContains(respuesta, nombre)
        self.assertContains(respuesta, 'La sección de servicios aún no está habilitada')

    def test_home_muestra_servicios_activos_dinamicos(self):
        imagen = BytesIO()
        Image.new('RGB', (1, 1), color='blue').save(imagen, format='PNG')

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                Servicio.objects.create(
                    nombre='Asesoría de color',
                    descripcion='Acompañamiento para elegir tonos.',
                    imagen=SimpleUploadedFile(
                        'asesoria.png',
                        imagen.getvalue(),
                        content_type='image/png',
                    ),
                )
                respuesta = self.client.get(reverse('home'))

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Asesoría de color')
        self.assertContains(respuesta, 'Acompañamiento para elegir tonos.')

    def test_servicios_ocultos_no_aparecen_en_el_inicio(self):
        imagen = BytesIO()
        Image.new('RGB', (1, 1), color='blue').save(imagen, format='PNG')
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                Servicio.objects.create(
                    nombre='Servicio inactivo',
                    descripcion='No debe publicarse.',
                    imagen=SimpleUploadedFile('oculto.png', imagen.getvalue(), content_type='image/png'),
                    activo=False,
                )
                respuesta = self.client.get(reverse('home'))

        self.assertNotContains(respuesta, 'Servicio inactivo')
