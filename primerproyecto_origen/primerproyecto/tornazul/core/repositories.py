"""
Capa de acceso a datos.

El repositorio es el ÚNICO lugar que habla con el ORM. Los servicios le piden
datos al repositorio y no saben si vienen de MySQL, SQLite o de un procedimiento
almacenado.
"""
from functools import reduce
from operator import or_

from django.db.models import Q


class BaseRepository:
    model = None
    campos_busqueda = ('nombre',)

    def listar(self, busqueda='', solo_activos=False):
        consulta = self.model.objects.all()
        if solo_activos:
            consulta = consulta.filter(activo=True)
        busqueda = (busqueda or '').strip()
        if busqueda:
            filtros = [Q(**{f'{campo}__icontains': busqueda}) for campo in self.campos_busqueda]
            consulta = consulta.filter(reduce(or_, filtros))
        return consulta

    def obtener(self, pk):
        return self.model.objects.filter(pk=pk).first()

    def crear(self, **datos):
        return self.model.objects.create(**datos)

    def actualizar(self, instancia, **datos):
        for campo, valor in datos.items():
            setattr(instancia, campo, valor)
        instancia.save()
        return instancia

    def eliminar(self, instancia):
        instancia.delete()

    def existe(self, campo, valor, excluir_pk=None):
        """¿Ya hay un registro con ese valor? (sin distinguir mayúsculas)."""
        consulta = self.model.objects.filter(**{f'{campo}__iexact': valor})
        if excluir_pk is not None:
            consulta = consulta.exclude(pk=excluir_pk)
        return consulta.exists()

    def opciones(self, campos=('id', 'nombre')):
        """Datos mínimos para llenar un <select>: solo registros activos."""
        return list(self.listar(solo_activos=True).values(*campos))
