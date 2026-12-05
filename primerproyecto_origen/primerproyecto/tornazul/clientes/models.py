from django.db import models


class Cliente(models.Model):
    nombre = models.CharField('nombre completo', max_length=150)
    documento = models.CharField('documento', max_length=30, unique=True)
    telefono = models.CharField('teléfono', max_length=30, blank=True)
    email = models.EmailField('correo electrónico', blank=True)
    direccion = models.CharField('dirección', max_length=200, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'cliente'
        verbose_name_plural = 'clientes'

    def __str__(self):
        return f'{self.nombre} ({self.documento})'
