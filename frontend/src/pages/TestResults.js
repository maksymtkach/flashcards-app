/**
 * Test Results Page
 * Display test attempt results with score and detailed feedback
 */

import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import PageLayout from '../components/PageLayout';
import testService from '../services/testService';
import './TestResults.css';

function TestResults() {
  const { attemptId } = useParams();
  const navigate = useNavigate();

  const [attempt, setAttempt] = useState(null);
  const [test, setTest] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [responses, setResponses] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadResults();
  }, [attemptId]);

  const loadResults = async () => {
    try {
      setLoading(true);
      const attemptData = await testService.getAttemptById(attemptId);
      setAttempt(attemptData);

      // Load test details
      const testData = await testService.getTestById(attemptData.test);
      setTest(testData);
      setQuestions(testData.questions);

      // Create responses map for quick lookup
      const responsesMap = {};
      attemptData.responses.forEach(resp => {
        responsesMap[resp.question] = resp;
      });
      setResponses(responsesMap);

      setError('');
    } catch (err) {
      setError('Failed to load test results');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const calculateTotalPoints = () => {
    return questions.reduce((sum, q) => sum + q.points, 0);
  };

  const calculatePercentage = () => {
    const total = calculateTotalPoints();
    if (total === 0) return 0;
    return Math.round((attempt.score / total) * 100);
  };

  const getScoreClass = (percentage) => {
    if (percentage >= 90) return 'excellent';
    if (percentage >= 75) return 'good';
    if (percentage >= 60) return 'passing';
    return 'failing';
  };

  const isAnswerCorrect = (answerId) => {
    const answer = questions
      .flatMap(q => q.answers)
      .find(a => a.id === answerId);
    return answer?.is_correct || false;
  };

  const wasAnswerSelected = (questionId, answerId) => {
    const response = responses[questionId];
    if (!response) return false;
    return response.selected_answers.includes(answerId);
  };

  const getQuestionScore = (question) => {
    const response = responses[question.id];
    if (!response) return 0;
    return response.is_correct ? question.points : 0;
  };

  if (loading) {
    return (
      <PageLayout title="Test Results">
        <div className="loading">Loading results...</div>
      </PageLayout>
    );
  }

  if (error || !attempt || !test) {
    return (
      <PageLayout title="Test Results">
        <div className="error-message">{error || 'Failed to load results'}</div>
        <button onClick={() => navigate('/tests')} className="btn-back">
          ← Back to Tests
        </button>
      </PageLayout>
    );
  }

  const percentage = calculatePercentage();
  const totalPoints = calculateTotalPoints();

  return (
    <PageLayout title="Test Results">
      <div className="results-container">
        {/* Score Summary */}
        <div className={`score-summary ${getScoreClass(percentage)}`}>
          <div className="score-main">
            <div className="score-percentage">{percentage}%</div>
            <div className="score-points">
              {attempt.score} / {totalPoints} points
            </div>
          </div>
          <div className="score-info">
            <div className="info-item">
              <span className="info-label">Test:</span>
              <span className="info-value">{test.title}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Completed:</span>
              <span className="info-value">
                {new Date(attempt.completed_at).toLocaleString()}
              </span>
            </div>
            <div className="info-item">
              <span className="info-label">Questions:</span>
              <span className="info-value">{questions.length}</span>
            </div>
          </div>
        </div>

        {/* Detailed Results */}
        <div className="results-details">
          <h2>Detailed Results</h2>

          <div className="questions-results">
            {questions.map((question, index) => {
              const response = responses[question.id];
              const questionCorrect = response?.is_correct || false;
              const questionScore = getQuestionScore(question);

              return (
                <div
                  key={question.id}
                  className={`question-result ${questionCorrect ? 'correct' : 'incorrect'}`}
                >
                  <div className="question-result-header">
                    <div className="question-result-title">
                      <span className="question-number">Q{index + 1}</span>
                      <span className={`question-status ${questionCorrect ? 'correct' : 'incorrect'}`}>
                        {questionCorrect ? '✓ Correct' : '✗ Incorrect'}
                      </span>
                    </div>
                    <div className="question-score">
                      {questionScore} / {question.points} pts
                    </div>
                  </div>

                  <p className="question-text">{question.question_text}</p>

                  <div className="answers-review">
                    {question.answers.map((answer) => {
                      const selected = wasAnswerSelected(question.id, answer.id);
                      const correct = answer.is_correct;

                      let answerClass = 'answer-review';
                      if (selected && correct) answerClass += ' selected-correct';
                      else if (selected && !correct) answerClass += ' selected-incorrect';
                      else if (!selected && correct) answerClass += ' unselected-correct';

                      return (
                        <div key={answer.id} className={answerClass}>
                          <div className="answer-indicator">
                            {selected && correct && '✓'}
                            {selected && !correct && '✗'}
                            {!selected && correct && '→'}
                          </div>
                          <div className="answer-text">{answer.answer_text}</div>
                          {!selected && correct && (
                            <span className="answer-label">Correct Answer</span>
                          )}
                          {selected && !correct && (
                            <span className="answer-label">Your Answer</span>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Actions */}
        <div className="results-actions">
          <button onClick={() => navigate('/tests')} className="btn-back">
            ← Back to Tests
          </button>
          <button
            onClick={() => navigate(`/tests/${test.id}/take`)}
            className="btn-retake"
          >
            Retake Test
          </button>
        </div>
      </div>
    </PageLayout>
  );
}

export default TestResults;
