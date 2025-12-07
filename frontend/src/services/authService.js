/**
 * Authentication Service
 * Handles user login, logout, and token management
 */

import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

class AuthService {
  /**
   * Login user and store JWT tokens
   * @param {string} username
   * @param {string} password
   * @returns {Promise<Object>} User data and tokens
   */
  async login(username, password) {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/login/`, {
        username,
        password,
      });

      const { access, refresh } = response.data;

      // Store tokens in localStorage
      localStorage.setItem('access_token', access);
      localStorage.setItem('refresh_token', refresh);

      // Decode JWT to get user info (basic decoding)
      const user = this.decodeToken(access);

      return { user, access, refresh };
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * Register a new user
   * @param {Object} userData - username, email, password
   * @returns {Promise<Object>} Created user
   */
  async register(userData) {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/register/`, userData);
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * Logout user - clear tokens
   */
  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    window.location.href = '/login';
  }

  /**
   * Check if user is authenticated
   * @returns {boolean}
   */
  isAuthenticated() {
    const token = localStorage.getItem('access_token');
    if (!token) return false;

    // Check if token is expired
    try {
      const decoded = this.decodeToken(token);
      const currentTime = Date.now() / 1000;
      return decoded.exp > currentTime;
    } catch (error) {
      return false;
    }
  }

  /**
   * Get current user from token
   * @returns {Object|null}
   */
  getCurrentUser() {
    const token = localStorage.getItem('access_token');
    if (!token) return null;

    try {
      return this.decodeToken(token);
    } catch (error) {
      return null;
    }
  }

  /**
   * Decode JWT token (basic decode, not verification)
   * @param {string} token
   * @returns {Object}
   */
  decodeToken(token) {
    try {
      const base64Url = token.split('.')[1];
      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
      const jsonPayload = decodeURIComponent(
        atob(base64)
          .split('')
          .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
          .join('')
      );
      return JSON.parse(jsonPayload);
    } catch (error) {
      throw new Error('Invalid token');
    }
  }

  /**
   * Handle API errors
   * @param {Error} error
   * @returns {Error}
   */
  handleError(error) {
    if (error.response) {
      // Server responded with error
      const message = error.response.data?.error || error.response.data?.detail || 'An error occurred';
      return new Error(message);
    } else if (error.request) {
      // Request made but no response
      return new Error('No response from server. Please check your connection.');
    } else {
      // Something else happened
      return new Error(error.message || 'An unexpected error occurred');
    }
  }
}

export default new AuthService();
