from typing import Optional, List
from django.contrib.auth.models import User
from django.db.models import QuerySet
from cards.models import Test, Question, Answer, TestAttempt, QuestionResponse


class TestRepository:
    """Repository for Test data access."""

    @staticmethod
    def get_by_owner(user: User) -> QuerySet[Test]:
        """Get all tests owned by a user."""
        return Test.objects.filter(owner=user).select_related('owner').prefetch_related('questions')

    @staticmethod
    def get_public_tests() -> QuerySet[Test]:
        """Get all public tests."""
        return Test.objects.filter(access_type='public').select_related('owner')

    @staticmethod
    def get_by_id(test_id: int) -> Optional[Test]:
        """Get test by ID with questions and answers."""
        try:
            return Test.objects.select_related('owner').prefetch_related(
                'questions__answers'
            ).get(id=test_id)
        except Test.DoesNotExist:
            return None

    @staticmethod
    def create(owner: User, **fields) -> Test:
        """Create a new test."""
        return Test.objects.create(owner=owner, **fields)

    @staticmethod
    def update(test: Test, **fields) -> Test:
        """Update a test."""
        for key, value in fields.items():
            setattr(test, key, value)
        test.save()
        return test

    @staticmethod
    def delete(test: Test) -> None:
        """Delete a test."""
        test.delete()


class QuestionRepository:
    """Repository for Question data access."""

    @staticmethod
    def get_by_test(test_id: int) -> QuerySet[Question]:
        """Get all questions for a test."""
        return Question.objects.filter(test_id=test_id).prefetch_related('answers').order_by('position')

    @staticmethod
    def get_by_id(question_id: int) -> Optional[Question]:
        """Get question by ID with answers."""
        try:
            return Question.objects.prefetch_related('answers').get(id=question_id)
        except Question.DoesNotExist:
            return None

    @staticmethod
    def create(test: Test, **fields) -> Question:
        """Create a new question."""
        return Question.objects.create(test=test, **fields)

    @staticmethod
    def update(question: Question, **fields) -> Question:
        """Update a question."""
        for key, value in fields.items():
            setattr(question, key, value)
        question.save()
        return question

    @staticmethod
    def delete(question: Question) -> None:
        """Delete a question."""
        question.delete()

    @staticmethod
    def reorder(test_id: int, question_ids: List[int]) -> None:
        """Reorder questions by updating positions."""
        for position, question_id in enumerate(question_ids):
            Question.objects.filter(id=question_id, test_id=test_id).update(position=position)


class AnswerRepository:
    """Repository for Answer data access."""

    @staticmethod
    def get_by_question(question_id: int) -> QuerySet[Answer]:
        """Get all answers for a question."""
        return Answer.objects.filter(question_id=question_id).order_by('position')

    @staticmethod
    def create(question: Question, **fields) -> Answer:
        """Create a new answer."""
        return Answer.objects.create(question=question, **fields)

    @staticmethod
    def bulk_create(question: Question, answers_data: List[dict]) -> List[Answer]:
        """Create multiple answers at once."""
        answers = [Answer(question=question, **data) for data in answers_data]
        return Answer.objects.bulk_create(answers)

    @staticmethod
    def delete_by_question(question_id: int) -> None:
        """Delete all answers for a question."""
        Answer.objects.filter(question_id=question_id).delete()


class TestAttemptRepository:
    """Repository for TestAttempt data access."""

    @staticmethod
    def get_by_user(user: User) -> QuerySet[TestAttempt]:
        """Get all test attempts for a user."""
        return TestAttempt.objects.filter(user=user).select_related('test', 'user').order_by('-started_at')

    @staticmethod
    def get_by_test(test_id: int) -> QuerySet[TestAttempt]:
        """Get all attempts for a test."""
        return TestAttempt.objects.filter(test_id=test_id).select_related('user').order_by('-started_at')

    @staticmethod
    def get_by_id(attempt_id: int) -> Optional[TestAttempt]:
        """Get attempt by ID with responses."""
        try:
            return TestAttempt.objects.select_related('test', 'user').prefetch_related(
                'responses__question',
                'responses__selected_answers'
            ).get(id=attempt_id)
        except TestAttempt.DoesNotExist:
            return None

    @staticmethod
    def create(user: User, test: Test, **fields) -> TestAttempt:
        """Create a new test attempt."""
        return TestAttempt.objects.create(user=user, test=test, **fields)

    @staticmethod
    def update(attempt: TestAttempt, **fields) -> TestAttempt:
        """Update a test attempt."""
        for key, value in fields.items():
            setattr(attempt, key, value)
        attempt.save()
        return attempt
