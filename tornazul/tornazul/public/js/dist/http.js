/** Utilidades para hablar con la API de Django. */
export class ErrorHttp extends Error {
    constructor(estado, mensaje) {
        super(mensaje);
        this.estado = estado;
    }
}
/** Token CSRF que Django pone en cada formulario con {% csrf_token %}. */
export function obtenerCsrf() {
    const campo = document.querySelector('[name=csrfmiddlewaretoken]');
    return campo?.value ?? '';
}
export async function getJson(url) {
    const respuesta = await fetch(url, {
        headers: { Accept: 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
        credentials: 'same-origin',
    });
    if (!respuesta.ok) {
        throw new ErrorHttp(respuesta.status, `Error ${respuesta.status} consultando ${url}`);
    }
    return (await respuesta.json());
}
//# sourceMappingURL=http.js.map