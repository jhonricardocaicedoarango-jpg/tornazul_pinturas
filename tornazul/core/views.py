"""
Capa de presentación: vistas genéricas para un CRUD.

Las vistas solo hacen tres cosas: leer la petición, llamar al servicio y
mostrar el resultado (plantilla, redirección o JSON). Ninguna regla de negocio
vive aquí. Cada módulo hereda estas clases y solo indica su servicio,
formulario, plantillas y URLs.
"""
from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views import View

from .exceptions import (
    RegistroDuplicadoError,
    RegistroNoEncontradoError,
    ReglaNegocioError,
)


class CrudBaseView(UserPassesTestMixin, View):
    service_class = None
    form_class = None
    template_listar = None
    template_formulario = 'core/formulario.html'
    url_listar = None          # nombre de la URL del listado, p. ej. 'catalogo:categoria_listar'
    titulo = ''                # p. ej. 'Categorías'

    def test_func(self):
        return self.request.user.is_staff

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = self.service_class()

    @property
    def entidad(self):
        return self.service.entidad

    def ir_al_listado(self):
        return redirect(self.url_listar)

    def contexto(self, **extra):
        return {'titulo': self.titulo, 'entidad': self.entidad,
                'url_listar': reverse(self.url_listar), **extra}


class ListarView(CrudBaseView):
    def get(self, request):
        busqueda = request.GET.get('q', '')
        filas = self.service.listar_con_dependencias(busqueda)
        return render(request, self.template_listar,
                      self.contexto(filas=filas, busqueda=busqueda))


class FormularioView(CrudBaseView):
    """Base de Crear y Editar: misma plantilla, mismo manejo de errores."""

    def mostrar(self, request, form, registro=None):
        return render(request, self.template_formulario,
                      self.contexto(form=form, registro=registro))

    def guardar(self, request, form, registro=None):
        if not form.is_valid():
            messages.error(request, 'Revise los campos marcados en rojo.')
            return self.mostrar(request, form, registro)
        try:
            if registro is None:
                guardado = self.service.crear(form.cleaned_data)
                messages.success(request, f'{self.entidad.capitalize()} "{guardado}" creado(a) correctamente.')
            else:
                guardado = self.service.actualizar(registro.pk, form.cleaned_data)
                messages.success(request, f'{self.entidad.capitalize()} "{guardado}" actualizado(a) correctamente.')
        except RegistroDuplicadoError as error:
            form.add_error(error.campo, error.mensaje)
            messages.error(request, error.mensaje)
            return self.mostrar(request, form, registro)
        except ReglaNegocioError as error:
            messages.error(request, error.mensaje)
            return self.mostrar(request, form, registro)
        return self.ir_al_listado()


class CrearView(FormularioView):
    def get(self, request):
        return self.mostrar(request, self.form_class())

    def post(self, request):
        return self.guardar(request, self.form_class(request.POST))


class EditarView(FormularioView):
    def obtener_o_404(self, pk):
        try:
            return self.service.obtener(pk)
        except RegistroNoEncontradoError as error:
            raise Http404(error.mensaje)

    def get(self, request, pk):
        registro = self.obtener_o_404(pk)
        return self.mostrar(request, self.form_class(instance=registro), registro)

    def post(self, request, pk):
        registro = self.obtener_o_404(pk)
        return self.guardar(request, self.form_class(request.POST, instance=registro), registro)


class EliminarView(CrudBaseView):
    http_method_names = ['post']   # nunca se elimina con un enlace GET

    def post(self, request, pk):
        try:
            nombre = self.service.eliminar(pk)
            messages.success(request, f'{self.entidad.capitalize()} "{nombre}" eliminado(a) correctamente.')
        except ReglaNegocioError as error:
            messages.error(request, error.mensaje)
        return self.ir_al_listado()


class CambiarEstadoView(CrudBaseView):
    http_method_names = ['post']

    def post(self, request, pk):
        try:
            registro = self.service.cambiar_estado(pk)
            estado = 'activado(a)' if registro.activo else 'inactivado(a)'
            messages.success(request, f'{self.entidad.capitalize()} "{registro}" {estado}.')
        except ReglaNegocioError as error:
            messages.error(request, error.mensaje)
        return self.ir_al_listado()


# ---------------- API JSON (la consume el TypeScript) ----------------

class OpcionesApiView(CrudBaseView):
    """GET -> {"resultados": [{"id": 1, "nombre": "..."}]} para llenar <select>."""
    http_method_names = ['get']

    def handle_no_permission(self):
        return JsonResponse({'error': 'Debe iniciar sesión.'}, status=401)

    def get(self, request):
        return JsonResponse({'resultados': self.service.opciones_formulario()})


class DependenciasApiView(OpcionesApiView):
    """GET -> {"puede_eliminar": bool, "dependencias": [...], "mensaje": "..."}."""

    def get(self, request, pk):
        try:
            return JsonResponse(self.service.verificar_eliminacion(pk))
        except RegistroNoEncontradoError as error:
            return JsonResponse({'error': error.mensaje}, status=404)
