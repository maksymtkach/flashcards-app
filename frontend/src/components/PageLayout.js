/**
 * Page Layout Component
 * Common layout wrapper for all pages
 */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './PageLayout.css';

function PageLayout({ children, title, showNav = true, maxWidth = '1200px' }) {
  const navigate = useNavigate();
  const { logout, user } = useAuth();

  return (
    <div className="page-layout">
      {showNav && (
        <nav className="page-nav">
          <div className="nav-container">
            <div className="nav-brand" onClick={() => navigate('/decks')}>
              Flashcards
            </div>
            <div className="nav-links">
              <button
                onClick={() => navigate('/decks')}
                className="nav-link"
              >
                My Decks
              </button>
              <button
                onClick={() => navigate('/tests')}
                className="nav-link"
              >
                Tests
              </button>
              <button
                onClick={() => navigate('/statistics')}
                className="nav-link"
              >
                Statistics
              </button>
              <div className="nav-user">
                <span className="user-name">{user?.username}</span>
                <button onClick={logout} className="btn-logout">
                  Logout
                </button>
              </div>
            </div>
          </div>
        </nav>
      )}
      <main className="page-content" style={{ maxWidth }}>
        {title && (
          <div className="page-header">
            <h1>{title}</h1>
          </div>
        )}
        {children}
      </main>
    </div>
  );
}

export default PageLayout;
