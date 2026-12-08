const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api';

function extraerMensajeError(data, fallback) {
  if (!data) return fallback;
  if (typeof data.detail === 'string') return data.detail;

  const primerCampo = Object.keys(data)[0];
  if (primerCampo) {
    const valor = data[primerCampo];
    if (Array.isArray(valor) && valor.length > 0) {
      return `${primerCampo}: ${valor[0]}`;
    }
    if (typeof valor === 'string') return valor;
  }
  return fallback;
}

async function request(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(extraerMensajeError(data, 'Ocurrió un error al comunicarse con el servidor.'));
  }

  return data;
}

export function obtenerOrdenes(estado = '') {
  const query = estado ? `?estado=${encodeURIComponent(estado)}` : '';
  return request(`/ordenes/${query}`);
}

export function obtenerDetalleOrden(id) {
  return request(`/ordenes/${id}/`);
}

export function crearOrden({ folio, nombre_producto, cantidad_planeada }) {
  return request('/ordenes/', {
    method: 'POST',
    body: JSON.stringify({
      folio,
      nombre_producto,
      cantidad_planeada: Number(cantidad_planeada),
    }),
  });
}

export function registrarAvance(ordenId, cantidad) {
  return request(`/ordenes/${ordenId}/avances/`, {
    method: 'POST',
    body: JSON.stringify({ cantidad: Number(cantidad) }),
  });
}