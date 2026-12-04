"""Capa de datos: entidades del módulo Catálogos."""
from django.core.validators import RegexValidator
from django.db import models


class Categoria(models.Model):
    nombre = models.CharField('nombre', max_length=80, unique=True)
    descripcion = models.CharField('descripción', max_length=255, blank=True)
    activo = models.BooleanField('activo', default=True)
    creado = models.DateTimeField('creado', auto_now_add=True)
    actualizado = models.DateTimeField('actualizado', auto_now=True)

    class Meta:
        db_table = 'categoria'
        ordering = ['nombre']
        verbose_name = 'categoría'
        verbose_name_plural = 'categorías'

    def __str__(self):
        return self.nombre


class Pais(models.Model):
    nombre = models.CharField('nombre', max_length=100, unique=True)
    codigo_iso = models.CharField(
        'código ISO', max_length=2, unique=True,
        validators=[RegexValidator(r'^[A-Z]{2}$', 'Use 2 letras mayúsculas, p. ej. CO.')],
        help_text='Código ISO 3166-1 de 2 letras (CO, MX, US...).',
    )
    indicativo = models.CharField(
        'indicativo telefónico', max_length=5, blank=True,
        validators=[RegexValidator(r'^\+\d{1,4}$', 'Use el formato +57.')],
    )
    activo = models.BooleanField('activo', default=True)
    creado = models.DateTimeField('creado', auto_now_add=True)
    actualizado = models.DateTimeField('actualizado', auto_now=True)

    class Meta:
        db_table = 'pais'
        ordering = ['nombre']
        verbose_name = 'país'
        verbose_name_plural = 'países'

    def __str__(self):
        return self.nombre
