"""
Capa de negocio.

Aquí viven las reglas: no repetir nombres, no eliminar registros en uso,
normalizar datos. No conoce HTTP ni plantillas; recibe diccionarios y devuelve
modelos o lanza excepciones de core.exceptions.
"""
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError, RestrictedError

from .dependencias import contar_dependencias, describir_dependencias
from .exceptions import (
    RegistroConDependenciasError,
    RegistroDuplicadoError,
    RegistroNoEncontradoError,
)


class CrudService:
    repository_class = None
    # Campos que no se pueden repetir: {campo: etiqueta para el mensaje}
    campos_unicos = {'nombre': 'nombre'}

    def __init__(self, repository=None):
        self.repository = repository or self.repository_class()

    # ---------- utilidades ----------
    @property
    def entidad(self):
        return str(self.repository.model._meta.verbose_name)

    def normalizar(self, datos):
        """Limpia los datos antes de guardar. Las subclases la extienden."""
        limpios = dict(datos)
        for campo, valor in limpios.items():
            if isinstance(valor, str):
                limpios[campo] = ' '.join(valor.split())  # quita espacios dobles
        return limpios

    def _validar_unicos(self, datos, excluir_pk=None):
        for campo, etiqueta in self.campos_unicos.items():
            valor = datos.get(campo)
            if valor and self.repository.existe(campo, valor, excluir_pk):
                raise RegistroDuplicadoError(
                    campo, f'Ya existe un(a) {self.entidad} con el {etiqueta} "{valor}".'
                )

    # ---------- consultas ----------
    def listar(self, busqueda=''):
        return self.repository.listar(busqueda)

    def listar_con_dependencias(self, busqueda=''):
        """Lista para la tabla: cada registro con cuántos registros lo usan."""
        filas = []
        for registro in self.listar(busqueda):
            dependencias = contar_dependencias(registro)
            filas.append({
                'registro': registro,
                'dependencias': describir_dependencias(dependencias),
                'puede_eliminar': not dependencias,
            })
        return filas

    def obtener(self, pk):
        registro = self.repository.obtener(pk)
        if registro is None:
            raise RegistroNoEncontradoError(f'El/la {self.entidad} solicitado(a) no existe.')
        return registro

    def opciones_formulario(self):
        """Lo que necesita un <select> de otro formulario (solo activos)."""
        return self.repository.opciones()

    def verificar_eliminacion(self, pk):
        registro = self.obtener(pk)
        dependencias = contar_dependencias(registro)
        mensaje = ''
        if dependencias:
            mensaje = (
                f'No se puede eliminar {self.entidad} "{registro}" porque tiene '
                f'{describir_dependencias(dependencias)} asociado(s). '
                'Puede inactivarlo(a) para que no aparezca en los formularios.'
            )
        return {
            'puede_eliminar': not dependencias,
            'dependencias': [{'entidad': n, 'total': t} for n, t in dependencias],
            'mensaje': mensaje,
        }

    # ---------- comandos ----------
    def crear(self, datos):
        datos = self.normalizar(datos)
        self._validar_unicos(datos)
        return self.repository.crear(**datos)

    def actualizar(self, pk, datos):
        registro = self.obtener(pk)
        datos = self.normalizar(datos)
        self._validar_unicos(datos, excluir_pk=registro.pk)
        return self.repository.actualizar(registro, **datos)

    def cambiar_estado(self, pk):
        registro = self.obtener(pk)
        return self.repository.actualizar(registro, activo=not registro.activo)

    @transaction.atomic
    def eliminar(self, pk):
        registro = self.obtener(pk)
        verificacion = self.verificar_eliminacion(pk)
        if not verificacion['puede_eliminar']:
            raise RegistroConDependenciasError(verificacion['mensaje'], verificacion['dependencias'])
        nombre = str(registro)
        try:
            self.repository.eliminar(registro)
        except (ProtectedError, RestrictedError, IntegrityError) as error:
            # Segunda barrera: la BD o el ORM rechazaron el borrado (p. ej. una
            # tabla creada en phpMyAdmin con FOREIGN KEY que Django no conoce).
            raise RegistroConDependenciasError(
                f'No se puede eliminar {self.entidad} "{nombre}" porque otros registros lo usan.',
                [],
            ) from error
        return nombre
