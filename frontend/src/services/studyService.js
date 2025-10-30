/**
 * Study Service
 * API calls for study sessions and answers
 */

import api from './api';

class StudyService {
  /**
   * Get all user's study sessions
   * @returns {Promise<Array>}
   */
  async getUserSessions() {
    const response = await api.get('/study-sessions/');
    return response.data;
  }

  /**
   * Get session details with answers
   * @param {number} sessionId
   * @returns {Promise<Object>}
   */
  async getSessionById(sessionId) {
    const response = await api.get(`/study-sessions/${sessionId}/`);
    return response.data;
  }

  /**
   * Start a new study session
   * @param {Object} sessionData - {deck_id, mode}
   * @returns {Promise<Object>}
   *
   * Modes: 'flashcard', 'quiz', 'review'
   */
  async startSession(sessionData) {
    const response = await api.post('/study-sessions/', sessionData);
    return response.data;
  }

  /**
   * Submit an answer
   * @param {number} sessionId
   * @param {Object} answerData - {card_id, user_answer, is_correct, quality_rating}
   * @returns {Promise<Object>}
   */
  async submitAnswer(sessionId, answerData) {
    const response = await api.post(
      `/study-sessions/${sessionId}/submit_answer/`,
      answerData
    );
    return response.data;
  }

  /**
   * Complete a session
   * @param {number} sessionId
   * @returns {Promise<Object>}
   */
  async completeSession(sessionId) {
    const response = await api.post(`/study-sessions/${sessionId}/complete/`);
    return response.data;
  }

  /**
   * Abandon a session
   * @param {number} sessionId
   * @returns {Promise<Object>}
   */
  async abandonSession(sessionId) {
    const response = await api.post(`/study-sessions/${sessionId}/abandon/`);
    return response.data;
  }

  /**
   * Get next card in session
   * @param {number} sessionId
   * @returns {Promise<Object|null>}
   */
  async getNextCard(sessionId) {
    const response = await api.get(`/study-sessions/${sessionId}/next_card/`);
    return response.data;
  }

  /**
   * Get session progress
   * @param {number} sessionId
   * @returns {Promise<Object>}
   */
  async getProgress(sessionId) {
    const response = await api.get(`/study-sessions/${sessionId}/progress/`);
    return response.data;
  }

  /**
   * Get user statistics
   * @returns {Promise<Object>}
   */
  async getUserStatistics() {
    const response = await api.get('/study-sessions/statistics/');
    return response.data;
  }
}

export default new StudyService();
