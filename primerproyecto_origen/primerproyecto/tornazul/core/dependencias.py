"""Detecta qué registros de otras tablas apuntan a un registro."""


def contar_dependencias(instancia):
    """
    Devuelve [(nombre_de_la_tabla_en_plural, cantidad), ...] con los registros
    que referencian a `instancia` mediante una ForeignKey, OneToOne o ManyToMany.

    Es genérico: recorre las relaciones inversas del modelo, así que si mañana
    el módulo de clientes agrega una FK a País, también se cuenta sin cambiar
    nada aquí.
    """
    dependencias = []
    for relacion in instancia._meta.related_objects:
        modelo = relacion.related_model
        total = modelo._default_manager.filter(**{relacion.field.name: instancia}).count()
        if total:
            dependencias.append((str(modelo._meta.verbose_name_plural), total))
    return dependencias


def describir_dependencias(dependencias):
    """[('productos', 3), ('proveedores', 1)] -> '3 productos y 1 proveedores'."""
    partes = [f'{total} {nombre}' for nombre, total in dependencias]
    if len(partes) <= 1:
        return ''.join(partes)
    return ', '.join(partes[:-1]) + ' y ' + partes[-1]
