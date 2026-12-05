/**
 * Consultar los datos para los formularios.
 *
 * Cualquier <select> con data-opciones-url se llena solo desde la API:
 *
 *   <select name="categoria" class="form-select"
 *           data-opciones-url="{% url 'catalogo:api_categorias' %}"
 *           data-valor="{{ producto.categoria_id|default:'' }}"
 *           data-vacio="Seleccione una categoría" required></select>
 *
 * data-valor  -> opción que queda seleccionada (útil al editar).
 * data-vacio  -> texto de la primera opción vacía.
 */
import { getJson, Opcion, RespuestaOpciones } from './http.js';

function crearOpcion(valor: string, texto: string, seleccionada = false): HTMLOptionElement {
  const opcion = document.createElement('option');
  opcion.value = valor;
  opcion.textContent = texto;
  opcion.selected = seleccionada;
  return opcion;
}

export async function cargarSelect(select: HTMLSelectElement): Promise<void> {
  const url = select.dataset.opcionesUrl;
  if (!url) return;

  const valorActual = select.dataset.valor ?? select.value;
  const textoVacio = select.dataset.vacio ?? 'Seleccione una opción';

  select.disabled = true;
  select.replaceChildren(crearOpcion('', 'Cargando...'));

  try {
    const { resultados } = await getJson<RespuestaOpciones>(url);
    const opciones = resultados.map((item: Opcion) =>
      crearOpcion(String(item.id), item.nombre, String(item.id) === valorActual),
    );
    select.replaceChildren(crearOpcion('', textoVacio, !valorActual), ...opciones);
    if (resultados.length === 0) {
      select.replaceChildren(crearOpcion('', 'No hay registros activos'));
    }
  } catch (error) {
    console.error(error);
    select.replaceChildren(crearOpcion('', 'No se pudieron cargar las opciones'));
  } finally {
    select.disabled = false;
  }
}

export function cargarSelects(raiz: ParentNode = document): Promise<void[]> {
  const selects = raiz.querySelectorAll<HTMLSelectElement>('select[data-opciones-url]');
  return Promise.all(Array.from(selects, cargarSelect));
}
