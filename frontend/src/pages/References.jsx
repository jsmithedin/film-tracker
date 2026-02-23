import { useState, useEffect } from 'react';
import { apiClient } from '../api/client';
import Modal from '../components/Modal';

const EMPTY_FORM = {
  name: '',
  manufacturer: '',
  format: '',
  filmType: '',
  iso: '',
  dilution: '',
  devType: '',
};

function References() {
  const [refs, setRefs] = useState({ cameras: [], lenses: [], films: [], developers: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadReferences();
  }, []);

  const loadReferences = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getAllReferences();
      setRefs(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const openAdd = (type) => {
    setForm(EMPTY_FORM);
    setModal({ type, mode: 'add' });
  };

  const openEdit = (type, item) => {
    setForm({
      name: item.name || '',
      manufacturer: item.manufacturer || '',
      format: item.format || '',
      filmType: item.filmType || '',
      iso: item.iso != null ? String(item.iso) : '',
      dilution: item.dilution || '',
      devType: item.devType || '',
    });
    setModal({ type, mode: 'edit', item });
  };

  const handleSubmit = async () => {
    if (!modal) return;
    setSubmitting(true);
    try {
      const { type, mode, item } = modal;
      if (type === 'camera') {
        const data = { name: form.name };
        mode === 'add'
          ? await apiClient.createCamera(data)
          : await apiClient.updateCamera(item.cameraId, data);
      } else if (type === 'lens') {
        const data = { name: form.name };
        mode === 'add'
          ? await apiClient.createLens(data)
          : await apiClient.updateLens(item.lensId, data);
      } else if (type === 'film') {
        const data = {
          name: form.name,
          format: form.format,
          filmType: form.filmType,
          ...(form.manufacturer && { manufacturer: form.manufacturer }),
          ...(form.iso !== '' && { iso: Number(form.iso) }),
        };
        mode === 'add'
          ? await apiClient.createFilm(data)
          : await apiClient.updateFilm(item.filmId, data);
      } else if (type === 'developer') {
        const data = {
          name: form.name,
          ...(form.dilution && { dilution: form.dilution }),
          ...(form.devType && { devType: form.devType }),
        };
        mode === 'add'
          ? await apiClient.createDeveloper(data)
          : await apiClient.updateDeveloper(item.developerId, data);
      }
      setModal(null);
      loadReferences();
    } catch (err) {
      alert('Error: ' + err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteCamera = async (cameraId) => {
    if (!confirm('Delete this camera?')) return;
    try {
      await apiClient.deleteCamera(cameraId);
      loadReferences();
    } catch (err) {
      alert('Error: ' + err.message);
    }
  };

  const handleDeleteLens = async (lensId) => {
    if (!confirm('Delete this lens?')) return;
    try {
      await apiClient.deleteLens(lensId);
      loadReferences();
    } catch (err) {
      alert('Error: ' + err.message);
    }
  };

  const handleDeleteFilm = async (filmId) => {
    if (!confirm('Delete this film?')) return;
    try {
      await apiClient.deleteFilm(filmId);
      loadReferences();
    } catch (err) {
      alert('Error: ' + err.message);
    }
  };

  const handleDeleteDeveloper = async (developerId) => {
    if (!confirm('Delete this developer?')) return;
    try {
      await apiClient.deleteDeveloper(developerId);
      loadReferences();
    } catch (err) {
      alert('Error: ' + err.message);
    }
  };

  const modalTitle = modal
    ? `${modal.mode === 'add' ? 'Add' : 'Edit'} ${modal.type.charAt(0).toUpperCase() + modal.type.slice(1)}`
    : '';

  if (loading) return <div className="loading">Loading references</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h2>Reference Data</h2>
      </div>

      {error && <div className="error">{error}</div>}

      {/* Cameras */}
      <div className="panel">
        <div className="panel-header">
          <h3>Cameras</h3>
          <button className="btn btn-small" onClick={() => openAdd('camera')}>+ Add</button>
        </div>
        <table className="table">
          <thead>
            <tr>
              <th>Name</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {refs.cameras.length === 0 && (
              <tr>
                <td colSpan={2} style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>
                  No cameras added
                </td>
              </tr>
            )}
            {refs.cameras.map(camera => (
              <tr key={camera.cameraId}>
                <td>{camera.name}</td>
                <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                  <button
                    className="btn btn-small btn-secondary"
                    style={{ marginRight: '0.5rem' }}
                    onClick={() => openEdit('camera', camera)}
                  >
                    Edit
                  </button>
                  <button
                    className="btn btn-small btn-danger"
                    onClick={() => handleDeleteCamera(camera.cameraId)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Lenses */}
      <div className="panel">
        <div className="panel-header">
          <h3>Lenses</h3>
          <button className="btn btn-small" onClick={() => openAdd('lens')}>+ Add</button>
        </div>
        <table className="table">
          <thead>
            <tr>
              <th>Name</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {refs.lenses.length === 0 && (
              <tr>
                <td colSpan={2} style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>
                  No lenses added
                </td>
              </tr>
            )}
            {refs.lenses.map(lens => (
              <tr key={lens.lensId}>
                <td>{lens.name}</td>
                <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                  <button
                    className="btn btn-small btn-secondary"
                    style={{ marginRight: '0.5rem' }}
                    onClick={() => openEdit('lens', lens)}
                  >
                    Edit
                  </button>
                  <button
                    className="btn btn-small btn-danger"
                    onClick={() => handleDeleteLens(lens.lensId)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Films */}
      <div className="panel">
        <div className="panel-header">
          <h3>Films</h3>
          <button className="btn btn-small" onClick={() => openAdd('film')}>+ Add</button>
        </div>
        <table className="table">
          <thead>
            <tr>
              <th>Manufacturer</th>
              <th>Name</th>
              <th>ISO</th>
              <th>Format</th>
              <th>Type</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {refs.films.length === 0 && (
              <tr>
                <td colSpan={6} style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>
                  No films added
                </td>
              </tr>
            )}
            {refs.films.map(film => (
              <tr key={film.filmId}>
                <td style={{ color: 'var(--text-secondary)' }}>{film.manufacturer || '—'}</td>
                <td>{film.name}</td>
                <td style={{ color: 'var(--accent)', fontVariantNumeric: 'tabular-nums' }}>
                  {film.iso || '—'}
                </td>
                <td>
                  <span className="format-badge">{film.format}</span>
                </td>
                <td style={{ color: 'var(--text-secondary)' }}>{film.filmType}</td>
                <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                  <button
                    className="btn btn-small btn-secondary"
                    style={{ marginRight: '0.5rem' }}
                    onClick={() => openEdit('film', film)}
                  >
                    Edit
                  </button>
                  <button
                    className="btn btn-small btn-danger"
                    onClick={() => handleDeleteFilm(film.filmId)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Developers */}
      <div className="panel">
        <div className="panel-header">
          <h3>Developers</h3>
          <button className="btn btn-small" onClick={() => openAdd('developer')}>+ Add</button>
        </div>
        <table className="table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Dilution</th>
              <th>Type</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {refs.developers.length === 0 && (
              <tr>
                <td colSpan={4} style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>
                  No developers added
                </td>
              </tr>
            )}
            {refs.developers.map(dev => (
              <tr key={dev.developerId}>
                <td>{dev.name}</td>
                <td style={{ color: 'var(--text-secondary)' }}>{dev.dilution || '—'}</td>
                <td style={{ color: 'var(--text-secondary)' }}>{dev.devType || '—'}</td>
                <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                  <button
                    className="btn btn-small btn-secondary"
                    style={{ marginRight: '0.5rem' }}
                    onClick={() => openEdit('developer', dev)}
                  >
                    Edit
                  </button>
                  <button
                    className="btn btn-small btn-danger"
                    onClick={() => handleDeleteDeveloper(dev.developerId)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {modal && (
        <Modal
          title={modalTitle}
          onClose={() => setModal(null)}
          onSubmit={handleSubmit}
          submitting={submitting}
        >
          <div className="form-group">
            <label>Name *</label>
            <input
              type="text"
              value={form.name}
              onChange={e => setForm(f => ({ ...f, name: e.target.value }))}
              required
            />
          </div>
          {modal.type === 'film' && (
            <>
              <div className="form-group">
                <label>Manufacturer</label>
                <input
                  type="text"
                  value={form.manufacturer}
                  onChange={e => setForm(f => ({ ...f, manufacturer: e.target.value }))}
                />
              </div>
              <div className="form-group">
                <label>Format *</label>
                <select
                  value={form.format}
                  onChange={e => setForm(f => ({ ...f, format: e.target.value }))}
                  required
                >
                  <option value="">— select —</option>
                  <option value="35mm">35mm</option>
                  <option value="120">120</option>
                </select>
              </div>
              <div className="form-group">
                <label>Film Type *</label>
                <select
                  value={form.filmType}
                  onChange={e => setForm(f => ({ ...f, filmType: e.target.value }))}
                  required
                >
                  <option value="">— select —</option>
                  <option value="BW">BW</option>
                  <option value="Colour">Colour</option>
                  <option value="Slide">Slide</option>
                </select>
              </div>
              <div className="form-group">
                <label>ISO</label>
                <input
                  type="number"
                  value={form.iso}
                  onChange={e => setForm(f => ({ ...f, iso: e.target.value }))}
                  placeholder="e.g. 400"
                />
              </div>
            </>
          )}
          {modal.type === 'developer' && (
            <>
              <div className="form-group">
                <label>Dilution</label>
                <input
                  type="text"
                  value={form.dilution}
                  onChange={e => setForm(f => ({ ...f, dilution: e.target.value }))}
                  placeholder="e.g. 1+1"
                />
              </div>
              <div className="form-group">
                <label>Type</label>
                <input
                  type="text"
                  value={form.devType}
                  onChange={e => setForm(f => ({ ...f, devType: e.target.value }))}
                  placeholder="e.g. Rodinal"
                />
              </div>
            </>
          )}
        </Modal>
      )}
    </div>
  );
}

export default References;
