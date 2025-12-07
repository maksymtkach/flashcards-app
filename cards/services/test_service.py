from typing import List, Optional, Dict
from django.contrib.auth.models import User
from django.db.models import QuerySet
from django.utils import timezone
from cards.models import Test, Question, Answer, TestAttempt, QuestionResponse
from cards.repositories.test_repository import (
    TestRepository, QuestionRepository, AnswerRepository, TestAttemptRepository
)


class TestService:
    """
    Service layer for Test-related business logic.
    Handles test creation, updating, and management.
    """

    def __init__(self):
        self.test_repo = TestRepository()
        self.question_repo = QuestionRepository()
        self.answer_repo = AnswerRepository()

    def get_user_tests(self, user: User) -> QuerySet[Test]:
        """Get all tests owned by a user."""
        return self.test_repo.get_by_owner(user)

    def get_public_tests(self) -> QuerySet[Test]:
        """Get all public tests."""
        return self.test_repo.get_public_tests()

    def create_test(
        self,
        user: User,
        title: str,
        description: str = "",
        time_limit: Optional[int] = None,
        access_type: str = 'private',
        is_public: bool = False
    ) -> Test:
        """Create a new test."""
        # Validation
        if not title or len(title.strip()) == 0:
            raise ValueError("Test title cannot be empty")

        if len(title) > 255:
            raise ValueError("Test title too long (max 255 characters)")

        if access_type not in ['private', 'public', 'assessment']:
            raise ValueError("Invalid access type")

        return self.test_repo.create(
            owner=user,
            title=title.strip(),
            description=description.strip(),
            time_limit=time_limit,
            access_type=access_type,
            is_public=is_public or access_type == 'public'
        )

    def get_test_details(self, test_id: int, user: User) -> Test:
        """Get test details with permission check."""
        test = self.test_repo.get_by_id(test_id)

        if not test:
            raise ValueError(f"Test with id {test_id} not found")

        # Check access permissions
        if test.owner != user and test.access_type == 'private':
            raise PermissionError("You don't have permission to view this test")

        return test

    def update_test(self, test_id: int, user: User, **update_fields) -> Test:
        """Update a test."""
        test = self.test_repo.get_by_id(test_id)

        if not test:
            raise ValueError(f"Test with id {test_id} not found")

        if test.owner != user:
            raise PermissionError("You don't have permission to update this test")

        # Validate fields
        if 'title' in update_fields:
            title = update_fields['title']
            if not title or len(title.strip()) == 0:
                raise ValueError("Test title cannot be empty")
            update_fields['title'] = title.strip()

        if 'description' in update_fields:
            update_fields['description'] = update_fields['description'].strip()

        if 'access_type' in update_fields:
            if update_fields['access_type'] not in ['private', 'public', 'assessment']:
                raise ValueError("Invalid access type")
            # Update is_public based on access_type
            if update_fields['access_type'] == 'public':
                update_fields['is_public'] = True

        return self.test_repo.update(test, **update_fields)

    def delete_test(self, test_id: int, user: User) -> None:
        """Delete a test."""
        test = self.test_repo.get_by_id(test_id)

        if not test:
            raise ValueError(f"Test with id {test_id} not found")

        if test.owner != user:
            raise PermissionError("You don't have permission to delete this test")

        self.test_repo.delete(test)

    def create_question_with_answers(
        self,
        test_id: int,
        user: User,
        question_text: str,
        answers_data: List[Dict],
        points: int = 1,
        shuffle_answers: bool = False,
        allow_multiple_answers: bool = False,
        position: Optional[int] = None
    ) -> Question:
        """Create a question with its answers."""
        test = self.test_repo.get_by_id(test_id)

        if not test:
            raise ValueError(f"Test with id {test_id} not found")

        if test.owner != user:
            raise PermissionError("You don't have permission to add questions to this test")

        # Validation
        if not question_text or len(question_text.strip()) == 0:
            raise ValueError("Question text cannot be empty")

        if points < 1:
            raise ValueError("Points must be at least 1")

        if len(answers_data) < 2:
            raise ValueError("Question must have at least 2 answers")

        # Check if at least one answer is correct
        has_correct = any(answer.get('is_correct', False) for answer in answers_data)
        if not has_correct:
            raise ValueError("At least one answer must be marked as correct")

        # Determine position if not provided
        if position is None:
            max_position = Question.objects.filter(test=test).count()
            position = max_position

        # Create question
        question = self.question_repo.create(
            test=test,
            question_text=question_text.strip(),
            points=points,
            shuffle_answers=shuffle_answers,
            allow_multiple_answers=allow_multiple_answers,
            position=position
        )

        # Create answers
        for idx, answer_data in enumerate(answers_data):
            self.answer_repo.create(
                question=question,
                answer_text=answer_data['answer_text'].strip(),
                is_correct=answer_data.get('is_correct', False),
                position=answer_data.get('position', idx)
            )

        return question

    def update_question(
        self,
        question_id: int,
        user: User,
        question_text: Optional[str] = None,
        answers_data: Optional[List[Dict]] = None,
        **update_fields
    ) -> Question:
        """Update a question and optionally its answers."""
        question = self.question_repo.get_by_id(question_id)

        if not question:
            raise ValueError(f"Question with id {question_id} not found")

        if question.test.owner != user:
            raise PermissionError("You don't have permission to update this question")

        # Update question fields
        if question_text is not None:
            if not question_text or len(question_text.strip()) == 0:
                raise ValueError("Question text cannot be empty")
            update_fields['question_text'] = question_text.strip()

        if 'points' in update_fields and update_fields['points'] < 1:
            raise ValueError("Points must be at least 1")

        if update_fields:
            self.question_repo.update(question, **update_fields)

        # Update answers if provided
        if answers_data is not None:
            if len(answers_data) < 2:
                raise ValueError("Question must have at least 2 answers")

            has_correct = any(answer.get('is_correct', False) for answer in answers_data)
            if not has_correct:
                raise ValueError("At least one answer must be marked as correct")

            # Delete existing answers and create new ones
            self.answer_repo.delete_by_question(question_id)
            for idx, answer_data in enumerate(answers_data):
                self.answer_repo.create(
                    question=question,
                    answer_text=answer_data['answer_text'].strip(),
                    is_correct=answer_data.get('is_correct', False),
                    position=answer_data.get('position', idx)
                )

        return self.question_repo.get_by_id(question_id)

    def delete_question(self, question_id: int, user: User) -> None:
        """Delete a question."""
        question = self.question_repo.get_by_id(question_id)

        if not question:
            raise ValueError(f"Question with id {question_id} not found")

        if question.test.owner != user:
            raise PermissionError("You don't have permission to delete this question")

        self.question_repo.delete(question)

    def reorder_questions(self, test_id: int, user: User, question_ids: List[int]) -> None:
        """Reorder questions in a test."""
        test = self.test_repo.get_by_id(test_id)

        if not test:
            raise ValueError(f"Test with id {test_id} not found")

        if test.owner != user:
            raise PermissionError("You don't have permission to reorder questions in this test")

        # Validate all question IDs belong to this test
        existing_questions = set(
            Question.objects.filter(test_id=test_id).values_list('id', flat=True)
        )
        if set(question_ids) != existing_questions:
            raise ValueError("Invalid question IDs")

        self.question_repo.reorder(test_id, question_ids)


class TestAttemptService:
    """
    Service layer for TestAttempt-related business logic.
    Handles test taking and grading.
    """

    def __init__(self):
        self.attempt_repo = TestAttemptRepository()
        self.test_repo = TestRepository()
        self.question_repo = QuestionRepository()

    def start_attempt(self, test_id: int, user: User) -> TestAttempt:
        """Start a new test attempt."""
        test = self.test_repo.get_by_id(test_id)

        if not test:
            raise ValueError(f"Test with id {test_id} not found")

        # Check access permissions
        if test.access_type == 'private' and test.owner != user:
            raise PermissionError("This test is private")

        # Calculate max score
        questions = self.question_repo.get_by_test(test_id)
        max_score = sum(q.points for q in questions)

        return self.attempt_repo.create(
            user=user,
            test=test,
            status='in_progress',
            score=0.0,
            max_score=float(max_score)
        )

    def submit_answer(
        self,
        attempt_id: int,
        user: User,
        question_id: int,
        answer_ids: List[int]
    ) -> QuestionResponse:
        """Submit an answer for a question."""
        attempt = self.attempt_repo.get_by_id(attempt_id)

        if not attempt:
            raise ValueError(f"Test attempt with id {attempt_id} not found")

        if attempt.user != user:
            raise PermissionError("This is not your test attempt")

        if attempt.status != 'in_progress':
            raise ValueError("This test attempt is not in progress")

        question = self.question_repo.get_by_id(question_id)

        if not question:
            raise ValueError(f"Question with id {question_id} not found")

        if question.test_id != attempt.test_id:
            raise ValueError("Question does not belong to this test")

        # Check if already answered
        if QuestionResponse.objects.filter(attempt=attempt, question=question).exists():
            raise ValueError("Question already answered")

        # Get correct answers
        correct_answers = set(
            Answer.objects.filter(question=question, is_correct=True).values_list('id', flat=True)
        )

        # Check if answer is correct
        is_correct = set(answer_ids) == correct_answers
        points_earned = float(question.points) if is_correct else 0.0

        # Create response
        response = QuestionResponse.objects.create(
            attempt=attempt,
            question=question,
            is_correct=is_correct,
            points_earned=points_earned
        )

        # Add selected answers
        response.selected_answers.set(answer_ids)

        # Update attempt score
        attempt.score += points_earned
        attempt.save()

        return response

    def complete_attempt(self, attempt_id: int, user: User) -> TestAttempt:
        """Mark attempt as completed."""
        attempt = self.attempt_repo.get_by_id(attempt_id)

        if not attempt:
            raise ValueError(f"Test attempt with id {attempt_id} not found")

        if attempt.user != user:
            raise PermissionError("This is not your test attempt")

        if attempt.status != 'in_progress':
            raise ValueError("This test attempt is not in progress")

        return self.attempt_repo.update(
            attempt,
            status='completed',
            completed_at=timezone.now()
        )

    def get_user_attempts(self, user: User) -> QuerySet[TestAttempt]:
        """Get all attempts for a user."""
        return self.attempt_repo.get_by_user(user)

    def get_attempt_details(self, attempt_id: int, user: User) -> TestAttempt:
        """Get attempt details with permission check."""
        attempt = self.attempt_repo.get_by_id(attempt_id)

        if not attempt:
            raise ValueError(f"Test attempt with id {attempt_id} not found")

        # Allow access if user is the test taker or test owner
        if attempt.user != user and attempt.test.owner != user:
            raise PermissionError("You don't have permission to view this attempt")

        return attempt
