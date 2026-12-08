import { useEffect, useState } from 'react';
import OrdenDetalle from './components/OrdenDetalle';
import OrdenForm from './components/OrdenForm';
import {
  crearOrden,
  obtenerDetalleOrden,
  obtenerOrdenes,
  registrarAvance,
} from './services/api';
import './App.css';

export default function App() {
  const [ordenes, setOrdenes] = useState([]);
  const [filtroEstado, setFiltroEstado] = useState('');
  const [ordenSeleccionada, setOrdenSeleccionada] = useState(null);
  const [cargandoLista, setCargandoLista] = useState(true);
  const [procesando, setProcesando] = useState(false);
  const [alerta, setAlerta] = useState(null); // { tipo: 'ok' | 'error', texto: string }

  async function cargarOrdenes(estado = filtroEstado) {
    setCargandoLista(true);
    try {
      const data = await obtenerOrdenes(estado);
      setOrdenes(data);
    } catch (err) {
      setAlerta({ tipo: 'error', texto: err.message });
    } finally {
      setCargandoLista(false);
    }
  }

  async function seleccionarOrden(id) {
    try {
      const detalle = await obtenerDetalleOrden(id);
      setOrdenSeleccionada(detalle);
    } catch (err) {
      setAlerta({ tipo: 'error', texto: err.message });
    }
  }

  useEffect(() => {
    cargarOrdenes(filtroEstado);
  }, [filtroEstado]);

  async function handleCrearOrden(payload) {
    setProcesando(true);
    setAlerta(null);
    try {
      const nueva = await crearOrden(payload);
      setAlerta({
        tipo: 'ok',
        texto: `Orden ${nueva.folio} creada correctamente.`,
      });
      await cargarOrdenes(filtroEstado);
      await seleccionarOrden(nueva.id);
      return true;
    } catch (err) {
      setAlerta({ tipo: 'error', texto: err.message });
      return false;
    } finally {
      setProcesando(false);
    }
  }

  async function handleRegistrarAvance(ordenId, cantidad) {
    setProcesando(true);
    setAlerta(null);
    try {
      const respuesta = await registrarAvance(ordenId, cantidad);
      setOrdenSeleccionada(respuesta.orden);
      setAlerta({
        tipo: 'ok',
        texto: `${respuesta.mensaje} (${respuesta.orden.folio}: ${respuesta.orden.cantidad_producida}/${respuesta.orden.cantidad_planeada} uds).`,
      });
      await cargarOrdenes(filtroEstado);
      return true;
    } catch (err) {
      setAlerta({ tipo: 'error', texto: err.message });
      return false;
    } finally {
      setProcesando(false);
    }
  }

  const resumen = {
    total: ordenes.length,
    pendientes: ordenes.filter((o) => o.estado === 'pendiente').length,
    enProceso: ordenes.filter((o) => o.estado === 'en_proceso').length,
    completadas: ordenes.filter((o) => o.estado === 'completada').length,
  };

  return (
    <div className="app-container">
      <header className="top-header">
        <div>
          <h1>Seguimiento de Órdenes de Producción</h1>
          <p>Registro operativo de avances y control en tiempo real</p>
        </div>
        <div className="resumen-badges">
          <span>Total: <strong>{resumen.total}</strong></span>
          <span>Pendientes: <strong>{resumen.pendientes}</strong></span>
          <span>En proceso: <strong>{resumen.enProceso}</strong></span>
          <span>Completadas: <strong>{resumen.completadas}</strong></span>
        </div>
      </header>

      {alerta && (
        <div className={`alerta alerta-${alerta.tipo}`} role="alert">
          <span>{alerta.texto}</span>
          <button
            type="button"
            className="alerta-close"
            onClick={() => setAlerta(null)}
            aria-label="Cerrar alerta"
          >
            ×
          </button>
        </div>
      )}

      <OrdenForm onCrear={handleCrearOrden} cargando={procesando} />

      <main className="main-grid">
        <section className="card">
          <div className="lista-header">
            <h2>Órdenes registradas</h2>
            <select
              aria-label="Filtrar por estado"
              value={filtroEstado}
              onChange={(e) => setFiltroEstado(e.target.value)}
            >
              <option value="">Todos los estados</option>
              <option value="pendiente">Pendiente</option>
              <option value="en_proceso">En proceso</option>
              <option value="completada">Completada</option>
            </select>
          </div>

          {cargandoLista ? (
            <p className="meta-text">Cargando órdenes...</p>
          ) : ordenes.length === 0 ? (
            <p className="meta-text">No hay órdenes para mostrar con este filtro.</p>
          ) : (
            <ul className="ordenes-lista">
              {ordenes.map((orden) => {
                const activa = ordenSeleccionada?.id === orden.id;
                return (
                  <li
                    key={orden.id}
                    className={`orden-item ${activa ? 'activa' : ''}`}
                    onClick={() => seleccionarOrden(orden.id)}
                  >
                    <div className="orden-item-top">
                      <div>
                        <span className="folio-tag">{orden.folio}</span>
                        <h3>{orden.nombre_producto}</h3>
                      </div>
                      <span className={`badge badge-${orden.estado}`}>
                        {orden.estado_display}
                      </span>
                    </div>

                    <div className="orden-item-stats">
                      <span>
                        <strong>{orden.cantidad_producida}</strong> / {orden.cantidad_planeada} uds
                      </span>
                      <strong>{orden.porcentaje_avance}%</strong>
                    </div>

                    <div className="progress-track">
                      <div
                        className={`progress-fill fill-${orden.estado}`}
                        style={{ width: `${Math.min(orden.porcentaje_avance, 100)}%` }}
                      />
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </section>

        <OrdenDetalle
          orden={ordenSeleccionada}
          cargando={procesando}
          onRegistrarAvance={handleRegistrarAvance}
        />
      </main>
    </div>
  );
}