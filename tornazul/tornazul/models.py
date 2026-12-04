
from django.db import models


class Proveedor(models.Model):
    nombre = models.CharField(max_length=150)
    direccion = models.CharField(max_length=150)
    nit = models.CharField(max_length=20)
    email = models.CharField(max_length=50)
    observaciones = models.CharField(max_length=255)
    estado = models.CharField(max_length=10)

    # PROTECT: no deja borrar un país que tenga proveedores (módulo Catálogos)
    pais = models.ForeignKey(
        'catalogo.Pais',
        on_delete=models.PROTECT,
        related_name='proveedores',
        null=True,
        blank=True,
    )

    class Meta:
        db_table = 'Proveedor'
        verbose_name = 'proveedor'
        verbose_name_plural = 'proveedores'


class producto(models.Model):
    nombre = models.CharField(max_length=30)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    foto = models.CharField(max_length=100)
    cantidad = models.IntegerField()
    descripcion = models.CharField(max_length=150)
    fecha = models.DateField()

    Proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.CASCADE
    )

    # PROTECT: no deja borrar una categoría que tenga productos (módulo Catálogos)
    categoria = models.ForeignKey(
        'catalogo.Categoria',
        on_delete=models.PROTECT,
        related_name='productos',
        null=True,
        blank=True,
    )

    class Meta:
        db_table = 'Producto'
        verbose_name = 'producto'
        verbose_name_plural = 'productos'
