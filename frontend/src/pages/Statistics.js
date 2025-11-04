/**
 * Statistics Dashboard
 * Display user study statistics and progress
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import studyService from '../services/studyService';
import './Statistics.css';

function Statistics() {
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadStatistics();
  }, []);

  const loadStatistics = async () => {
    try {
      setLoading(true);
      const [statsData, sessionsData] = await Promise.all([
        studyService.getUserStatistics(),
        studyService.getUserSessions()
      ]);
      setStats(statsData);
      setSessions(sessionsData.slice(0, 10)); // Get last 10 sessions
      setError('');
    } catch (err) {
      setError('Failed to load statistics');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const formatDuration = (seconds) => {
    if (!seconds) return '0m';
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    if (hours > 0) {
      return `${hours}h ${minutes}m`;
    }
    return `${minutes}m`;
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getStatusBadgeClass = (status) => {
    switch (status) {
      case 'completed':
        return 'status-completed';
      case 'active':
        return 'status-active';
      case 'abandoned':
        return 'status-abandoned';
      default:
        return '';
    }
  };

  if (loading) {
    return <div className="loading">Loading statistics...</div>;
  }

  return (
    <div className="statistics-container">
      <div className="stats-header">
        <button onClick={() => navigate('/decks')} className="btn-back">
          ← Back to Decks
        </button>
        <h1>📊 Your Study Statistics</h1>
      </div>

      {error && <div className="error-message">{error}</div>}

      {stats && (
        <>
          <div className="stats-overview">
            <div className="stat-card">
              <div className="stat-icon">📚</div>
              <div className="stat-content">
                <div className="stat-value">{stats.total_sessions || 0}</div>
                <div className="stat-label">Total Sessions</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">✅</div>
              <div className="stat-content">
                <div className="stat-value">{stats.completed_sessions || 0}</div>
                <div className="stat-label">Completed</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">📝</div>
              <div className="stat-content">
                <div className="stat-value">{stats.total_answers || 0}</div>
                <div className="stat-label">Cards Studied</div>
              </div>
            </div>

            <div className="stat-card highlight">
              <div className="stat-icon">🎯</div>
              <div className="stat-content">
                <div className="stat-value">{stats.average_accuracy?.toFixed(1) || 0}%</div>
                <div className="stat-label">Accuracy</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">⏱️</div>
              <div className="stat-content">
                <div className="stat-value">{formatDuration(stats.total_study_time)}</div>
                <div className="stat-label">Study Time</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">⭐</div>
              <div className="stat-content">
                <div className="stat-value">{stats.average_quality?.toFixed(1) || 0}</div>
                <div className="stat-label">Avg Quality</div>
              </div>
            </div>
          </div>

          {stats.total_sessions === 0 && (
            <div className="empty-state">
              <p>No study sessions yet!</p>
              <p>Start studying your decks to see your progress here.</p>
              <button onClick={() => navigate('/decks')} className="btn-start-studying">
                Go to Decks
              </button>
            </div>
          )}
        </>
      )}

      {sessions.length > 0 && (
        <div className="recent-sessions">
          <h2>Recent Study Sessions</h2>
          <div className="sessions-list">
            {sessions.map((session) => (
              <div key={session.id} className="session-item">
                <div className="session-header">
                  <div className="session-deck-name">{session.deck_name || 'Unknown Deck'}</div>
                  <span className={`session-status ${getStatusBadgeClass(session.status)}`}>
                    {session.status}
                  </span>
                </div>
                <div className="session-details">
                  <div className="session-stats">
                    <span>📅 {formatDate(session.started_at)}</span>
                    <span>📝 {session.answer_count} cards</span>
                    {session.status === 'completed' && (
                      <>
                        <span>🎯 {session.accuracy?.toFixed(1)}% accuracy</span>
                        <span>⏱️ {formatDuration(session.duration_seconds)}</span>
                      </>
                    )}
                  </div>
                </div>
                {session.status === 'completed' && session.accuracy !== undefined && (
                  <div className="progress-bar">
                    <div
                      className="progress-fill"
                      style={{
                        width: `${session.accuracy}%`,
                        background: session.accuracy >= 80
                          ? 'linear-gradient(90deg, #4caf50, #66bb6a)'
                          : session.accuracy >= 60
                          ? 'linear-gradient(90deg, #ff9800, #ffa726)'
                          : 'linear-gradient(90deg, #f44336, #e57373)'
                      }}
                    />
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Statistics;
