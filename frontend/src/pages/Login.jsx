import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService } from '../api/auth';

function Login() {
  const navigate = useNavigate();

  useEffect(() => {
    if (authService.isAuthenticated()) {
      navigate('/shoots');
    }
  }, [navigate]);

  const handleLogin = () => {
    authService.login();
  };

  return (
    <div className="login-page">
      <div className="login-film-strip login-film-strip--top" />

      <div className="login-card">
        <div className="login-aperture">
          <div className="login-aperture-dot" />
        </div>

        <h1 className="login-title">
          Film<br />Tracker
        </h1>
        <p className="login-subtitle">A personal log for analog photography</p>

        <button onClick={handleLogin} className="login-btn">
          Sign in
        </button>
        <p className="login-hint">Cognito · PKCE flow</p>
      </div>

      <div className="login-film-strip login-film-strip--bottom" />
    </div>
  );
}

export default Login;
