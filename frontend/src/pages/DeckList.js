/**
 * Deck List Page
 * Display user's decks and manage them
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import deckService from '../services/deckService';
import './DeckList.css';

function DeckList() {
  const [decks, setDecks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newDeck, setNewDeck] = useState({ name: '', description: '', is_public: false });
  const [creating, setCreating] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');

  const { logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    loadDecks();
  }, []);

  const loadDecks = async () => {
    try {
      const data = await deckService.getUserDecks();
      setDecks(data);
      setError('');
    } catch (err) {
      setError('Failed to load decks');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateDeck = async (e) => {
    e.preventDefault();
    if (!newDeck.name.trim()) {
      setError('Deck name is required');
      return;
    }

    setCreating(true);
    setError('');
    try {
      await deckService.createDeck(newDeck);
      setNewDeck({ name: '', description: '', is_public: false });
      setShowCreateForm(false);
      setSuccessMessage('Deck created successfully!');
      setTimeout(() => setSuccessMessage(''), 3000);
      loadDecks();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to create deck');
      console.error(err);
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteDeck = async (deckId) => {
    if (window.confirm('Are you sure you want to delete this deck?')) {
      try {
        await deckService.deleteDeck(deckId);
        loadDecks();
      } catch (err) {
        setError('Failed to delete deck');
        console.error(err);
      }
    }
  };

  const handleStudy = (deckId) => {
    navigate(`/study/${deckId}`);
  };

  if (loading) {
    return <div className="loading">Loading your decks...</div>;
  }

  return (
    <div className="deck-list-container">
      <header className="deck-header">
        <h1>📚 My Flashcard Decks</h1>
        <div className="header-actions">
          <button onClick={() => navigate('/statistics')} className="btn-statistics">
            📊 Statistics
          </button>
          <button onClick={() => setShowCreateForm(!showCreateForm)} className="btn-create">
            {showCreateForm ? 'Cancel' : '+ New Deck'}
          </button>
          <button onClick={logout} className="btn-logout">
            Logout
          </button>
        </div>
      </header>

      {error && <div className="error-message">{error}</div>}
      {successMessage && <div className="success-message">{successMessage}</div>}

      {showCreateForm && (
        <div className="create-deck-form">
          <h3>Create New Deck</h3>
          <form onSubmit={handleCreateDeck}>
            <input
              type="text"
              placeholder="Deck name"
              value={newDeck.name}
              onChange={(e) => setNewDeck({ ...newDeck, name: e.target.value })}
              required
            />
            <textarea
              placeholder="Description (optional)"
              value={newDeck.description}
              onChange={(e) => setNewDeck({ ...newDeck, description: e.target.value })}
            />
            <label>
              <input
                type="checkbox"
                checked={newDeck.is_public}
                onChange={(e) => setNewDeck({ ...newDeck, is_public: e.target.checked })}
              />
              Make public
            </label>
            <button type="submit" className="btn-submit" disabled={creating}>
              {creating ? 'Creating...' : 'Create Deck'}
            </button>
          </form>
        </div>
      )}

      <div className="decks-grid">
        {decks.length === 0 ? (
          <div className="empty-state">
            <p>You don't have any decks yet.</p>
            <p>Click "New Deck" to get started!</p>
          </div>
        ) : (
          decks.map((deck) => (
            <div key={deck.id} className="deck-card">
              <div className="deck-header-row">
                <h3>{deck.name}</h3>
                {deck.is_public && <span className="badge-public">Public</span>}
              </div>
              <p className="deck-description">{deck.description || 'No description'}</p>
              <div className="deck-stats">
                <span>📇 {deck.card_count} cards</span>
                <span>👤 {deck.owner.username}</span>
              </div>
              <div className="deck-actions">
                <button onClick={() => navigate(`/decks/${deck.id}`)} className="btn-view">
                  View Cards
                </button>
                <button onClick={() => handleStudy(deck.id)} className="btn-study">
                  Study
                </button>
                <button onClick={() => handleDeleteDeck(deck.id)} className="btn-delete">
                  Delete
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default DeckList;
