import { useState, useEffect } from 'react';
import { apiClient } from '../api/client';

function Stock() {
  const [stock, setStock] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadStock();
  }, []);

  const loadStock = async () => {
    try {
      setLoading(true);
      const response = await apiClient.listStock();
      setStock(response.items || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateQuantity = async (filmId, newQuantity) => {
    try {
      await apiClient.updateStock(filmId, { quantity: parseInt(newQuantity) });
      loadStock();
    } catch (err) {
      alert('Error updating stock: ' + err.message);
    }
  };

  if (loading) return <div className="loading">Loading stock</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h2>Film Stock</h2>
      </div>

      {error && <div className="error">{error}</div>}

      {stock.length === 0 ? (
        <div className="empty-state">
          <p>No stock items — add films in Reference Data first.</p>
        </div>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>Manufacturer</th>
              <th>Film</th>
              <th>ISO</th>
              <th>Format</th>
              <th>Type</th>
              <th>On Hand</th>
              <th>Update</th>
            </tr>
          </thead>
          <tbody>
            {stock.map(item => (
              <tr key={item.filmId}>
                <td style={{ color: 'var(--text-secondary)' }}>{item.film.manufacturer || '—'}</td>
                <td>{item.film.name}</td>
                <td style={{ color: 'var(--accent)', fontVariantNumeric: 'tabular-nums' }}>
                  {item.film.iso || '—'}
                </td>
                <td>
                  <span className="format-badge">{item.film.format}</span>
                </td>
                <td style={{ color: 'var(--text-secondary)' }}>{item.film.filmType}</td>
                <td style={{
                  fontWeight: 600,
                  color: item.quantity > 0 ? 'var(--accent)' : 'var(--text-muted)',
                  fontVariantNumeric: 'tabular-nums'
                }}>
                  {item.quantity}
                </td>
                <td>
                  <input
                    type="number"
                    min="0"
                    className="quantity-input"
                    defaultValue={item.quantity}
                    onBlur={(e) => {
                      if (e.target.value !== item.quantity.toString()) {
                        handleUpdateQuantity(item.filmId, e.target.value);
                      }
                    }}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default Stock;
