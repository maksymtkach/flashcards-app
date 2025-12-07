/**
 * Test Service
 * API calls for test/quiz management
 */

import api from './api';

class TestService {
  /**
   * Get all user's tests
   * @returns {Promise<Array>}
   */
  async getUserTests() {
    const response = await api.get('/tests/');
    return response.data;
  }

  /**
   * Get public tests
   * @returns {Promise<Array>}
   */
  async getPublicTests() {
    const response = await api.get('/tests/public/');
    return response.data;
  }

  /**
   * Get test details with questions
   * @param {number} testId
   * @returns {Promise<Object>}
   */
  async getTestById(testId) {
    const response = await api.get(`/tests/${testId}/`);
    return response.data;
  }

  /**
   * Create a new test
   * @param {Object} testData - {title, description, time_limit, access_type, is_public}
   * @returns {Promise<Object>}
   */
  async createTest(testData) {
    const response = await api.post('/tests/', testData);
    return response.data;
  }

  /**
   * Update test
   * @param {number} testId
   * @param {Object} updates
   * @returns {Promise<Object>}
   */
  async updateTest(testId, updates) {
    const response = await api.patch(`/tests/${testId}/`, updates);
    return response.data;
  }

  /**
   * Delete test
   * @param {number} testId
   * @returns {Promise<void>}
   */
  async deleteTest(testId) {
    await api.delete(`/tests/${testId}/`);
  }

  /**
   * Add question to test
   * @param {number} testId
   * @param {Object} questionData - {question_text, points, shuffle_answers, allow_multiple_answers, answers}
   * @returns {Promise<Object>}
   */
  async addQuestion(testId, questionData) {
    const response = await api.post(`/tests/${testId}/questions/`, questionData);
    return response.data;
  }

  /**
   * Update question
   * @param {number} questionId
   * @param {Object} questionData
   * @returns {Promise<Object>}
   */
  async updateQuestion(questionId, questionData) {
    const response = await api.patch(`/questions/${questionId}/`, questionData);
    return response.data;
  }

  /**
   * Delete question
   * @param {number} questionId
   * @returns {Promise<void>}
   */
  async deleteQuestion(questionId) {
    await api.delete(`/questions/${questionId}/`);
  }

  /**
   * Reorder questions in a test
   * @param {number} testId
   * @param {Array<number>} questionIds - Array of question IDs in new order
   * @returns {Promise<Object>}
   */
  async reorderQuestions(testId, questionIds) {
    const response = await api.post(`/tests/${testId}/reorder_questions/`, {
      question_ids: questionIds
    });
    return response.data;
  }

  /**
   * Start a test attempt
   * @param {number} testId
   * @returns {Promise<Object>}
   */
  async startAttempt(testId) {
    const response = await api.post('/test-attempts/', { test_id: testId });
    return response.data;
  }

  /**
   * Get attempt details
   * @param {number} attemptId
   * @returns {Promise<Object>}
   */
  async getAttemptById(attemptId) {
    const response = await api.get(`/test-attempts/${attemptId}/`);
    return response.data;
  }

  /**
   * Submit answer for a question
   * @param {number} attemptId
   * @param {number} questionId
   * @param {Array<number>} answerIds - Array of selected answer IDs
   * @returns {Promise<Object>}
   */
  async submitAnswer(attemptId, questionId, answerIds) {
    const response = await api.post(`/test-attempts/${attemptId}/submit_answer/`, {
      question_id: questionId,
      answer_ids: answerIds
    });
    return response.data;
  }

  /**
   * Complete test attempt
   * @param {number} attemptId
   * @returns {Promise<Object>}
   */
  async completeAttempt(attemptId) {
    const response = await api.post(`/test-attempts/${attemptId}/complete/`);
    return response.data;
  }

  /**
   * Get user's test attempts
   * @returns {Promise<Array>}
   */
  async getUserAttempts() {
    const response = await api.get('/test-attempts/');
    return response.data;
  }
}

export default new TestService();
