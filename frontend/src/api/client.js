/**
 * API client for Film Tracker backend
 */
import { authService } from './auth';

const API_BASE = import.meta.env.VITE_API_ENDPOINT || 'http://localhost:3000';

class ApiClient {
  async request(endpoint, options = {}) {
    const token = authService.getAccessToken();
    
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const url = `${API_BASE}${endpoint}`;
    
    const response = await fetch(url, {
      ...options,
      headers
    });

    if (response.status === 401) {
      // Token expired, redirect to login
      authService.logout();
      return;
    }

    if (response.status === 204) {
      return null;
    }

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.message || 'API request failed');
    }

    return data;
  }

  // Reference data
  async getAllReferences() {
    return this.request('/api/refs/all');
  }

  // Cameras
  async listCameras() {
    return this.request('/api/refs/cameras');
  }

  async createCamera(data) {
    return this.request('/api/refs/cameras', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async updateCamera(cameraId, data) {
    return this.request(`/api/refs/cameras/${cameraId}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async deleteCamera(cameraId) {
    return this.request(`/api/refs/cameras/${cameraId}`, {
      method: 'DELETE'
    });
  }

  // Lenses
  async listLenses() {
    return this.request('/api/refs/lenses');
  }

  async createLens(data) {
    return this.request('/api/refs/lenses', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async updateLens(lensId, data) {
    return this.request(`/api/refs/lenses/${lensId}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async deleteLens(lensId) {
    return this.request(`/api/refs/lenses/${lensId}`, {
      method: 'DELETE'
    });
  }

  // Films
  async listFilms() {
    return this.request('/api/refs/films');
  }

  async createFilm(data) {
    return this.request('/api/refs/films', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async updateFilm(filmId, data) {
    return this.request(`/api/refs/films/${filmId}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async deleteFilm(filmId) {
    return this.request(`/api/refs/films/${filmId}`, {
      method: 'DELETE'
    });
  }

  // Developers
  async listDevelopers() {
    return this.request('/api/refs/developers');
  }

  async createDeveloper(data) {
    return this.request('/api/refs/developers', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async updateDeveloper(developerId, data) {
    return this.request(`/api/refs/developers/${developerId}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async deleteDeveloper(developerId) {
    return this.request(`/api/refs/developers/${developerId}`, {
      method: 'DELETE'
    });
  }

  // Shoots
  async listShoots(params = {}) {
    const query = new URLSearchParams();
    if (params.from) query.append('from', params.from);
    if (params.to) query.append('to', params.to);
    if (params.limit) query.append('limit', params.limit);
    if (params.cursor) query.append('cursor', params.cursor);
    
    const queryString = query.toString();
    return this.request(`/api/shoots${queryString ? '?' + queryString : ''}`);
  }

  async getShoot(shootId) {
    return this.request(`/api/shoots/${shootId}`);
  }

  async createShoot(data) {
    return this.request('/api/shoots', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async updateShoot(shootId, data) {
    return this.request(`/api/shoots/${shootId}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async deleteShoot(shootId) {
    return this.request(`/api/shoots/${shootId}`, {
      method: 'DELETE'
    });
  }

  async listShootsByCamera(cameraId, params = {}) {
    const query = new URLSearchParams();
    if (params.from) query.append('from', params.from);
    if (params.to) query.append('to', params.to);
    if (params.limit) query.append('limit', params.limit);
    if (params.cursor) query.append('cursor', params.cursor);
    
    const queryString = query.toString();
    return this.request(`/api/shoots/by-camera/${cameraId}${queryString ? '?' + queryString : ''}`);
  }

  async listShootsByFilm(filmId, params = {}) {
    const query = new URLSearchParams();
    if (params.from) query.append('from', params.from);
    if (params.to) query.append('to', params.to);
    if (params.limit) query.append('limit', params.limit);
    if (params.cursor) query.append('cursor', params.cursor);
    
    const queryString = query.toString();
    return this.request(`/api/shoots/by-film/${filmId}${queryString ? '?' + queryString : ''}`);
  }

  // Stock
  async listStock() {
    return this.request('/api/stock');
  }

  async updateStock(filmId, data) {
    return this.request(`/api/stock/${filmId}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async reconcileStock() {
    return this.request('/api/stock/reconcile', {
      method: 'POST'
    });
  }

  // Dashboard
  async getDashboardSummary(year) {
    return this.request(`/api/dash/summary?year=${year}`);
  }
}

export const apiClient = new ApiClient();
