import { useState } from 'react';

function formatearFecha(isoString) {
  if (!isoString) return '—';
  return new Date(isoString).toLocaleString('es-MX', {
    dateStyle: 'medium',
    timeStyle: 'short',
  });
}

export default function OrdenDetalle({ orden, cargando, onRegistrarAvance }) {
  const [cantidad, setCantidad] = useState('');

  if (!orden) {
    return (
      <section className="card detalle-vacio">
        <h2>Detalle y registro de avances</h2>
        <p>Selecciona una orden de la lista para reportar unidades fabricadas y consultar su historial.</p>
      </section>
    );
  }

  const estaCompletada = orden.estado === 'completada';

  async function handleSubmit(e) {
    e.preventDefault();
    const exito = await onRegistrarAvance(orden.id, cantidad);
    if (exito) {
      setCantidad('');
    }
  }

  return (
    <section className="card">
      <div className="detalle-header">
        <div>
          <span className="folio-tag">{orden.folio}</span>
          <h2>{orden.nombre_producto}</h2>
          <p className="meta-text">Creada el {formatearFecha(orden.fecha_creacion)}</p>
        </div>
        <span className={`badge badge-${orden.estado}`}>{orden.estado_display}</span>
      </div>

      <div className="metricas-orden">
        <div className="metrica-box">
          <span>Planeada</span>
          <strong>{orden.cantidad_planeada}</strong>
        </div>
        <div className="metrica-box">
          <span>Producida</span>
          <strong>{orden.cantidad_producida}</strong>
        </div>
        <div className="metrica-box">
          <span>Restante</span>
          <strong>{orden.cantidad_restante}</strong>
        </div>
        <div className="metrica-box">
          <span>Avance</span>
          <strong>{orden.porcentaje_avance}%</strong>
        </div>
      </div>

      <div className="progress-track large">
        <div
          className={`progress-fill fill-${orden.estado}`}
          style={{ width: `${Math.min(orden.porcentaje_avance, 100)}%` }}
        />
      </div>

      <div className="avance-box">
        <h3>Registrar avance de producción</h3>
        {estaCompletada ? (
          <p className="aviso-completada">
            Esta orden ya alcanzó el 100% de su producción. No se permiten nuevos avances.
          </p>
        ) : (
          <form className="avance-form" onSubmit={handleSubmit}>
            <input
              type="number"
              step="1"
              placeholder={`Unidades fabricadas (máx. ${orden.cantidad_restante})`}
              value={cantidad}
              onChange={(e) => setCantidad(e.target.value)}
              required
            />
            <button type="submit" className="btn btn-success" disabled={cargando}>
              {cargando ? 'Guardando...' : 'Registrar avance'}
            </button>
          </form>
        )}
      </div>

      <div className="historial-box">
        <h3>Historial de avances ({orden.avances?.length || 0})</h3>
        {!orden.avances || orden.avances.length === 0 ? (
          <p className="meta-text">Aún no hay avances registrados para esta orden.</p>
        ) : (
          <table className="tabla-historial">
            <thead>
              <tr>
                <th>#</th>
                <th>Unidades fabricadas</th>
                <th>Fecha y hora</th>
              </tr>
            </thead>
            <tbody>
              {orden.avances.map((av, idx) => (
                <tr key={av.id}>
                  <td>{orden.avances.length - idx}</td>
                  <td>
                    <strong>+{av.cantidad} uds</strong>
                  </td>
                  <td>{formatearFecha(av.fecha_registro)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </section>
  );
}