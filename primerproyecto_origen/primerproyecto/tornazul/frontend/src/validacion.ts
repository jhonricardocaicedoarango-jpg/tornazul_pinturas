/**
 * Validación en el navegador con los estilos de Bootstrap.
 * Es solo para la experiencia del usuario: la validación real está en Django.
 */
export function activarValidacion(raiz: ParentNode = document): void {
  raiz.querySelectorAll<HTMLFormElement>('form.needs-validation').forEach((formulario) => {
    formulario.addEventListener('submit', (evento) => {
      if (!formulario.checkValidity()) {
        evento.preventDefault();
        evento.stopPropagation();
      }
      formulario.classList.add('was-validated');
    });
  });

  // <input data-mayusculas> convierte lo escrito a mayúsculas (p. ej. código ISO)
  raiz.querySelectorAll<HTMLInputElement>('input[data-mayusculas]').forEach((campo) => {
    campo.addEventListener('input', () => {
      campo.value = campo.value.toUpperCase();
    });
  });

  // Al corregir un campo marcado por el servidor se quita el rojo
  raiz.querySelectorAll<HTMLElement>('.is-invalid').forEach((campo) => {
    campo.addEventListener('input', () => campo.classList.remove('is-invalid'), { once: true });
  });
}
