from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from cards.models import Test, Question, TestAttempt
from cards.services import TestService, TestAttemptService
from .serializers import (
    TestSerializer, TestDetailSerializer, TestCreateSerializer,
    QuestionSerializer, QuestionCreateSerializer,
    TestAttemptSerializer, TestAttemptDetailSerializer
)


class TestViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Test CRUD operations.

    Endpoints:
    - GET /api/tests/ - List user's tests
    - POST /api/tests/ - Create new test
    - GET /api/tests/{id}/ - Get test details
    - PUT/PATCH /api/tests/{id}/ - Update test
    - DELETE /api/tests/{id}/ - Delete test
    - GET /api/tests/public/ - List public tests
    - POST /api/tests/{id}/questions/ - Add question to test
    - POST /api/tests/{id}/reorder_questions/ - Reorder questions
    """
    permission_classes = [IsAuthenticated]
    service = TestService()

    def get_queryset(self):
        """Get tests accessible to the current user."""
        return self.service.get_user_tests(self.request.user)

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return TestDetailSerializer
        elif self.action == 'create':
            return TestCreateSerializer
        return TestSerializer

    def list(self, request):
        """List all tests owned by the user."""
        tests = self.service.get_user_tests(request.user)
        serializer = TestSerializer(tests, many=True)
        return Response(serializer.data)

    def create(self, request):
        """Create a new test."""
        serializer = TestCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            test = self.service.create_test(
                user=request.user,
                **serializer.validated_data
            )
            return Response(
                TestSerializer(test).data,
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def retrieve(self, request, pk=None):
        """Get test details with questions."""
        try:
            test = self.service.get_test_details(pk, request.user)
            serializer = TestDetailSerializer(test)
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
        """Update test (PUT - full update)."""
        return self._update_test(request, pk, partial=False)

    def partial_update(self, request, pk=None):
        """Update test (PATCH - partial update)."""
        return self._update_test(request, pk, partial=True)

    def _update_test(self, request, pk, partial=False):
        """Helper method for update operations."""
        try:
            test = self.service.update_test(
                test_id=pk,
                user=request.user,
                **request.data
            )
            return Response(TestSerializer(test).data)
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
        """Delete a test."""
        try:
            self.service.delete_test(pk, request.user)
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
        """Get all public tests."""
        public_tests = self.service.get_public_tests()
        serializer = TestSerializer(public_tests, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def questions(self, request, pk=None):
        """Add a question to the test."""
        serializer = QuestionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            question = self.service.create_question_with_answers(
                test_id=pk,
                user=request.user,
                question_text=serializer.validated_data['question_text'],
                answers_data=serializer.validated_data['answers'],
                points=serializer.validated_data.get('points', 1),
                shuffle_answers=serializer.validated_data.get('shuffle_answers', False),
                allow_multiple_answers=serializer.validated_data.get('allow_multiple_answers', False),
                position=serializer.validated_data.get('position')
            )
            return Response(
                QuestionSerializer(question).data,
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
    def reorder_questions(self, request, pk=None):
        """Reorder questions in a test."""
        question_ids = request.data.get('question_ids', [])

        if not question_ids:
            return Response(
                {'error': 'Field "question_ids" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            self.service.reorder_questions(pk, request.user, question_ids)
            return Response({'message': 'Questions reordered successfully'})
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


class QuestionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Question CRUD operations.

    Endpoints:
    - GET /api/questions/{id}/ - Get question details
    - PUT/PATCH /api/questions/{id}/ - Update question
    - DELETE /api/questions/{id}/ - Delete question
    """
    permission_classes = [IsAuthenticated]
    service = TestService()

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action in ['update', 'partial_update']:
            return QuestionCreateSerializer
        return QuestionSerializer

    def retrieve(self, request, pk=None):
        """Get question details."""
        from cards.repositories.test_repository import QuestionRepository
        question = QuestionRepository.get_by_id(pk)

        if not question:
            return Response(
                {'error': 'Question not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check permission
        if question.test.owner != request.user:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = QuestionSerializer(question)
        return Response(serializer.data)

    def update(self, request, pk=None):
        """Update question (PUT)."""
        return self._update_question(request, pk)

    def partial_update(self, request, pk=None):
        """Update question (PATCH)."""
        return self._update_question(request, pk)

    def _update_question(self, request, pk):
        """Helper method for update operations."""
        serializer = QuestionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            question = self.service.update_question(
                question_id=pk,
                user=request.user,
                question_text=serializer.validated_data['question_text'],
                answers_data=serializer.validated_data.get('answers'),
                points=serializer.validated_data.get('points'),
                shuffle_answers=serializer.validated_data.get('shuffle_answers'),
                allow_multiple_answers=serializer.validated_data.get('allow_multiple_answers')
            )
            return Response(QuestionSerializer(question).data)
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
        """Delete a question."""
        try:
            self.service.delete_question(pk, request.user)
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


class TestAttemptViewSet(viewsets.ModelViewSet):
    """
    ViewSet for TestAttempt operations.

    Endpoints:
    - GET /api/test-attempts/ - List user's test attempts
    - POST /api/test-attempts/ - Start new test attempt
    - GET /api/test-attempts/{id}/ - Get attempt details
    - POST /api/test-attempts/{id}/submit_answer/ - Submit answer
    - POST /api/test-attempts/{id}/complete/ - Complete attempt
    """
    permission_classes = [IsAuthenticated]
    service = TestAttemptService()

    def get_queryset(self):
        """Get test attempts for the current user."""
        return self.service.get_user_attempts(self.request.user)

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return TestAttemptDetailSerializer
        return TestAttemptSerializer

    def list(self, request):
        """List all test attempts for the user."""
        attempts = self.service.get_user_attempts(request.user)
        serializer = TestAttemptSerializer(attempts, many=True)
        return Response(serializer.data)

    def create(self, request):
        """Start a new test attempt."""
        test_id = request.data.get('test_id')

        if not test_id:
            return Response(
                {'error': 'Field "test_id" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            attempt = self.service.start_attempt(test_id, request.user)
            return Response(
                TestAttemptSerializer(attempt).data,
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
        """Get test attempt details."""
        try:
            attempt = self.service.get_attempt_details(pk, request.user)
            serializer = TestAttemptDetailSerializer(attempt)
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
        """Submit an answer for a question."""
        question_id = request.data.get('question_id')
        answer_ids = request.data.get('answer_ids', [])

        if not question_id or not isinstance(answer_ids, list):
            return Response(
                {'error': 'Fields "question_id" and "answer_ids" (array) are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            from .serializers import QuestionResponseSerializer
            response = self.service.submit_answer(
                attempt_id=pk,
                user=request.user,
                question_id=question_id,
                answer_ids=answer_ids
            )
            return Response(
                QuestionResponseSerializer(response).data,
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
        """Mark attempt as completed."""
        try:
            attempt = self.service.complete_attempt(pk, request.user)
            return Response(TestAttemptSerializer(attempt).data)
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
