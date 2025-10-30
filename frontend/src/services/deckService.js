/**
 * Deck Service
 * API calls for deck management
 */

import api from './api';

class DeckService {
  /**
   * Get all user's decks
   * @returns {Promise<Array>}
   */
  async getUserDecks() {
    const response = await api.get('/decks/');
    return response.data;
  }

  /**
   * Get deck details with cards
   * @param {number} deckId
   * @returns {Promise<Object>}
   */
  async getDeckById(deckId) {
    const response = await api.get(`/decks/${deckId}/`);
    return response.data;
  }

  /**
   * Create a new deck
   * @param {Object} deckData - {name, description, is_public}
   * @returns {Promise<Object>}
   */
  async createDeck(deckData) {
    const response = await api.post('/decks/', deckData);
    return response.data;
  }

  /**
   * Update deck
   * @param {number} deckId
   * @param {Object} updates
   * @returns {Promise<Object>}
   */
  async updateDeck(deckId, updates) {
    const response = await api.patch(`/decks/${deckId}/`, updates);
    return response.data;
  }

  /**
   * Delete deck
   * @param {number} deckId
   * @returns {Promise<void>}
   */
  async deleteDeck(deckId) {
    await api.delete(`/decks/${deckId}/`);
  }

  /**
   * Get all public decks
   * @returns {Promise<Array>}
   */
  async getPublicDecks() {
    const response = await api.get('/decks/public/');
    return response.data;
  }

  /**
   * Clone a deck
   * @param {number} deckId
   * @returns {Promise<Object>}
   */
  async cloneDeck(deckId) {
    const response = await api.post(`/decks/${deckId}/clone/`);
    return response.data;
  }

  /**
   * Search decks
   * @param {string} query
   * @returns {Promise<Array>}
   */
  async searchDecks(query) {
    const response = await api.get(`/decks/search/?q=${query}`);
    return response.data;
  }
}

export default new DeckService();
