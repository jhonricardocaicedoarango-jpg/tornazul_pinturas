"""Capa de presentación del módulo Catálogos: solo configura las vistas base."""
from core import views as base

from .forms import CategoriaForm, PaisForm
from .services import CategoriaService, PaisService


class CategoriaMixin:
    service_class = CategoriaService
    form_class = CategoriaForm
    template_listar = 'catalogo/categoria_listar.html'
    url_listar = 'catalogo:categoria_listar'
    titulo = 'Categorías'


class PaisMixin:
    service_class = PaisService
    form_class = PaisForm
    template_listar = 'catalogo/pais_listar.html'
    url_listar = 'catalogo:pais_listar'
    titulo = 'Países'


class CategoriaListar(CategoriaMixin, base.ListarView): pass
class CategoriaCrear(CategoriaMixin, base.CrearView): pass
class CategoriaEditar(CategoriaMixin, base.EditarView): pass
class CategoriaEliminar(CategoriaMixin, base.EliminarView): pass
class CategoriaEstado(CategoriaMixin, base.CambiarEstadoView): pass
class CategoriaOpcionesApi(CategoriaMixin, base.OpcionesApiView): pass
class CategoriaDependenciasApi(CategoriaMixin, base.DependenciasApiView): pass

class PaisListar(PaisMixin, base.ListarView): pass
class PaisCrear(PaisMixin, base.CrearView): pass
class PaisEditar(PaisMixin, base.EditarView): pass
class PaisEliminar(PaisMixin, base.EliminarView): pass
class PaisEstado(PaisMixin, base.CambiarEstadoView): pass
class PaisOpcionesApi(PaisMixin, base.OpcionesApiView): pass
class PaisDependenciasApi(PaisMixin, base.DependenciasApiView): pass
