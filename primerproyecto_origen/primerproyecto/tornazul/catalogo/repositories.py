"""Capa de acceso a datos del módulo Catálogos."""
from core.repositories import BaseRepository

from .models import Categoria, Pais


class CategoriaRepository(BaseRepository):
    model = Categoria
    campos_busqueda = ('nombre', 'descripcion')


class PaisRepository(BaseRepository):
    model = Pais
    campos_busqueda = ('nombre', 'codigo_iso')

    def opciones(self, campos=('id', 'nombre', 'codigo_iso')):
        return super().opciones(campos)
