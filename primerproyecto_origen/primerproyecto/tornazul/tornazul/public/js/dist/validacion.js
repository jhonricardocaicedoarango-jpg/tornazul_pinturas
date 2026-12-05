/**
 * Validación en el navegador con los estilos de Bootstrap.
 * Es solo para la experiencia del usuario: la validación real está en Django.
 */
export function activarValidacion(raiz = document) {
    raiz.querySelectorAll('form.needs-validation').forEach((formulario) => {
        formulario.addEventListener('submit', (evento) => {
            if (!formulario.checkValidity()) {
                evento.preventDefault();
                evento.stopPropagation();
            }
            formulario.classList.add('was-validated');
        });
    });
    // <input data-mayusculas> convierte lo escrito a mayúsculas (p. ej. código ISO)
    raiz.querySelectorAll('input[data-mayusculas]').forEach((campo) => {
        campo.addEventListener('input', () => {
            campo.value = campo.value.toUpperCase();
        });
    });
    // Al corregir un campo marcado por el servidor se quita el rojo
    raiz.querySelectorAll('.is-invalid').forEach((campo) => {
        campo.addEventListener('input', () => campo.classList.remove('is-invalid'), { once: true });
    });
}
//# sourceMappingURL=validacion.js.map