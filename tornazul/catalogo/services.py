"""Capa de negocio del módulo Catálogos."""
from core.services import CrudService

from .repositories import CategoriaRepository, PaisRepository


class CategoriaService(CrudService):
    repository_class = CategoriaRepository
    campos_unicos = {'nombre': 'nombre'}

    def normalizar(self, datos):
        datos = super().normalizar(datos)
        if datos.get('nombre'):
            datos['nombre'] = datos['nombre'].capitalize()   # "PINTURAS  base" -> "Pinturas base"
        return datos


class PaisService(CrudService):
    repository_class = PaisRepository
    campos_unicos = {'nombre': 'nombre', 'codigo_iso': 'código ISO'}

    def normalizar(self, datos):
        datos = super().normalizar(datos)
        if datos.get('nombre'):
            datos['nombre'] = datos['nombre'].title()        # "costa rica" -> "Costa Rica"
        if datos.get('codigo_iso'):
            datos['codigo_iso'] = datos['codigo_iso'].upper()
        return datos
