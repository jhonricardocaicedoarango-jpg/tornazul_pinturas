/** Utilidades para hablar con la API de Django. */

export interface Opcion {
  id: number;
  nombre: string;
  [campo: string]: unknown;
}

export interface RespuestaOpciones {
  resultados: Opcion[];
}

export interface Dependencia {
  entidad: string;
  total: number;
}

export interface RespuestaDependencias {
  puede_eliminar: boolean;
  dependencias: Dependencia[];
  mensaje: string;
}

export class ErrorHttp extends Error {
  constructor(public readonly estado: number, mensaje: string) {
    super(mensaje);
  }
}

/** Token CSRF que Django pone en cada formulario con {% csrf_token %}. */
export function obtenerCsrf(): string {
  const campo = document.querySelector<HTMLInputElement>('[name=csrfmiddlewaretoken]');
  return campo?.value ?? '';
}

export async function getJson<T>(url: string): Promise<T> {
  const respuesta = await fetch(url, {
    headers: { Accept: 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
    credentials: 'same-origin',
  });
  if (!respuesta.ok) {
    throw new ErrorHttp(respuesta.status, `Error ${respuesta.status} consultando ${url}`);
  }
  return (await respuesta.json()) as T;
}
