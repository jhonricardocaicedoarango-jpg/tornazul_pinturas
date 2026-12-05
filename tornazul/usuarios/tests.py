from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class UsuarioCrudTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user(
            username='usuarios-admin',
            password='clave-segura-123',
            is_staff=True,
        )
        self.client.force_login(self.admin)

    def test_staff_puede_crear_cuenta(self):
        respuesta = self.client.post(reverse('usuarios:crear'), {
            'username': 'nueva-cuenta',
            'first_name': 'Ana',
            'last_name': 'Pérez',
            'email': 'ana@example.test',
            'password1': 'UnaClaveFuerte!837',
            'password2': 'UnaClaveFuerte!837',
        }, follow=True)

        self.assertEqual(respuesta.status_code, 200)
        usuario = get_user_model().objects.get(username='nueva-cuenta')
        self.assertTrue(usuario.check_password('UnaClaveFuerte!837'))
        self.assertContains(respuesta, 'nueva-cuenta')

    def test_no_se_puede_eliminar_la_cuenta_activa(self):
        respuesta = self.client.post(
            reverse('usuarios:eliminar', args=[self.admin.pk]),
            follow=True,
        )

        self.assertTrue(get_user_model().objects.filter(pk=self.admin.pk).exists())
        self.assertContains(respuesta, 'No puedes eliminar la cuenta')

    def test_usuario_sin_permiso_staff_no_ve_el_modulo(self):
        usuario = get_user_model().objects.create_user(
            username='usuario-normal',
            password='clave-segura-456',
        )
        self.client.force_login(usuario)

        respuesta = self.client.get(reverse('usuarios:listar'))

        self.assertEqual(respuesta.status_code, 302)
