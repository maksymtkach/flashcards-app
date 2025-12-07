/**
 * Test Take Page
 * Interface for students to take tests
 */

import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import PageLayout from '../components/PageLayout';
import testService from '../services/testService';
import './TestTake.css';

function TestTake() {
  const { testId } = useParams();
  const navigate = useNavigate();

  const [attempt, setAttempt] = useState(null);
  const [test, setTest] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [userAnswers, setUserAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [timeRemaining, setTimeRemaining] = useState(null);
  const [timerExpired, setTimerExpired] = useState(false);

  // Start test attempt
  useEffect(() => {
    startTest();
  }, [testId]);

  // Timer countdown
  useEffect(() => {
    if (!test || !test.time_limit || timerExpired) return;

    const interval = setInterval(() => {
      setTimeRemaining((prev) => {
        if (prev <= 1) {
          setTimerExpired(true);
          handleSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [test, timerExpired]);

  const startTest = async () => {
    try {
      setLoading(true);
      const attemptData = await testService.startAttempt(testId);
      setAttempt(attemptData);

      // Load test details
      const testData = await testService.getTestById(testId);
      setTest(testData);

      // Shuffle answers if needed
      const processedQuestions = testData.questions.map(q => ({
        ...q,
        answers: q.shuffle_answers
          ? [...q.answers].sort(() => Math.random() - 0.5)
          : q.answers
      }));

      setQuestions(processedQuestions);

      // Initialize time remaining if time limit exists
      if (testData.time_limit) {
        setTimeRemaining(testData.time_limit * 60); // Convert minutes to seconds
      }

      // Initialize user answers
      const initialAnswers = {};
      processedQuestions.forEach(q => {
        initialAnswers[q.id] = [];
      });
      setUserAnswers(initialAnswers);

      setError('');
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to start test');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerChange = async (questionId, answerId, isMultiple) => {
    let newAnswers;

    if (isMultiple) {
      // Multiple choice - toggle answer
      const current = userAnswers[questionId] || [];
      if (current.includes(answerId)) {
        newAnswers = current.filter(id => id !== answerId);
      } else {
        newAnswers = [...current, answerId];
      }
    } else {
      // Single choice - replace answer
      newAnswers = [answerId];
    }

    setUserAnswers({
      ...userAnswers,
      [questionId]: newAnswers
    });

    // Auto-save answer
    try {
      await testService.submitAnswer(attempt.id, questionId, newAnswers);
    } catch (err) {
      console.error('Failed to save answer:', err);
      // Don't show error to user, they can retry on final submit
    }
  };

  const handleSubmit = async () => {
    if (submitting) return;

    if (!timerExpired && !window.confirm('Are you sure you want to submit the test?')) {
      return;
    }

    setSubmitting(true);
    try {
      // Submit all answers one more time to ensure they're saved
      for (const questionId in userAnswers) {
        try {
          await testService.submitAnswer(
            attempt.id,
            parseInt(questionId),
            userAnswers[questionId]
          );
        } catch (err) {
          console.error(`Failed to submit answer for question ${questionId}:`, err);
        }
      }

      // Complete the attempt
      await testService.completeAttempt(attempt.id);

      // Navigate to results
      navigate(`/tests/results/${attempt.id}`);
    } catch (err) {
      setError('Failed to submit test. Please try again.');
      console.error(err);
      setSubmitting(false);
    }
  };

  const formatTime = (seconds) => {
    if (seconds === null) return '';
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getAnsweredCount = () => {
    return Object.values(userAnswers).filter(answers => answers.length > 0).length;
  };

  if (loading) {
    return (
      <PageLayout title="Loading Test">
        <div className="loading">Loading test...</div>
      </PageLayout>
    );
  }

  if (error && !test) {
    return (
      <PageLayout title="Test">
        <div className="error-message">{error}</div>
        <button onClick={() => navigate('/tests')} className="btn-back">
          ← Back to Tests
        </button>
      </PageLayout>
    );
  }

  return (
    <PageLayout title={test?.title || 'Test'}>
      <div className="test-take-container">
        {/* Test Header */}
        <div className="test-header">
          <div className="test-info">
            {test.description && (
              <p className="test-description">{test.description}</p>
            )}
            <div className="test-meta">
              <span className="meta-item">
                Questions: {questions.length}
              </span>
              <span className="meta-item">
                Answered: {getAnsweredCount()}/{questions.length}
              </span>
              {test.time_limit && (
                <span className={`meta-item timer ${timeRemaining < 60 ? 'warning' : ''}`}>
                  Time: {formatTime(timeRemaining)}
                </span>
              )}
            </div>
          </div>
        </div>

        {error && <div className="error-message">{error}</div>}
        {timerExpired && <div className="warning-message">Time expired! Test submitted automatically.</div>}

        {/* Questions */}
        <div className="questions-container">
          {questions.map((question, index) => (
            <div key={question.id} className="question-block">
              <div className="question-header">
                <span className="question-number">Question {index + 1}</span>
                <span className="question-points">{question.points} pts</span>
                {question.allow_multiple_answers && (
                  <span className="question-hint">Select all that apply</span>
                )}
              </div>

              <p className="question-text">{question.question_text}</p>

              <div className="answers-list">
                {question.answers.map((answer) => (
                  <label
                    key={answer.id}
                    className={`answer-option ${
                      userAnswers[question.id]?.includes(answer.id) ? 'selected' : ''
                    }`}
                  >
                    <input
                      type={question.allow_multiple_answers ? 'checkbox' : 'radio'}
                      name={`question-${question.id}`}
                      value={answer.id}
                      checked={userAnswers[question.id]?.includes(answer.id) || false}
                      onChange={() => handleAnswerChange(
                        question.id,
                        answer.id,
                        question.allow_multiple_answers
                      )}
                      disabled={submitting || timerExpired}
                    />
                    <span className="answer-text">{answer.answer_text}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* Submit Section */}
        <div className="submit-section">
          <div className="submit-info">
            <p>
              You have answered {getAnsweredCount()} out of {questions.length} questions.
            </p>
            {getAnsweredCount() < questions.length && (
              <p className="warning-text">
                You have unanswered questions. They will be marked as incorrect.
              </p>
            )}
          </div>
          <div className="submit-actions">
            <button
              onClick={() => navigate('/tests')}
              className="btn-cancel"
              disabled={submitting}
            >
              Cancel
            </button>
            <button
              onClick={handleSubmit}
              className="btn-submit"
              disabled={submitting || timerExpired}
            >
              {submitting ? 'Submitting...' : 'Submit Test'}
            </button>
          </div>
        </div>
      </div>
    </PageLayout>
  );
}

export default TestTake;
