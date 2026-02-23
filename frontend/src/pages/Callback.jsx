import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService } from '../api/auth';

function Callback() {
  const navigate = useNavigate();
  const [error, setError] = useState(null);

  useEffect(() => {
    const handleAuth = async () => {
      try {
        await authService.handleCallback();
        navigate('/shoots');
      } catch (err) {
        console.error('Auth callback error:', err);
        setError(err.message);
      }
    };

    handleAuth();
  }, [navigate]);

  if (error) {
    return (
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        minHeight: '60vh',
        flexDirection: 'column',
        gap: '1.5rem'
      }}>
        <div className="error" style={{ maxWidth: '480px', padding: '1.5rem' }}>
          <h2 style={{
            fontFamily: 'var(--font-display)',
            fontSize: '1.35rem',
            marginBottom: '0.75rem',
            fontStyle: 'italic'
          }}>
            Authentication Error
          </h2>
          <p>{error}</p>
          <button
            onClick={() => navigate('/login')}
            className="btn"
            style={{ marginTop: '1.25rem' }}
          >
            Back to login
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="loading" style={{ minHeight: '60vh' }}>
      Completing sign in
    </div>
  );
}

export default Callback;
