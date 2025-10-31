from typing import Optional
from datetime import datetime
from django.contrib.auth.models import User
from django.db.models import QuerySet, Count, Avg
from django.utils import timezone
from cards.models import StudySession, StudyAnswer, Deck, Card


class StudySessionRepository:
    """
    Repository for StudySession model.
    Handles queries related to study sessions.
    """

    @staticmethod
    def get_all() -> QuerySet[StudySession]:
        """Get all study sessions."""
        return StudySession.objects.all()

    @staticmethod
    def get_by_id(session_id: int) -> Optional[StudySession]:
        """Get study session by ID."""
        try:
            return StudySession.objects.prefetch_related('answers').get(id=session_id)
        except StudySession.DoesNotExist:
            return None

    @staticmethod
    def get_by_user(user: User) -> QuerySet[StudySession]:
        """Get all study sessions for a user."""
        return StudySession.objects.filter(user=user).order_by('-started_at')

    @staticmethod
    def get_active_session(user: User, deck: Deck) -> Optional[StudySession]:
        """Get active study session for a user and deck."""
        return StudySession.objects.filter(
            user=user,
            deck=deck,
            status='active'
        ).first()

    @staticmethod
    def create(user: User, deck: Deck, mode: str = 'flashcard') -> StudySession:
        """Create a new study session."""
        return StudySession.objects.create(
            user=user,
            deck=deck,
            mode=mode,
            status='active'
        )

    @staticmethod
    def complete_session(session: StudySession) -> StudySession:
        """Mark a session as completed."""
        session.status = 'completed'
        session.completed_at = timezone.now()
        session.save()
        return session

    @staticmethod
    def abandon_session(session: StudySession) -> StudySession:
        """Mark a session as abandoned."""
        session.status = 'abandoned'
        session.save()
        return session

    @staticmethod
    def get_user_statistics(user: User) -> dict:
        """
        Get study statistics for a user.
        Returns: {
            'total_sessions': int,
            'completed_sessions': int,
            'total_answers': int,
            'avg_accuracy': float
        }
        """
        sessions = StudySession.objects.filter(user=user)
        completed = sessions.filter(status='completed')

        stats = {
            'total_sessions': sessions.count(),
            'completed_sessions': completed.count(),
            'total_answers': StudyAnswer.objects.filter(session__user=user).count(),
            'avg_accuracy': 0.0
        }

        # Calculate average accuracy
        completed_sessions_list = list(completed)
        if completed_sessions_list:
            accuracies = [s.accuracy for s in completed_sessions_list]
            stats['avg_accuracy'] = sum(accuracies) / len(accuracies) if accuracies else 0.0

        return stats


class StudyAnswerRepository:
    """
    Repository for StudyAnswer model.
    Handles queries related to study answers.
    """

    @staticmethod
    def get_by_session(session: StudySession) -> QuerySet[StudyAnswer]:
        """Get all answers for a study session."""
        return StudyAnswer.objects.filter(session=session).order_by('answered_at')

    @staticmethod
    def create(
        session: StudySession,
        card: Card,
        user_answer: Optional[str] = None,
        is_correct: bool = False,
        quality_rating: Optional[int] = None
    ) -> StudyAnswer:
        """Create a new study answer."""
        return StudyAnswer.objects.create(
            session=session,
            card=card,
            user_answer=user_answer,
            is_correct=is_correct,
            quality_rating=quality_rating
        )

    @staticmethod
    def get_card_statistics(card: Card, user: Optional[User] = None) -> dict:
        """
        Get statistics for a specific card.
        Returns: {
            'total_attempts': int,
            'correct_attempts': int,
            'accuracy': float,
            'avg_quality': float
        }
        """
        answers = StudyAnswer.objects.filter(card=card)
        if user:
            answers = answers.filter(session__user=user)

        total = answers.count()
        correct = answers.filter(is_correct=True).count()
        avg_quality = answers.aggregate(avg=Avg('quality_rating'))['avg'] or 0.0

        return {
            'total_attempts': total,
            'correct_attempts': correct,
            'accuracy': (correct / total * 100) if total > 0 else 0.0,
            'avg_quality': round(avg_quality, 2)
        }

    @staticmethod
    def get_difficult_cards(user: User, deck: Deck, limit: int = 10) -> QuerySet[Card]:
        """
        Get cards that the user finds difficult (low quality ratings).
        Returns cards sorted by average quality rating (ascending).
        """
        from django.db.models import Avg

        # Get cards with their average quality rating
        difficult_cards = Card.objects.filter(
            deck=deck,
            study_answers__session__user=user
        ).annotate(
            avg_quality=Avg('study_answers__quality_rating')
        ).order_by('avg_quality')[:limit]

        return difficult_cards

    @staticmethod
    def get_cards_needing_review(user: User, deck: Deck) -> QuerySet[Card]:
        """
        Get cards that need review (answered incorrectly or low quality).
        """
        return Card.objects.filter(
            deck=deck,
            study_answers__session__user=user,
            study_answers__is_correct=False
        ).distinct()
