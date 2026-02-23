import { BrowserRouter, Routes, Route, Navigate, NavLink } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { authService } from './api/auth';
import Login from './pages/Login';
import Callback from './pages/Callback';
import Shoots from './pages/Shoots';
import References from './pages/References';
import Stock from './pages/Stock';
import Dashboard from './pages/Dashboard';
import './App.css';

function PrivateRoute({ children }) {
  const isAuthenticated = authService.isAuthenticated();
  return isAuthenticated ? children : <Navigate to="/login" />;
}

function App() {
  const [user, setUser] = useState(null);

  useEffect(() => {
    if (authService.isAuthenticated()) {
      setUser(authService.getUserInfo());
    }
  }, []);

  const handleLogout = () => {
    authService.logout();
  };

  return (
    <BrowserRouter>
      <div className="app">
        {authService.isAuthenticated() && (
          <nav className="navbar">
            <div className="nav-brand">
              <h1>
                Film Tracker
                <span className="nav-brand-sub">analog log</span>
              </h1>
            </div>
            <div className="nav-divider" />
            <div className="nav-links">
              <NavLink to="/shoots">Shoots</NavLink>
              <NavLink to="/references">References</NavLink>
              <NavLink to="/stock">Stock</NavLink>
              <NavLink to="/dashboard">Dashboard</NavLink>
            </div>
            <div className="nav-user">
              {user && <span className="nav-user-email">{user.email}</span>}
              <button onClick={handleLogout} className="btn-logout">Sign out</button>
            </div>
          </nav>
        )}

        <main className="main-content">
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/callback" element={<Callback />} />
            <Route
              path="/shoots"
              element={
                <PrivateRoute>
                  <Shoots />
                </PrivateRoute>
              }
            />
            <Route
              path="/references"
              element={
                <PrivateRoute>
                  <References />
                </PrivateRoute>
              }
            />
            <Route
              path="/stock"
              element={
                <PrivateRoute>
                  <Stock />
                </PrivateRoute>
              }
            />
            <Route
              path="/dashboard"
              element={
                <PrivateRoute>
                  <Dashboard />
                </PrivateRoute>
              }
            />
            <Route path="/" element={<Navigate to="/shoots" />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
