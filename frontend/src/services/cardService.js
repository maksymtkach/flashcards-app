/**
 * Card Service
 * API calls for card management
 */

import api from './api';

class CardService {
  /**
   * Get cards in a deck
   * @param {number} deckId
   * @returns {Promise<Array>}
   */
  async getCardsByDeck(deckId) {
    const response = await api.get(`/cards/?deck_id=${deckId}`);
    return response.data;
  }

  /**
   * Get card details
   * @param {number} cardId
   * @returns {Promise<Object>}
   */
  async getCardById(cardId) {
    const response = await api.get(`/cards/${cardId}/`);
    return response.data;
  }

  /**
   * Create a new card with sides
   * @param {Object} cardData - {deck_id, position, sides}
   * @returns {Promise<Object>}
   *
   * Example sides: [
   *   {side_type: 'front', content: 'Question'},
   *   {side_type: 'back', content: 'Answer'}
   * ]
   */
  async createCard(cardData) {
    const response = await api.post('/cards/', cardData);
    return response.data;
  }

  /**
   * Update card sides
   * @param {number} cardId
   * @param {Array} sides
   * @returns {Promise<Object>}
   */
  async updateCard(cardId, sides) {
    const response = await api.put(`/cards/${cardId}/`, { sides });
    return response.data;
  }

  /**
   * Delete card
   * @param {number} cardId
   * @returns {Promise<void>}
   */
  async deleteCard(cardId) {
    await api.delete(`/cards/${cardId}/`);
  }

  /**
   * Reorder cards in a deck
   * @param {number} deckId
   * @param {Array<number>} cardIds - Array of card IDs in new order
   * @returns {Promise<void>}
   */
  async reorderCards(deckId, cardIds) {
    await api.post('/cards/reorder/', {
      deck_id: deckId,
      card_ids: cardIds,
    });
  }
}

export default new CardService();
