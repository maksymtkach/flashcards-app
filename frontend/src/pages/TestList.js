/**
 * Test List Page
 * Display user's tests and manage them
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import PageLayout from '../components/PageLayout';
import testService from '../services/testService';
import './TestList.css';

function TestList() {
  const [tests, setTests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    loadTests();
  }, []);

  const loadTests = async () => {
    try {
      const data = await testService.getUserTests();
      setTests(data);
      setError('');
    } catch (err) {
      setError('Failed to load tests');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteTest = async (testId) => {
    if (window.confirm('Are you sure you want to delete this test?')) {
      try {
        await testService.deleteTest(testId);
        setSuccessMessage('Test deleted successfully!');
        setTimeout(() => setSuccessMessage(''), 3000);
        loadTests();
      } catch (err) {
        setError('Failed to delete test');
        console.error(err);
      }
    }
  };

  const getAccessBadgeClass = (accessType) => {
    switch (accessType) {
      case 'public':
        return 'badge-public';
      case 'assessment':
        return 'badge-assessment';
      default:
        return 'badge-private';
    }
  };

  const getAccessLabel = (accessType) => {
    switch (accessType) {
      case 'public':
        return 'PUBLIC';
      case 'assessment':
        return 'ASSESSMENT';
      default:
        return 'PRIVATE';
    }
  };

  if (loading) {
    return (
      <PageLayout title="Tests">
        <div className="loading">Loading tests...</div>
      </PageLayout>
    );
  }

  return (
    <PageLayout title="Tests">
      <div className="test-actions-bar">
        <button onClick={() => navigate('/tests/create')} className="btn-primary">
          New Test
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}
      {successMessage && <div className="success-message">{successMessage}</div>}

      <div className="tests-grid">
        {tests.length === 0 ? (
          <div className="empty-state">
            <p>You don't have any tests yet.</p>
            <p>Click "New Test" to get started!</p>
          </div>
        ) : (
          tests.map((test) => (
            <div key={test.id} className="test-card">
              <div className="test-header-row">
                <h3>{test.title}</h3>
                <span className={`badge-access ${getAccessBadgeClass(test.access_type)}`}>
                  {getAccessLabel(test.access_type)}
                </span>
              </div>
              <p className="test-description">{test.description || 'No description'}</p>
              <div className="test-stats">
                <span className="stat-item">
                  <span className="stat-label">Questions:</span> {test.question_count}
                </span>
                {test.time_limit && (
                  <span className="stat-item">
                    <span className="stat-label">Time:</span> {test.time_limit}m
                  </span>
                )}
              </div>
              <div className="test-actions">
                <button onClick={() => navigate(`/tests/${test.id}/edit`)} className="btn-edit">
                  Edit
                </button>
                <button onClick={() => navigate(`/tests/${test.id}/take`)} className="btn-take">
                  Take
                </button>
                <button onClick={() => handleDeleteTest(test.id)} className="btn-delete">
                  Delete
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </PageLayout>
  );
}

export default TestList;
