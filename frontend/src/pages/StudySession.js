/**
 * Study Session Page
 * Flashcard study interface
 */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import studyService from '../services/studyService';
import './StudySession.css';

function StudySession() {
  const { deckId } = useParams();
  const navigate = useNavigate();

  const [session, setSession] = useState(null);
  const [currentCard, setCurrentCard] = useState(null);
  const [showAnswer, setShowAnswer] = useState(false);
  const [loading, setLoading] = useState(true);
  const [progress, setProgress] = useState(null);

  useEffect(() => {
    startStudySession();
  }, [deckId]);

  const startStudySession = async () => {
    try {
      const newSession = await studyService.startSession({
        deck_id: parseInt(deckId),
        mode: 'flashcard',
      });
      setSession(newSession);
      await loadNextCard(newSession.id);
      await loadProgress(newSession.id);
    } catch (err) {
      console.error('Failed to start session:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadNextCard = async (sessionId) => {
    try {
      const card = await studyService.getNextCard(sessionId);
      setCurrentCard(card);
      setShowAnswer(false);
    } catch (err) {
      console.error('Failed to load next card:', err);
    }
  };

  const loadProgress = async (sessionId) => {
    try {
      const progressData = await studyService.getProgress(sessionId);
      setProgress(progressData);
    } catch (err) {
      console.error('Failed to load progress:', err);
    }
  };

  const handleAnswer = async (isCorrect, qualityRating) => {
    if (!currentCard || !session) return;

    try {
      await studyService.submitAnswer(session.id, {
        card_id: currentCard.id,
        is_correct: isCorrect,
        quality_rating: qualityRating,
      });

      await loadProgress(session.id);
      await loadNextCard(session.id);
    } catch (err) {
      console.error('Failed to submit answer:', err);
    }
  };

  const handleComplete = async () => {
    if (!session) return;

    try {
      await studyService.completeSession(session.id);
      alert(`Session completed! Accuracy: ${progress?.current_accuracy.toFixed(1)}%`);
      navigate('/decks');
    } catch (err) {
      console.error('Failed to complete session:', err);
    }
  };

  if (loading) {
    return <div className="loading">Starting study session...</div>;
  }

  if (!currentCard) {
    return (
      <div className="study-container">
        <div className="study-complete">
          <h2>Session Complete!</h2>
          <p>You've studied all cards in this deck.</p>
          {progress && (
            <div className="final-stats">
              <p>Cards studied: {progress.answered_cards}</p>
              <p>Accuracy: {progress.current_accuracy.toFixed(1)}%</p>
            </div>
          )}
          <button onClick={handleComplete} className="btn-primary">
            Finish & Return
          </button>
        </div>
      </div>
    );
  }

  // Safe access to card sides with fallback
  const frontSide = currentCard?.sides?.find((s) => s.side_type === 'front');
  const backSide = currentCard?.sides?.find((s) => s.side_type === 'back');

  return (
    <div className="study-container">
      {progress && (
        <div className="progress-bar">
          <div
            className="progress-fill"
            style={{ width: `${progress.progress_percentage}%` }}
          />
          <span className="progress-text">
            {progress.answered_cards} / {progress.total_cards} cards
          </span>
        </div>
      )}

      <div className="flashcard" onClick={() => setShowAnswer(!showAnswer)}>
        <div className="card-content">
          {!showAnswer ? (
            <>
              <div className="card-label">Question</div>
              <div className="card-text">{frontSide?.content}</div>
              <div className="card-hint">Click to reveal answer</div>
            </>
          ) : (
            <>
              <div className="card-label">Answer</div>
              <div className="card-text">{backSide?.content}</div>
            </>
          )}
        </div>
      </div>

      {showAnswer && (
        <div className="answer-buttons">
          <p>How well did you know this?</p>
          <div className="quality-buttons">
            <button onClick={() => handleAnswer(false, 1)} className="btn-quality btn-hard">
              Hard
            </button>
            <button onClick={() => handleAnswer(false, 2)} className="btn-quality btn-medium">
              Okay
            </button>
            <button onClick={() => handleAnswer(true, 3)} className="btn-quality btn-good">
              Good
            </button>
            <button onClick={() => handleAnswer(true, 4)} className="btn-quality btn-easy">
              Easy
            </button>
            <button onClick={() => handleAnswer(true, 5)} className="btn-quality btn-perfect">
              Perfect
            </button>
          </div>
        </div>
      )}

      <div className="study-footer">
        <button onClick={() => navigate('/decks')} className="btn-back">
          ← Back to Decks
        </button>
      </div>
    </div>
  );
}

export default StudySession;
