import { useState } from 'react';

export default function OrdenForm({ onCrear, cargando }) {
  const [folio, setFolio] = useState('');
  const [nombreProducto, setNombreProducto] = useState('');
  const [cantidadPlaneada, setCantidadPlaneada] = useState('');

  async function handleSubmit(e) {
    e.preventDefault();
    const exito = await onCrear({
      folio: folio.trim(),
      nombre_producto: nombreProducto.trim(),
      cantidad_planeada: cantidadPlaneada,
    });

    if (exito) {
      setFolio('');
      setNombreProducto('');
      setCantidadPlaneada('');
    }
  }

  return (
    <section className="card">
      <h2>Nueva orden de producción</h2>
      <form className="form-grid" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="folio">Folio único</label>
          <input
            id="folio"
            type="text"
            placeholder="Ej. OP-2026-010"
            value={folio}
            onChange={(e) => setFolio(e.target.value)}
            required
          />
        </div>

        <div className="field">
          <label htmlFor="producto">Nombre del producto</label>
          <input
            id="producto"
            type="text"
            placeholder="Ej. Carcasa Metálica Modelo A"
            value={nombreProducto}
            onChange={(e) => setNombreProducto(e.target.value)}
            required
          />
        </div>

        <div className="field">
          <label htmlFor="cantidad">Cantidad planeada</label>
          <input
            id="cantidad"
            type="number"
            min="1"
            step="1"
            placeholder="Ej. 100"
            value={cantidadPlaneada}
            onChange={(e) => setCantidadPlaneada(e.target.value)}
            required
          />
        </div>

        <div className="field field-action">
          <button type="submit" className="btn btn-primary" disabled={cargando}>
            {cargando ? 'Creando...' : '+ Crear orden'}
          </button>
        </div>
      </form>
    </section>
  );
}