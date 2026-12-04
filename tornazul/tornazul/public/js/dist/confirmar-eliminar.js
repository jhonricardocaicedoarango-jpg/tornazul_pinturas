/**
 * Manejar restricciones al eliminar registros relacionados (lado cliente).
 *
 * Antes de enviar un formulario con data-confirmar-eliminar se consulta
 * data-dependencias-url. Si el registro está en uso se muestra el motivo y no
 * se envía; si está libre se pide confirmación.
 *
 * El servidor vuelve a validar al eliminar (capa de servicios + PROTECT en la
 * BD), así que aunque alguien se salte este script el registro queda protegido.
 */
import { getJson } from './http.js';
async function alEnviar(evento) {
    const formulario = evento.currentTarget;
    evento.preventDefault();
    const nombre = formulario.dataset.nombre ?? 'este registro';
    const url = formulario.dataset.dependenciasUrl;
    if (url) {
        try {
            const verificacion = await getJson(url);
            if (!verificacion.puede_eliminar) {
                await Swal.fire({ icon: 'error', title: 'No se puede eliminar', text: verificacion.mensaje });
                return;
            }
        }
        catch (error) {
            // Si la verificación falla se sigue: el servidor igual valida al eliminar.
            console.warn('No se pudo verificar dependencias', error);
        }
    }
    const respuesta = await Swal.fire({
        icon: 'warning',
        title: '¿Eliminar registro?',
        text: `Se eliminará "${nombre}". Esta acción no se puede deshacer.`,
        showCancelButton: true,
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar',
        confirmButtonColor: '#dc3545',
    });
    if (respuesta.isConfirmed) {
        formulario.submit(); // submit() no vuelve a disparar el evento
    }
}
export function activarConfirmarEliminar(raiz = document) {
    raiz.querySelectorAll('form[data-confirmar-eliminar]').forEach((formulario) => {
        formulario.addEventListener('submit', (evento) => void alEnviar(evento));
    });
}
//# sourceMappingURL=confirmar-eliminar.js.map