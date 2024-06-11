/**
 * Deck Detail Page
 * View and manage cards within a deck
 */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import PageLayout from '../components/PageLayout';
import deckService from '../services/deckService';
import cardService from '../services/cardService';
import './DeckDetail.css';

function DeckDetail() {
  const { deckId } = useParams();
  const navigate = useNavigate();

  const [deck, setDeck] = useState(null);
  const [cards, setCards] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  const [showAddCard, setShowAddCard] = useState(false);
  const [editingCard, setEditingCard] = useState(null);
  const [cardForm, setCardForm] = useState({
    front: '',
    back: '',
    example: '',
    hint: ''
  });
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadDeckAndCards();
  }, [deckId]);

  const loadDeckAndCards = async () => {
    try {
      setLoading(true);
      const [deckData, cardsData] = await Promise.all([
        deckService.getDeckById(deckId),
        cardService.getCardsByDeck(deckId)
      ]);
      setDeck(deckData);
      setCards(cardsData);
      setError('');
    } catch (err) {
      setError('Failed to load deck details');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddCard = () => {
    setShowAddCard(true);
    setEditingCard(null);
    setCardForm({ front: '', back: '', example: '', hint: '' });
  };

  const handleEditCard = (card) => {
    setEditingCard(card);
    setShowAddCard(true);

    // Parse card sides into form
    const formData = { front: '', back: '', example: '', hint: '' };
    card.sides.forEach(side => {
      formData[side.side_type] = side.content;
    });
    setCardForm(formData);
  };

  const handleCancelForm = () => {
    setShowAddCard(false);
    setEditingCard(null);
    setCardForm({ front: '', back: '', example: '', hint: '' });
  };

  const handleSubmitCard = async (e) => {
    e.preventDefault();

    if (!cardForm.front.trim() || !cardForm.back.trim()) {
      setError('Front and back are required');
      return;
    }

    setSubmitting(true);
    setError('');

    try {
      // Build sides array
      const sides = [
        { side_type: 'front', content: cardForm.front, position: 0 },
        { side_type: 'back', content: cardForm.back, position: 1 }
      ];

      if (cardForm.example?.trim()) {
        sides.push({ side_type: 'example', content: cardForm.example, position: 2 });
      }

      if (cardForm.hint?.trim()) {
        sides.push({ side_type: 'hint', content: cardForm.hint, position: 3 });
      }

      if (editingCard) {
        await cardService.updateCard(editingCard.id, sides);
        setSuccessMessage('Card updated successfully!');
      } else {
        await cardService.createCard({
          deck_id: parseInt(deckId),
          sides
        });
        setSuccessMessage('Card created successfully!');
      }

      setTimeout(() => setSuccessMessage(''), 3000);
      handleCancelForm();
      loadDeckAndCards();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to save card');
      console.error(err);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteCard = async (cardId) => {
    if (!window.confirm('Are you sure you want to delete this card?')) {
      return;
    }

    try {
      await cardService.deleteCard(cardId);
      setSuccessMessage('Card deleted successfully!');
      setTimeout(() => setSuccessMessage(''), 3000);
      loadDeckAndCards();
    } catch (err) {
      setError('Failed to delete card');
      console.error(err);
    }
  };

  const getCardSideContent = (card, sideType) => {
    const side = card.sides.find(s => s.side_type === sideType);
    return side ? side.content : '';
  };

  if (loading) {
    return (
      <PageLayout title="Deck Details">
        <div className="loading">Loading deck...</div>
      </PageLayout>
    );
  }

  if (!deck) {
    return (
      <PageLayout title="Error">
        <div className="error-container">Deck not found</div>
      </PageLayout>
    );
  }

  return (
    <PageLayout title={deck.name} showNav={true}>
      <div className="deck-detail-header">
        <div className="deck-info">
          <p className="deck-description">{deck.description || 'No description'}</p>
          <div className="deck-meta">
            <span className="meta-item">{cards.length} cards</span>
            {deck.is_public && <span className="badge-public">Public</span>}
          </div>
        </div>
        <div className="deck-actions-header">
          <button onClick={() => navigate(`/study/${deckId}`)} className="btn-study-deck">
            Study Deck
          </button>
          <button onClick={handleAddCard} className="btn-add-card">
            Add Card
          </button>
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}
      {successMessage && <div className="success-message">{successMessage}</div>}

      {showAddCard && (
        <div className="card-form-container">
          <h3>{editingCard ? 'Edit Card' : 'Add New Card'}</h3>
          <form onSubmit={handleSubmitCard} className="card-form">
            <div className="form-group">
              <label>Front (required)</label>
              <textarea
                value={cardForm.front}
                onChange={(e) => setCardForm({ ...cardForm, front: e.target.value })}
                placeholder="Question or term"
                required
                rows={3}
              />
            </div>

            <div className="form-group">
              <label>Back (required)</label>
              <textarea
                value={cardForm.back}
                onChange={(e) => setCardForm({ ...cardForm, back: e.target.value })}
                placeholder="Answer or definition"
                required
                rows={3}
              />
            </div>

            <div className="form-group">
              <label>Example (optional)</label>
              <textarea
                value={cardForm.example}
                onChange={(e) => setCardForm({ ...cardForm, example: e.target.value })}
                placeholder="Usage example"
                rows={2}
              />
            </div>

            <div className="form-group">
              <label>Hint (optional)</label>
              <textarea
                value={cardForm.hint}
                onChange={(e) => setCardForm({ ...cardForm, hint: e.target.value })}
                placeholder="Helpful hint"
                rows={2}
              />
            </div>

            <div className="form-actions">
              <button type="submit" className="btn-submit" disabled={submitting}>
                {submitting ? 'Saving...' : (editingCard ? 'Update Card' : 'Create Card')}
              </button>
              <button type="button" onClick={handleCancelForm} className="btn-cancel">
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="cards-list">
        {cards.length === 0 ? (
          <div className="empty-state">
            <p>No cards in this deck yet.</p>
            <p>Click "Add Card" to create your first flashcard!</p>
          </div>
        ) : (
          cards.map((card, index) => (
            <div key={card.id} className="card-item">
              <div className="card-number">Card {index + 1}</div>
              <div className="card-content">
                <div className="card-side">
                  <strong>Front:</strong>
                  <p>{getCardSideContent(card, 'front')}</p>
                </div>
                <div className="card-side">
                  <strong>Back:</strong>
                  <p>{getCardSideContent(card, 'back')}</p>
                </div>
                {getCardSideContent(card, 'example') && (
                  <div className="card-side optional">
                    <strong>Example:</strong>
                    <p>{getCardSideContent(card, 'example')}</p>
                  </div>
                )}
                {getCardSideContent(card, 'hint') && (
                  <div className="card-side optional">
                    <strong>Hint:</strong>
                    <p>{getCardSideContent(card, 'hint')}</p>
                  </div>
                )}
              </div>
              <div className="card-actions">
                <button onClick={() => handleEditCard(card)} className="btn-edit">
                  Edit
                </button>
                <button onClick={() => handleDeleteCard(card.id)} className="btn-delete">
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

export default DeckDetail;
