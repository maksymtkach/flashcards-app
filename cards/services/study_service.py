from typing import Optional, List, Dict
from django.contrib.auth.models import User
from cards.models import StudySession, StudyAnswer, Card, Deck
from cards.repositories import (
    StudySessionRepository,
    StudyAnswerRepository,
    DeckRepository,
    CardRepository
)


class StudyService:
    """
    Service layer for Study-related business logic.
    Handles study sessions, answers, and progress tracking.
    """

    def __init__(self):
        self.session_repo = StudySessionRepository()
        self.answer_repo = StudyAnswerRepository()
        self.deck_repo = DeckRepository()
        self.card_repo = CardRepository()

    def start_study_session(
        self,
        user: User,
        deck_id: int,
        mode: str = 'flashcard'
    ) -> StudySession:
        """
        Start a new study session.
        Business logic: Validates deck access, checks for active session.
        """
        deck = self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        # Check access
        if deck.owner != user and not deck.is_public:
            raise PermissionError("You don't have access to this deck")

        # Check if deck has cards
        if deck.card_count == 0:
            raise ValueError("Cannot start study session: deck has no cards")

        # Validate mode
        valid_modes = ['flashcard', 'quiz', 'review']
        if mode not in valid_modes:
            raise ValueError(f"Invalid mode. Must be one of: {', '.join(valid_modes)}")

        # Check for existing active session
        existing_session = self.session_repo.get_active_session(user, deck)
        if existing_session:
            # Return existing active session
            return existing_session

        # Create new session
        return self.session_repo.create(user=user, deck=deck, mode=mode)

    def submit_answer(
        self,
        session_id: int,
        card_id: int,
        user: User,
        user_answer: Optional[str] = None,
        is_correct: bool = False,
        quality_rating: Optional[int] = None
    ) -> StudyAnswer:
        """
        Submit an answer for a card in a study session.
        Business logic: Validates session ownership, card belongs to deck, quality rating.
        """
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError(f"Study session with id {session_id} not found")

        if session.user != user:
            raise PermissionError("You don't have access to this study session")

        if session.status != 'active':
            raise ValueError("Cannot submit answer: session is not active")

        # Validate card
        card = self.card_repo.get_by_id(card_id)
        if not card:
            raise ValueError(f"Card with id {card_id} not found")

        if card.deck != session.deck:
            raise ValueError("Card does not belong to the session's deck")

        # Validate quality rating
        if quality_rating is not None:
            if not (1 <= quality_rating <= 5):
                raise ValueError("Quality rating must be between 1 and 5")

        # Create answer
        return self.answer_repo.create(
            session=session,
            card=card,
            user_answer=user_answer,
            is_correct=is_correct,
            quality_rating=quality_rating
        )

    def complete_session(self, session_id: int, user: User) -> StudySession:
        """
        Mark a study session as completed.
        Business logic: Validates ownership and session status.
        """
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError(f"Study session with id {session_id} not found")

        if session.user != user:
            raise PermissionError("You don't have access to this study session")

        if session.status == 'completed':
            raise ValueError("Session is already completed")

        return self.session_repo.complete_session(session)

    def abandon_session(self, session_id: int, user: User) -> StudySession:
        """
        Abandon a study session.
        Business logic: Marks session as abandoned without completion.
        """
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError(f"Study session with id {session_id} not found")

        if session.user != user:
            raise PermissionError("You don't have access to this study session")

        if session.status != 'active':
            raise ValueError("Can only abandon active sessions")

        return self.session_repo.abandon_session(session)

    def get_session_details(self, session_id: int, user: User) -> StudySession:
        """
        Get study session with all answers.
        Business logic: Validates ownership.
        """
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError(f"Study session with id {session_id} not found")

        if session.user != user:
            raise PermissionError("You don't have access to this study session")

        return session

    def get_user_sessions(self, user: User) -> List[StudySession]:
        """
        Get all study sessions for a user.
        """
        return list(self.session_repo.get_by_user(user))

    def get_user_statistics(self, user: User) -> Dict:
        """
        Get comprehensive study statistics for a user.
        Business logic: Aggregates data from multiple sources.
        """
        return self.session_repo.get_user_statistics(user)

    def get_card_statistics(
        self,
        card_id: int,
        user: Optional[User] = None
    ) -> Dict:
        """
        Get statistics for a specific card.
        Business logic: Shows how difficult the card is based on answers.
        """
        card = self.card_repo.get_by_id(card_id)
        if not card:
            raise ValueError(f"Card with id {card_id} not found")

        return self.answer_repo.get_card_statistics(card, user)

    def get_difficult_cards(
        self,
        user: User,
        deck_id: int,
        limit: int = 10
    ) -> List[Card]:
        """
        Get cards that the user finds difficult.
        Business logic: Returns cards with low quality ratings for review.
        """
        deck = self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        if deck.owner != user and not deck.is_public:
            raise PermissionError("You don't have access to this deck")

        return list(self.answer_repo.get_difficult_cards(user, deck, limit))

    def get_next_card_for_session(
        self,
        session_id: int,
        user: User
    ) -> Optional[Card]:
        """
        Get the next card to study in a session.
        Business logic: Returns cards not yet answered in this session.
        """
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError(f"Study session with id {session_id} not found")

        if session.user != user:
            raise PermissionError("You don't have access to this study session")

        if session.status != 'active':
            raise ValueError("Session is not active")

        # Get cards already answered in this session
        answered_card_ids = session.answers.values_list('card_id', flat=True)

        # Get unanswered cards from the deck
        unanswered_cards = self.card_repo.get_by_deck(session.deck).exclude(
            id__in=answered_card_ids
        )

        return unanswered_cards.first() if unanswered_cards.exists() else None

    def get_session_progress(self, session_id: int, user: User) -> Dict:
        """
        Get progress information for a study session.
        Returns: {
            'total_cards': int,
            'answered_cards': int,
            'remaining_cards': int,
            'current_accuracy': float,
            'progress_percentage': float
        }
        """
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError(f"Study session with id {session_id} not found")

        if session.user != user:
            raise PermissionError("You don't have access to this study session")

        total_cards = session.deck.card_count
        answered_cards = session.answer_count
        remaining_cards = total_cards - answered_cards

        return {
            'total_cards': total_cards,
            'answered_cards': answered_cards,
            'remaining_cards': remaining_cards,
            'current_accuracy': session.accuracy,
            'progress_percentage': (answered_cards / total_cards * 100) if total_cards > 0 else 0
        }
