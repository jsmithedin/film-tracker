import { useState, useEffect } from 'react';
import { apiClient } from '../api/client';
import Modal from '../components/Modal';

const EMPTY_FORM = {
  shootDate: '',
  cameraId: '',
  filmId: '',
  lensId: '',
  format: '',
  filmType: '',
  iso: '',
  subject: '',
  notes: '',
  pushedStops: '',
};

function Shoots() {
  const [shoots, setShoots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingShoot, setEditingShoot] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [refs, setRefs] = useState({ cameras: [], films: [], lenses: [] });
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [shootsRes, refsRes] = await Promise.all([
        apiClient.listShoots({ limit: 50 }),
        apiClient.getAllReferences(),
      ]);
      setShoots(shootsRes.items || []);
      setRefs({
        cameras: refsRes.cameras || [],
        films: refsRes.films || [],
        lenses: refsRes.lenses || [],
      });
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const reloadShoots = async () => {
    try {
      const response = await apiClient.listShoots({ limit: 50 });
      setShoots(response.items || []);
    } catch (err) {
      setError(err.message);
    }
  };

  const openAdd = () => {
    setEditingShoot(null);
    setForm(EMPTY_FORM);
    setModalOpen(true);
  };

  const openEdit = (shoot) => {
    setEditingShoot(shoot);
    setForm({
      shootDate: shoot.shootDate || '',
      cameraId: shoot.cameraId || '',
      filmId: shoot.filmId || '',
      lensId: shoot.lensId || '',
      format: shoot.format || '',
      filmType: shoot.filmType || '',
      iso: shoot.iso != null ? String(shoot.iso) : '',
      subject: shoot.subject || '',
      notes: shoot.notes || '',
      pushedStops: shoot.pushedStops != null ? String(shoot.pushedStops) : '',
    });
    setModalOpen(true);
  };

  const handleFilmChange = (filmId) => {
    const film = refs.films.find(f => f.filmId === filmId);
    setForm(f => ({
      ...f,
      filmId,
      format: film ? film.format : f.format,
      filmType: film ? film.filmType : f.filmType,
      iso: film && film.iso != null ? String(film.iso) : f.iso,
    }));
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      const payload = {
        shootDate: form.shootDate,
        cameraId: form.cameraId,
        filmId: form.filmId,
        format: form.format,
        filmType: form.filmType,
        ...(form.lensId && { lensId: form.lensId }),
        ...(form.iso !== '' && { iso: Number(form.iso) }),
        ...(form.subject && { subject: form.subject }),
        ...(form.notes && { notes: form.notes }),
        ...(form.pushedStops !== '' && { pushedStops: Number(form.pushedStops) }),
      };
      if (editingShoot) {
        await apiClient.updateShoot(editingShoot.shootId, payload);
      } else {
        await apiClient.createShoot(payload);
      }
      setModalOpen(false);
      reloadShoots();
    } catch (err) {
      alert('Error: ' + err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (shootId) => {
    if (!confirm('Delete this shoot?')) return;
    try {
      await apiClient.deleteShoot(shootId);
      reloadShoots();
    } catch (err) {
      alert('Error deleting shoot: ' + err.message);
    }
  };

  if (loading) return <div className="loading">Loading shoots</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h2>Shoots</h2>
        <button className="btn" onClick={openAdd}>+ New Shoot</button>
      </div>

      {error && <div className="error">{error}</div>}

      {shoots.length === 0 ? (
        <div className="empty-state">
          <p>No shoots logged yet — record your first roll.</p>
        </div>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Camera</th>
              <th>Film</th>
              <th>Format</th>
              <th>Type</th>
              <th>Subject</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {shoots.map(shoot => (
              <tr key={shoot.shootId}>
                <td style={{
                  color: 'var(--accent)',
                  fontVariantNumeric: 'tabular-nums',
                  letterSpacing: '0.03em'
                }}>
                  {shoot.shootDate}
                </td>
                <td>{shoot.cameraId}</td>
                <td>{shoot.filmId}</td>
                <td>
                  <span className="format-badge">{shoot.format}</span>
                </td>
                <td style={{ color: 'var(--text-secondary)' }}>{shoot.filmType}</td>
                <td style={{ color: 'var(--text-muted)' }}>{shoot.subject || '—'}</td>
                <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                  <button
                    className="btn btn-small btn-secondary"
                    style={{ marginRight: '0.5rem' }}
                    onClick={() => openEdit(shoot)}
                  >
                    Edit
                  </button>
                  <button
                    className="btn btn-small btn-danger"
                    onClick={() => handleDelete(shoot.shootId)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {modalOpen && (
        <Modal
          title={editingShoot ? 'Edit Shoot' : 'New Shoot'}
          onClose={() => setModalOpen(false)}
          onSubmit={handleSubmit}
          submitting={submitting}
        >
          <div className="form-group">
            <label>Date *</label>
            <input
              type="date"
              value={form.shootDate}
              onChange={e => setForm(f => ({ ...f, shootDate: e.target.value }))}
              required
            />
          </div>
          <div className="form-group">
            <label>Camera *</label>
            <select
              value={form.cameraId}
              onChange={e => setForm(f => ({ ...f, cameraId: e.target.value }))}
              required
            >
              <option value="">— select camera —</option>
              {refs.cameras.map(c => (
                <option key={c.cameraId} value={c.cameraId}>{c.name}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>Film *</label>
            <select
              value={form.filmId}
              onChange={e => handleFilmChange(e.target.value)}
              required
            >
              <option value="">— select film —</option>
              {refs.films.map(f => (
                <option key={f.filmId} value={f.filmId}>{f.name}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>Lens</label>
            <select
              value={form.lensId}
              onChange={e => setForm(f => ({ ...f, lensId: e.target.value }))}
            >
              <option value="">— none —</option>
              {refs.lenses.map(l => (
                <option key={l.lensId} value={l.lensId}>{l.name}</option>
              ))}
            </select>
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
          <div className="form-group">
            <label>Subject</label>
            <input
              type="text"
              value={form.subject}
              onChange={e => setForm(f => ({ ...f, subject: e.target.value }))}
              placeholder="Street, portrait, landscape…"
            />
          </div>
          <div className="form-group">
            <label>Notes</label>
            <textarea
              value={form.notes}
              onChange={e => setForm(f => ({ ...f, notes: e.target.value }))}
              placeholder="Any additional notes"
            />
          </div>
        </Modal>
      )}
    </div>
  );
}

export default Shoots;
