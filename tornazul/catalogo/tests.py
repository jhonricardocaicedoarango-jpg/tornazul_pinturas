"""
Pruebas del módulo Catálogos.

Ejecutar:  python manage.py test catalogo
(sin XAMPP:  set DB_ENGINE=sqlite  en cmd, o  $env:DB_ENGINE="sqlite"  en PowerShell)
"""
import datetime

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from core.exceptions import RegistroConDependenciasError, RegistroDuplicadoError
from tornazul.models import Proveedor, producto as Producto

from .models import Categoria, Pais
from .services import CategoriaService, PaisService


def crear_proveedor(pais=None):
    return Proveedor.objects.create(nombre='Proveedor X', direccion='Calle 1', nit='900',
                                    email='p@x.com', observaciones='', estado='activo', pais=pais)


def crear_producto(categoria):
    return Producto.objects.create(nombre='Vinilo blanco', precio=50000, foto='v.png', cantidad=3,
                                   descripcion='Galón', fecha=datetime.date.today(),
                                   Proveedor=crear_proveedor(), categoria=categoria)


class CategoriaServiceTests(TestCase):
    def setUp(self):
        self.servicio = CategoriaService()

    def test_crear_normaliza_el_nombre(self):
        categoria = self.servicio.crear({'nombre': '  ANTICORROSIVOS   para metal ', 'descripcion': ''})
        self.assertEqual(categoria.nombre, 'Anticorrosivos para metal')

    def test_no_permite_nombres_repetidos_sin_importar_mayusculas(self):
        self.servicio.crear({'nombre': 'Selladores'})
        with self.assertRaises(RegistroDuplicadoError):
            self.servicio.crear({'nombre': 'SELLADORES'})

    def test_editar_conservando_el_mismo_nombre_es_valido(self):
        categoria = self.servicio.crear({'nombre': 'Selladores'})
        editada = self.servicio.actualizar(categoria.pk, {'nombre': 'Selladores', 'descripcion': 'Nueva'})
        self.assertEqual(editada.descripcion, 'Nueva')

    def test_elimina_categoria_sin_productos(self):
        categoria = self.servicio.crear({'nombre': 'Temporal'})
        self.servicio.eliminar(categoria.pk)
        self.assertFalse(Categoria.objects.filter(pk=categoria.pk).exists())

    def test_no_elimina_categoria_con_productos(self):
        categoria = self.servicio.crear({'nombre': 'Con productos'})
        crear_producto(categoria)
        with self.assertRaises(RegistroConDependenciasError) as contexto:
            self.servicio.eliminar(categoria.pk)
        self.assertIn('1 productos', contexto.exception.mensaje)
        self.assertTrue(Categoria.objects.filter(pk=categoria.pk).exists())

    def test_inactivar_la_quita_de_las_opciones_del_formulario(self):
        categoria = self.servicio.crear({'nombre': 'Ocultable'})
        self.servicio.cambiar_estado(categoria.pk)
        ids = [opcion['id'] for opcion in self.servicio.opciones_formulario()]
        self.assertNotIn(categoria.pk, ids)


class PaisServiceTests(TestCase):
    def setUp(self):
        self.servicio = PaisService()

    def test_crear_normaliza_nombre_y_codigo(self):
        pais = self.servicio.crear({'nombre': 'costa rica', 'codigo_iso': 'cr', 'indicativo': '+506'})
        self.assertEqual((pais.nombre, pais.codigo_iso), ('Costa Rica', 'CR'))

    def test_codigo_iso_repetido(self):
        with self.assertRaises(RegistroDuplicadoError) as contexto:
            self.servicio.crear({'nombre': 'Colombiaa', 'codigo_iso': 'co'})  # CO ya viene en los datos iniciales
        self.assertEqual(contexto.exception.campo, 'codigo_iso')

    def test_no_elimina_pais_con_proveedores(self):
        pais = Pais.objects.get(codigo_iso='CO')
        crear_proveedor(pais)
        with self.assertRaises(RegistroConDependenciasError):
            self.servicio.eliminar(pais.pk)
        self.assertTrue(Pais.objects.filter(pk=pais.pk).exists())


class CatalogoVistasTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            'admin',
            'a@a.com',
            'clave-segura-123',
            is_staff=True,
        )
        self.client.force_login(self.usuario)

    def test_requiere_login(self):
        self.client.logout()
        respuesta = self.client.get(reverse('catalogo:categoria_listar'))
        self.assertRedirects(respuesta, '/user/login?next=/catalogo/categorias/', fetch_redirect_response=False)

    def test_listados_cargan(self):
        for nombre in ('catalogo:categoria_listar', 'catalogo:pais_listar',
                       'catalogo:categoria_crear', 'catalogo:pais_crear'):
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 200, nombre)

    def test_crear_categoria_por_formulario(self):
        respuesta = self.client.post(reverse('catalogo:categoria_crear'),
                                     {'nombre': 'Lacas', 'descripcion': 'x', 'activo': 'on'}, follow=True)
        self.assertContains(respuesta, 'creado(a) correctamente')
        self.assertTrue(Categoria.objects.filter(nombre='Lacas').exists())

    def test_formulario_muestra_errores_de_validacion(self):
        respuesta = self.client.post(reverse('catalogo:pais_crear'), {'nombre': 'Ch1le', 'codigo_iso': 'CHL'})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'no puede contener números')
        self.assertContains(respuesta, 'is-invalid')

    def test_editar_pais(self):
        pais = Pais.objects.get(codigo_iso='PE')
        self.client.post(reverse('catalogo:pais_editar', args=[pais.pk]),
                         {'nombre': 'Perú', 'codigo_iso': 'PE', 'indicativo': '+51'})
        pais.refresh_from_db()
        self.assertFalse(pais.activo)  # checkbox no enviado = inactivo

    def test_eliminar_protegido_muestra_mensaje(self):
        categoria = Categoria.objects.create(nombre='Protegida')
        crear_producto(categoria)
        respuesta = self.client.post(reverse('catalogo:categoria_eliminar', args=[categoria.pk]), follow=True)
        self.assertContains(respuesta, 'No se puede eliminar')
        self.assertTrue(Categoria.objects.filter(pk=categoria.pk).exists())

    def test_eliminar_no_acepta_get(self):
        categoria = Categoria.objects.create(nombre='Libre')
        self.assertEqual(self.client.get(reverse('catalogo:categoria_eliminar', args=[categoria.pk])).status_code, 405)

    def test_api_opciones_solo_activos(self):
        Categoria.objects.create(nombre='Inactiva', activo=False)
        datos = self.client.get(reverse('catalogo:api_categorias')).json()
        nombres = [opcion['nombre'] for opcion in datos['resultados']]
        self.assertIn('Esmaltes y lacas', nombres)
        self.assertNotIn('Inactiva', nombres)

    def test_api_dependencias(self):
        categoria = Categoria.objects.create(nombre='En uso')
        crear_producto(categoria)
        datos = self.client.get(reverse('catalogo:api_categoria_dependencias', args=[categoria.pk])).json()
        self.assertFalse(datos['puede_eliminar'])
        self.assertEqual(datos['dependencias'], [{'entidad': 'productos', 'total': 1}])

    def test_api_sin_login_responde_401(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('catalogo:api_paises')).status_code, 401)
