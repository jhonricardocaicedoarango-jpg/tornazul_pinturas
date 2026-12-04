"""Datos iniciales para que los formularios tengan opciones desde el inicio."""
from django.db import migrations

PAISES = [
    ('Colombia', 'CO', '+57'),
    ('Ecuador', 'EC', '+593'),
    ('Perú', 'PE', '+51'),
    ('Venezuela', 'VE', '+58'),
    ('Panamá', 'PA', '+507'),
    ('México', 'MX', '+52'),
    ('Estados Unidos', 'US', '+1'),
    ('España', 'ES', '+34'),
]

CATEGORIAS = [
    ('Pinturas para interiores', 'Vinilos y acabados para muros y techos interiores.'),
    ('Pinturas para exteriores', 'Pinturas resistentes a sol y lluvia.'),
    ('Esmaltes y lacas', 'Acabados para madera y metal.'),
    ('Impermeabilizantes', 'Productos para techos, terrazas y muros.'),
    ('Herramientas y accesorios', 'Rodillos, brochas, bandejas y cintas.'),
]


def cargar(apps, schema_editor):
    Pais = apps.get_model('catalogo', 'Pais')
    Categoria = apps.get_model('catalogo', 'Categoria')
    for nombre, codigo, indicativo in PAISES:
        Pais.objects.get_or_create(codigo_iso=codigo, defaults={'nombre': nombre, 'indicativo': indicativo})
    for nombre, descripcion in CATEGORIAS:
        Categoria.objects.get_or_create(nombre=nombre, defaults={'descripcion': descripcion})


def quitar(apps, schema_editor):
    apps.get_model('catalogo', 'Pais').objects.filter(codigo_iso__in=[p[1] for p in PAISES]).delete()
    apps.get_model('catalogo', 'Categoria').objects.filter(nombre__in=[c[0] for c in CATEGORIAS]).delete()


class Migration(migrations.Migration):
    dependencies = [('catalogo', '0001_initial')]
    operations = [migrations.RunPython(cargar, quitar)]
