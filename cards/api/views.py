from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from cards.models import Deck, Card, StudySession, Test, Question, TestAttempt
from cards.services import DeckService, CardService, StudyService, TestService, TestAttemptService
from .serializers import (
    DeckSerializer, DeckDetailSerializer, DeckCreateSerializer,
    CardSerializer, CardCreateSerializer,
    StudySessionSerializer, StudySessionDetailSerializer,
    StudySessionCreateSerializer, StudyAnswerCreateSerializer,
    UserStatisticsSerializer, CardStatisticsSerializer,
    TestSerializer, TestDetailSerializer, TestCreateSerializer,
    QuestionSerializer, QuestionCreateSerializer,
    TestAttemptSerializer, TestAttemptDetailSerializer
)


class DeckViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Deck CRUD operations.
    Similar to Spring Boot @RestController.

    Endpoints:
    - GET /api/decks/ - List user's decks
    - POST /api/decks/ - Create new deck
    - GET /api/decks/{id}/ - Get deck details
    - PUT/PATCH /api/decks/{id}/ - Update deck
    - DELETE /api/decks/{id}/ - Delete deck
    - GET /api/decks/public/ - List public decks
    - POST /api/decks/{id}/clone/ - Clone a deck
    """
    permission_classes = [IsAuthenticated]
    service = DeckService()

    def get_queryset(self):
        """Get decks accessible to the current user."""
        return self.service.get_user_decks(self.request.user)

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return DeckDetailSerializer
        elif self.action == 'create':
            return DeckCreateSerializer
        return DeckSerializer

    def list(self, request):
        """List all decks owned by the user."""
        decks = self.service.get_user_decks(request.user)
        serializer = DeckSerializer(decks, many=True)
        return Response(serializer.data)

    def create(self, request):
        """Create a new deck."""
        serializer = DeckCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            deck = self.service.create_deck(
                user=request.user,
                **serializer.validated_data
            )
            return Response(
                DeckSerializer(deck).data,
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def retrieve(self, request, pk=None):
        """Get deck details with cards."""
        try:
            deck = self.service.get_deck_details(pk, request.user)
            serializer = DeckDetailSerializer(deck)
            return Response(serializer.data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    def update(self, request, pk=None):
        """Update deck (PUT - full update)."""
        return self._update_deck(request, pk, partial=False)

    def partial_update(self, request, pk=None):
        """Update deck (PATCH - partial update)."""
        return self._update_deck(request, pk, partial=True)

    def _update_deck(self, request, pk, partial=False):
        """Helper method for update operations."""
        try:
            deck = self.service.update_deck(
                deck_id=pk,
                user=request.user,
                **request.data
            )
            return Response(DeckSerializer(deck).data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    def destroy(self, request, pk=None):
        """Delete a deck."""
        try:
            self.service.delete_deck(pk, request.user)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=False, methods=['get'])
    def public(self, request):
        """Get all public decks."""
        from cards.repositories import DeckRepository
        public_decks = DeckRepository.get_public_decks()
        serializer = DeckSerializer(public_decks, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def clone(self, request, pk=None):
        """Clone a public deck to user's collection."""
        try:
            cloned_deck = self.service.clone_deck(pk, request.user)
            return Response(
                DeckSerializer(cloned_deck).data,
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search decks by name."""
        query = request.query_params.get('q', '')
        if not query:
            return Response(
                {'error': 'Query parameter "q" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        decks = self.service.search_decks(query, request.user)
        serializer = DeckSerializer(decks, many=True)
        return Response(serializer.data)


class CardViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Card CRUD operations.

    Endpoints:
    - GET /api/cards/ - List all cards (filtered by deck)
    - POST /api/cards/ - Create new card with sides
    - GET /api/cards/{id}/ - Get card details
    - PUT/PATCH /api/cards/{id}/ - Update card sides
    - DELETE /api/cards/{id}/ - Delete card
    - POST /api/cards/reorder/ - Reorder cards in a deck
    """
    permission_classes = [IsAuthenticated]
    service = CardService()

    def get_queryset(self):
        """Get cards, optionally filtered by deck."""
        deck_id = self.request.query_params.get('deck_id')
        if deck_id:
            try:
                return self.service.get_deck_cards(int(deck_id), self.request.user)
            except (ValueError, PermissionError):
                return []
        return []

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return CardCreateSerializer
        return CardSerializer

    def list(self, request):
        """List cards (must provide deck_id query parameter)."""
        deck_id = request.query_params.get('deck_id')
        if not deck_id:
            return Response(
                {'error': 'Query parameter "deck_id" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            cards = self.service.get_deck_cards(int(deck_id), request.user)
            serializer = CardSerializer(cards, many=True)
            return Response(serializer.data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    def create(self, request):
        """Create a new card with sides."""
        serializer = CardCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            card = self.service.create_card_with_sides(
                deck_id=serializer.validated_data['deck_id'],
                user=request.user,
                sides_data=serializer.validated_data['sides'],
                position=serializer.validated_data.get('position')
            )
            return Response(
                CardSerializer(card).data,
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    def retrieve(self, request, pk=None):
        """Get card details."""
        try:
            card = self.service.get_card_details(pk, request.user)
            serializer = CardSerializer(card)
            return Response(serializer.data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    def update(self, request, pk=None):
        """Update card sides."""
        if 'sides' not in request.data:
            return Response(
                {'error': 'Field "sides" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            card = self.service.update_card_sides(
                card_id=pk,
                user=request.user,
                sides_data=request.data['sides']
            )
            return Response(CardSerializer(card).data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    def destroy(self, request, pk=None):
        """Delete a card."""
        try:
            self.service.delete_card(pk, request.user)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=False, methods=['post'])
    def reorder(self, request):
        """Reorder cards in a deck."""
        deck_id = request.data.get('deck_id')
        card_ids = request.data.get('card_ids', [])

        if not deck_id or not card_ids:
            return Response(
                {'error': 'Fields "deck_id" and "card_ids" are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            self.service.reorder_cards(deck_id, request.user, card_ids)
            return Response({'message': 'Cards reordered successfully'})
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )


class StudySessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for StudySession operations.

    Endpoints:
    - GET /api/study-sessions/ - List user's study sessions
    - POST /api/study-sessions/ - Start new study session
    - GET /api/study-sessions/{id}/ - Get session details
    - POST /api/study-sessions/{id}/submit_answer/ - Submit answer
    - POST /api/study-sessions/{id}/complete/ - Complete session
    - POST /api/study-sessions/{id}/abandon/ - Abandon session
    - GET /api/study-sessions/{id}/next_card/ - Get next card
    - GET /api/study-sessions/{id}/progress/ - Get session progress
    - GET /api/study-sessions/statistics/ - Get user statistics
    """
    permission_classes = [IsAuthenticated]
    service = StudyService()

    def get_queryset(self):
        """Get study sessions for the current user."""
        return self.service.get_user_sessions(self.request.user)

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return StudySessionDetailSerializer
        elif self.action == 'create':
            return StudySessionCreateSerializer
        return StudySessionSerializer

    def list(self, request):
        """List all study sessions for the user."""
        sessions = self.service.get_user_sessions(request.user)
        serializer = StudySessionSerializer(sessions, many=True)
        return Response(serializer.data)

    def create(self, request):
        """Start a new study session."""
        serializer = StudySessionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            session = self.service.start_study_session(
                user=request.user,
                **serializer.validated_data
            )
            return Response(
                StudySessionSerializer(session).data,
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    def retrieve(self, request, pk=None):
        """Get study session details."""
        try:
            session = self.service.get_session_details(pk, request.user)
            serializer = StudySessionDetailSerializer(session)
            return Response(serializer.data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=True, methods=['post'])
    def submit_answer(self, request, pk=None):
        """Submit an answer for a card in the session."""
        serializer = StudyAnswerCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            answer = self.service.submit_answer(
                session_id=pk,
                user=request.user,
                **serializer.validated_data
            )
            from .serializers import StudyAnswerSerializer
            return Response(
                StudyAnswerSerializer(answer).data,
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark session as completed."""
        try:
            session = self.service.complete_session(pk, request.user)
            return Response(StudySessionSerializer(session).data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=True, methods=['post'])
    def abandon(self, request, pk=None):
        """Abandon the session."""
        try:
            session = self.service.abandon_session(pk, request.user)
            return Response(StudySessionSerializer(session).data)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=True, methods=['get'])
    def next_card(self, request, pk=None):
        """Get the next card to study in the session."""
        try:
            card = self.service.get_next_card_for_session(pk, request.user)
            if card:
                return Response(CardSerializer(card).data)
            else:
                return Response(
                    {'message': 'No more cards in this session'},
                    status=status.HTTP_200_OK
                )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=True, methods=['get'])
    def progress(self, request, pk=None):
        """Get session progress."""
        try:
            progress = self.service.get_session_progress(pk, request.user)
            return Response(progress)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get user study statistics."""
        stats = self.service.get_user_statistics(request.user)
        serializer = UserStatisticsSerializer(stats)
        return Response(serializer.data)
