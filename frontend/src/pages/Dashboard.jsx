import { useState, useEffect } from 'react';
import { apiClient } from '../api/client';

function Dashboard() {
  const [year, setYear] = useState(new Date().getFullYear().toString());
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadSummary();
  }, [year]);

  const loadSummary = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getDashboardSummary(year);
      setSummary(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading dashboard</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h2>Dashboard</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <label style={{
            fontSize: '0.66rem',
            letterSpacing: '0.13em',
            textTransform: 'uppercase',
            color: 'var(--text-muted)'
          }}>
            Year
          </label>
          <select
            className="year-select"
            value={year}
            onChange={(e) => setYear(e.target.value)}
          >
            {[2024, 2025, 2026, 2027].map(y => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      {summary && (
        <>
          <div className="stat-grid">
            <div className="stat-card">
              <div className="stat-number">{summary.totals.shoots}</div>
              <div className="stat-label">Total Shoots</div>
            </div>
            {Object.entries(summary.totals.byFormat).map(([format, count]) => (
              <div key={format} className="stat-card">
                <div className="stat-number">{count}</div>
                <div className="stat-label">{format}</div>
              </div>
            ))}
            {Object.entries(summary.totals.byFilmType).map(([type, count]) => (
              <div key={type} className="stat-card">
                <div className="stat-number">{count}</div>
                <div className="stat-label">{type}</div>
              </div>
            ))}
          </div>

          <div className="panel">
            <h3>Monthly Counts</h3>
            <table className="table">
              <thead>
                <tr>
                  <th>Month</th>
                  <th>35mm</th>
                  <th>120</th>
                  <th>Total</th>
                </tr>
              </thead>
              <tbody>
                {summary.monthlyCounts.map(month => (
                  <tr key={month.month}>
                    <td style={{ color: 'var(--text-secondary)' }}>{month.month}</td>
                    <td>{month.byFormat['35mm'] || 0}</td>
                    <td>{month.byFormat['120'] || 0}</td>
                    <td style={{ color: 'var(--accent)', fontWeight: 600 }}>{month.total}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="grid-2">
            <div className="panel">
              <h3>Top Cameras</h3>
              <table className="table">
                <thead>
                  <tr>
                    <th>Camera</th>
                    <th>Rolls</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.topCameras.map(camera => (
                    <tr key={camera.cameraId}>
                      <td>{camera.name}</td>
                      <td style={{ color: 'var(--accent)', fontWeight: 600 }}>{camera.count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="panel">
              <h3>Top Films</h3>
              <table className="table">
                <thead>
                  <tr>
                    <th>Film</th>
                    <th>Rolls</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.topFilms.map(film => (
                    <tr key={film.filmId}>
                      <td>{film.label}</td>
                      <td style={{ color: 'var(--accent)', fontWeight: 600 }}>{film.count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

export default Dashboard;
