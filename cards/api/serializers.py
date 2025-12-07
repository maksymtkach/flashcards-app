from rest_framework import serializers
from django.contrib.auth.models import User
from cards.models import (
    Deck, Card, CardSide, StudySession, StudyAnswer,
    Test, Question, Answer, TestAttempt, QuestionResponse
)


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model (basic info only)."""

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class CardSideSerializer(serializers.ModelSerializer):
    """Serializer for CardSide model."""

    class Meta:
        model = CardSide
        fields = ['id', 'side_type', 'content', 'position']
        read_only_fields = ['id']


class CardSerializer(serializers.ModelSerializer):
    """
    Serializer for Card model with sides.
    Nested serializer for reading, writable for creation.
    """
    sides = CardSideSerializer(many=True, read_only=True)
    deck_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Card
        fields = ['id', 'deck', 'deck_id', 'position', 'sides', 'created_at', 'updated_at']
        read_only_fields = ['id', 'deck', 'created_at', 'updated_at']


class CardCreateSerializer(serializers.Serializer):
    """
    Serializer for creating a card with sides.
    """
    deck_id = serializers.IntegerField()
    position = serializers.IntegerField(required=False, allow_null=True)
    sides = serializers.ListField(
        child=serializers.DictField(),
        min_length=2,
        help_text="List of card sides. Each side: {'side_type': 'front|back|...', 'content': '...'}"
    )

    def validate_sides(self, sides):
        """Validate that sides have required fields and at least front/back."""
        side_types = []
        for side in sides:
            if 'side_type' not in side or 'content' not in side:
                raise serializers.ValidationError(
                    "Each side must have 'side_type' and 'content'"
                )
            side_types.append(side['side_type'])

        if 'front' not in side_types or 'back' not in side_types:
            raise serializers.ValidationError(
                "Card must have at least 'front' and 'back' sides"
            )

        return sides


class DeckSerializer(serializers.ModelSerializer):
    """Serializer for Deck model (list view)."""
    owner = UserSerializer(read_only=True)
    card_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Deck
        fields = [
            'id', 'name', 'description', 'is_public',
            'owner', 'card_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'card_count', 'created_at', 'updated_at']


class DeckDetailSerializer(serializers.ModelSerializer):
    """Serializer for Deck detail view (with cards)."""
    owner = UserSerializer(read_only=True)
    cards = CardSerializer(many=True, read_only=True)
    card_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Deck
        fields = [
            'id', 'name', 'description', 'is_public',
            'owner', 'cards', 'card_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'card_count', 'created_at', 'updated_at']


class DeckCreateSerializer(serializers.Serializer):
    """Serializer for creating a deck."""
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    is_public = serializers.BooleanField(default=False)


class StudyAnswerSerializer(serializers.ModelSerializer):
    """Serializer for StudyAnswer model."""
    card = CardSerializer(read_only=True)

    class Meta:
        model = StudyAnswer
        fields = [
            'id', 'session', 'card',
            'user_answer', 'is_correct', 'quality_rating',
            'answered_at'
        ]
        read_only_fields = ['id', 'session', 'answered_at']


class StudyAnswerCreateSerializer(serializers.Serializer):
    """Serializer for submitting an answer."""
    card_id = serializers.IntegerField()
    user_answer = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    is_correct = serializers.BooleanField(default=False)
    quality_rating = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
        max_value=5,
        help_text="Quality rating 1-5 (1=hard, 5=easy)"
    )


class StudySessionSerializer(serializers.ModelSerializer):
    """Serializer for StudySession model (list view)."""
    user = UserSerializer(read_only=True)
    deck = DeckSerializer(read_only=True)
    answer_count = serializers.IntegerField(read_only=True)
    accuracy = serializers.SerializerMethodField()

    class Meta:
        model = StudySession
        fields = [
            'id', 'user', 'deck', 'mode', 'status',
            'started_at', 'completed_at',
            'answer_count', 'accuracy'
        ]
        read_only_fields = ['id', 'user', 'deck', 'started_at']

    def get_accuracy(self, obj):
        """Return accuracy as formatted percentage."""
        return round(obj.accuracy, 2)


class StudySessionDetailSerializer(serializers.ModelSerializer):
    """Serializer for StudySession detail view (with answers)."""
    user = UserSerializer(read_only=True)
    deck = DeckSerializer(read_only=True)
    answers = StudyAnswerSerializer(many=True, read_only=True)
    answer_count = serializers.IntegerField(read_only=True)
    correct_count = serializers.IntegerField(read_only=True)
    accuracy = serializers.SerializerMethodField()
    duration_seconds = serializers.IntegerField(read_only=True)

    class Meta:
        model = StudySession
        fields = [
            'id', 'user', 'deck', 'mode', 'status',
            'started_at', 'completed_at',
            'answers', 'answer_count', 'correct_count',
            'accuracy', 'duration_seconds'
        ]
        read_only_fields = [
            'id', 'user', 'deck', 'started_at',
            'answer_count', 'correct_count', 'accuracy', 'duration_seconds'
        ]

    def get_accuracy(self, obj):
        """Return accuracy as formatted percentage."""
        return round(obj.accuracy, 2)


class StudySessionCreateSerializer(serializers.Serializer):
    """Serializer for starting a study session."""
    deck_id = serializers.IntegerField()
    mode = serializers.ChoiceField(
        choices=['flashcard', 'quiz', 'review'],
        default='flashcard'
    )


class UserStatisticsSerializer(serializers.Serializer):
    """Serializer for user study statistics."""
    total_sessions = serializers.IntegerField()
    completed_sessions = serializers.IntegerField()
    total_answers = serializers.IntegerField()
    avg_accuracy = serializers.FloatField()


class CardStatisticsSerializer(serializers.Serializer):
    """Serializer for card statistics."""
    total_attempts = serializers.IntegerField()
    correct_attempts = serializers.IntegerField()
    accuracy = serializers.FloatField()
    avg_quality = serializers.FloatField()


# ============================================
# TEST/QUIZ SERIALIZERS
# ============================================

class AnswerSerializer(serializers.ModelSerializer):
    """Serializer for Answer model."""

    class Meta:
        model = Answer
        fields = ['id', 'answer_text', 'is_correct', 'position']
        read_only_fields = ['id']


class QuestionSerializer(serializers.ModelSerializer):
    """Serializer for Question model with answers."""
    answers = AnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'question_text', 'position', 'points',
            'shuffle_answers', 'allow_multiple_answers',
            'answers', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class QuestionCreateSerializer(serializers.Serializer):
    """Serializer for creating/updating a question with answers."""
    question_text = serializers.CharField()
    points = serializers.IntegerField(default=1, min_value=1)
    position = serializers.IntegerField(required=False)
    shuffle_answers = serializers.BooleanField(default=False)
    allow_multiple_answers = serializers.BooleanField(default=False)
    answers = serializers.ListField(
        child=serializers.DictField(),
        min_length=2,
        help_text="List of answers. Each: {'answer_text': '...', 'is_correct': true/false, 'position': 0}"
    )

    def validate_answers(self, answers):
        """Validate that answers have required fields and at least one correct answer."""
        has_correct = False
        for answer in answers:
            if 'answer_text' not in answer or 'is_correct' not in answer:
                raise serializers.ValidationError(
                    "Each answer must have 'answer_text' and 'is_correct'"
                )
            if answer['is_correct']:
                has_correct = True

        if not has_correct:
            raise serializers.ValidationError(
                "At least one answer must be marked as correct"
            )

        return answers


class TestSerializer(serializers.ModelSerializer):
    """Serializer for Test model (list view)."""
    owner = UserSerializer(read_only=True)
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Test
        fields = [
            'id', 'title', 'description', 'time_limit',
            'access_type', 'is_public', 'owner', 'question_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'question_count', 'created_at', 'updated_at']


class TestDetailSerializer(serializers.ModelSerializer):
    """Serializer for Test detail view (with questions)."""
    owner = UserSerializer(read_only=True)
    questions = QuestionSerializer(many=True, read_only=True)
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Test
        fields = [
            'id', 'title', 'description', 'time_limit',
            'access_type', 'is_public', 'owner',
            'questions', 'question_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'question_count', 'created_at', 'updated_at']


class TestCreateSerializer(serializers.Serializer):
    """Serializer for creating a test."""
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    time_limit = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    access_type = serializers.ChoiceField(
        choices=['private', 'public', 'assessment'],
        default='private'
    )
    is_public = serializers.BooleanField(default=False)


class QuestionResponseSerializer(serializers.ModelSerializer):
    """Serializer for QuestionResponse model."""
    question = QuestionSerializer(read_only=True)
    selected_answers = AnswerSerializer(many=True, read_only=True)

    class Meta:
        model = QuestionResponse
        fields = [
            'id', 'question', 'selected_answers',
            'is_correct', 'points_earned', 'answered_at'
        ]
        read_only_fields = ['id', 'answered_at']


class TestAttemptSerializer(serializers.ModelSerializer):
    """Serializer for TestAttempt model (list view)."""
    user = UserSerializer(read_only=True)
    test = TestSerializer(read_only=True)
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = TestAttempt
        fields = [
            'id', 'user', 'test', 'status',
            'score', 'max_score', 'percentage',
            'started_at', 'completed_at'
        ]
        read_only_fields = ['id', 'user', 'test', 'started_at']

    def get_percentage(self, obj):
        """Return percentage score."""
        return round(obj.percentage, 2)


class TestAttemptDetailSerializer(serializers.ModelSerializer):
    """Serializer for TestAttempt detail view (with responses)."""
    user = UserSerializer(read_only=True)
    test = TestDetailSerializer(read_only=True)
    responses = QuestionResponseSerializer(many=True, read_only=True)
    percentage = serializers.SerializerMethodField()
    duration_seconds = serializers.IntegerField(read_only=True)

    class Meta:
        model = TestAttempt
        fields = [
            'id', 'user', 'test', 'status',
            'score', 'max_score', 'percentage',
            'responses', 'duration_seconds',
            'started_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'user', 'test', 'started_at',
            'percentage', 'duration_seconds'
        ]

    def get_percentage(self, obj):
        """Return percentage score."""
        return round(obj.percentage, 2)
