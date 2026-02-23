/**
 * Cognito authentication with Hosted UI and PKCE
 */

const config = {
  userPoolId: import.meta.env.VITE_USER_POOL_ID,
  clientId: import.meta.env.VITE_USER_POOL_CLIENT_ID,
  domain: import.meta.env.VITE_USER_POOL_DOMAIN,
  callbackUrl: import.meta.env.VITE_CALLBACK_URL || 'http://localhost:5173/callback',
  logoutUrl: import.meta.env.VITE_LOGOUT_URL || 'http://localhost:5173'
};

// PKCE helper functions
function generateRandomString(length) {
  const charset = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~';
  let result = '';
  const randomValues = new Uint8Array(length);
  crypto.getRandomValues(randomValues);
  for (let i = 0; i < length; i++) {
    result += charset[randomValues[i] % charset.length];
  }
  return result;
}

async function sha256(plain) {
  const encoder = new TextEncoder();
  const data = encoder.encode(plain);
  const hash = await crypto.subtle.digest('SHA-256', data);
  return hash;
}

function base64urlencode(buffer) {
  const bytes = new Uint8Array(buffer);
  let str = '';
  for (let i = 0; i < bytes.length; i++) {
    str += String.fromCharCode(bytes[i]);
  }
  return btoa(str)
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=/g, '');
}

async function generateCodeChallenge(verifier) {
  const hashed = await sha256(verifier);
  return base64urlencode(hashed);
}

// Auth service
export const authService = {
  async login() {
    // Generate PKCE parameters
    const codeVerifier = generateRandomString(128);
    const codeChallenge = await generateCodeChallenge(codeVerifier);
    const state = generateRandomString(32);

    // Store in session storage
    sessionStorage.setItem('pkce_code_verifier', codeVerifier);
    sessionStorage.setItem('pkce_state', state);

    // Build authorization URL
    const params = new URLSearchParams({
      response_type: 'code',
      client_id: config.clientId,
      redirect_uri: config.callbackUrl,
      state: state,
      code_challenge: codeChallenge,
      code_challenge_method: 'S256',
      scope: 'openid email profile'
    });

    const authUrl = `${config.domain}/oauth2/authorize?${params.toString()}`;
    window.location.href = authUrl;
  },

  async handleCallback() {
    const urlParams = new URLSearchParams(window.location.search);
    const code = urlParams.get('code');
    const state = urlParams.get('state');
    const error = urlParams.get('error');

    if (error) {
      throw new Error(`Auth error: ${error}`);
    }

    // Verify state
    const storedState = sessionStorage.getItem('pkce_state');
    if (state !== storedState) {
      throw new Error('Invalid state parameter');
    }

    // Get code verifier
    const codeVerifier = sessionStorage.getItem('pkce_code_verifier');
    if (!codeVerifier) {
      throw new Error('Code verifier not found');
    }

    // Exchange code for tokens
    const tokenParams = new URLSearchParams({
      grant_type: 'authorization_code',
      client_id: config.clientId,
      code: code,
      redirect_uri: config.callbackUrl,
      code_verifier: codeVerifier
    });

    const response = await fetch(`${config.domain}/oauth2/token`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      },
      body: tokenParams.toString()
    });

    if (!response.ok) {
      throw new Error('Token exchange failed');
    }

    const tokens = await response.json();

    // Store tokens in session storage
    sessionStorage.setItem('access_token', tokens.access_token);
    sessionStorage.setItem('id_token', tokens.id_token);
    if (tokens.refresh_token) {
      sessionStorage.setItem('refresh_token', tokens.refresh_token);
    }

    // Clean up PKCE parameters
    sessionStorage.removeItem('pkce_code_verifier');
    sessionStorage.removeItem('pkce_state');

    return tokens;
  },

  logout() {
    // Clear tokens
    sessionStorage.removeItem('access_token');
    sessionStorage.removeItem('id_token');
    sessionStorage.removeItem('refresh_token');

    // Redirect to Cognito logout
    const params = new URLSearchParams({
      client_id: config.clientId,
      logout_uri: config.logoutUrl
    });

    window.location.href = `${config.domain}/logout?${params.toString()}`;
  },

  getAccessToken() {
    return sessionStorage.getItem('access_token');
  },

  getIdToken() {
    return sessionStorage.getItem('id_token');
  },

  isAuthenticated() {
    return !!this.getAccessToken();
  },

  getUserInfo() {
    const idToken = this.getIdToken();
    if (!idToken) return null;

    try {
      // Decode JWT (simple base64 decode, no verification needed as API does that)
      const payload = idToken.split('.')[1];
      const decoded = JSON.parse(atob(payload));
      return {
        email: decoded.email,
        sub: decoded.sub
      };
    } catch (e) {
      return null;
    }
  }
};
