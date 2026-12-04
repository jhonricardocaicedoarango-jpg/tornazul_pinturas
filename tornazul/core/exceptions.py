"""
Excepciones de la capa de negocio.

Los servicios las lanzan y las vistas las convierten en mensajes para el
usuario. Así las vistas no necesitan conocer las reglas, solo mostrar el error.
"""


class ReglaNegocioError(Exception):
    """Base de todos los errores de negocio."""

    def __init__(self, mensaje):
        super().__init__(mensaje)
        self.mensaje = mensaje


class RegistroNoEncontradoError(ReglaNegocioError):
    pass


class RegistroDuplicadoError(ReglaNegocioError):
    def __init__(self, campo, mensaje):
        super().__init__(mensaje)
        self.campo = campo


class RegistroConDependenciasError(ReglaNegocioError):
    """Se intentó eliminar un registro que otros registros están usando."""

    def __init__(self, mensaje, dependencias):
        super().__init__(mensaje)
        self.dependencias = dependencias
