/** Punto de entrada: se carga en todas las páginas desde inc/footer.html. */
import { activarConfirmarEliminar } from './confirmar-eliminar.js';
import { cargarSelects } from './select-loader.js';
import { activarValidacion } from './validacion.js';
function iniciar() {
    activarValidacion();
    activarConfirmarEliminar();
    void cargarSelects();
}
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', iniciar);
}
else {
    iniciar();
}
//# sourceMappingURL=main.js.map