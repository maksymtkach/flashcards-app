from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Deck(models.Model):
    """
    A collection of flashcards owned by a user.
    Similar to a folder or study set.
    """
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='decks'
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['owner', '-updated_at']),
        ]

    def __str__(self) -> str:
        return f"{self.name} (by {self.owner.username})"

    @property
    def card_count(self) -> int:
        """Returns the number of cards in this deck."""
        return self.cards.count()


class Card(models.Model):
    """
    A single flashcard within a deck.
    Contains multiple sides (front, back, additional sides).
    """
    deck = models.ForeignKey(
        Deck,
        on_delete=models.CASCADE,
        related_name='cards'
    )
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['deck', 'position']
        indexes = [
            models.Index(fields=['deck', 'position']),
        ]

    def __str__(self) -> str:
        front_side = self.sides.filter(side_type='front').first()
        content = front_side.content[:50] if front_side else 'No content'
        return f"Card {self.position} in {self.deck.name}: {content}"


class CardSide(models.Model):
    """
    A single side of a card (e.g., front, back, example, hint).
    This flexible design allows for multi-sided cards beyond traditional front/back.
    """
    SIDE_TYPE_CHOICES = [
        ('front', 'Front'),
        ('back', 'Back'),
        ('example', 'Example'),
        ('hint', 'Hint'),
        ('pronunciation', 'Pronunciation'),
        ('extra', 'Extra'),
    ]

    card = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        related_name='sides'
    )
    side_type = models.CharField(
        max_length=20,
        choices=SIDE_TYPE_CHOICES,
        default='front'
    )
    content = models.TextField()
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['card', 'position']
        indexes = [
            models.Index(fields=['card', 'side_type']),
        ]
        unique_together = [['card', 'side_type', 'position']]

    def __str__(self) -> str:
        return f"{self.get_side_type_display()}: {self.content[:50]}"


class StudySession(models.Model):
    """
    Tracks a study session for a specific deck.
    Used for analytics and spaced repetition.
    """
    MODE_CHOICES = [
        ('flashcard', 'Flashcard'),
        ('quiz', 'Quiz'),
        ('review', 'Review'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='study_sessions'
    )
    deck = models.ForeignKey(
        Deck,
        on_delete=models.CASCADE,
        related_name='study_sessions'
    )
    mode = models.CharField(
        max_length=20,
        choices=MODE_CHOICES,
        default='flashcard'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['user', '-started_at']),
            models.Index(fields=['deck', 'status']),
        ]

    def __str__(self) -> str:
        return f"{self.user.username} - {self.deck.name} ({self.get_mode_display()})"

    @property
    def duration_seconds(self) -> int | None:
        """Returns session duration in seconds if completed."""
        if self.completed_at:
            return int((self.completed_at - self.started_at).total_seconds())
        return None

    @property
    def answer_count(self) -> int:
        """Returns the number of answers in this session."""
        return self.answers.count()

    @property
    def correct_count(self) -> int:
        """Returns the number of correct answers."""
        return self.answers.filter(is_correct=True).count()

    @property
    def accuracy(self) -> float:
        """Returns accuracy percentage (0-100)."""
        total = self.answer_count
        if total == 0:
            return 0.0
        return (self.correct_count / total) * 100


class StudyAnswer(models.Model):
    """
    Records a single answer/interaction with a card during a study session.
    Includes quality rating for spaced repetition algorithms.
    """
    session = models.ForeignKey(
        StudySession,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    card = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        related_name='study_answers'
    )
    user_answer = models.TextField(blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    quality_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Quality rating 1-5 (1=hard, 5=easy) for spaced repetition",
        blank=True,
        null=True
    )
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['session', 'answered_at']
        indexes = [
            models.Index(fields=['session', 'answered_at']),
            models.Index(fields=['card', 'is_correct']),
        ]

    def __str__(self) -> str:
        correct = "✓" if self.is_correct else "✗"
        return f"{correct} {self.card} - Q{self.quality_rating or '?'}"


# ============================================
# TEST/QUIZ MODELS
# ============================================

class Test(models.Model):
    """
    A test/quiz created by a user.
    Contains multiple-choice questions.
    """
    ACCESS_CHOICES = [
        ('private', 'Private'),
        ('public', 'Public'),
        ('assessment', 'Assessment for Students'),
    ]

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tests'
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    time_limit = models.PositiveIntegerField(
        blank=True,
        null=True,
        help_text="Time limit in minutes (optional)"
    )
    access_type = models.CharField(
        max_length=20,
        choices=ACCESS_CHOICES,
        default='private',
        help_text="Access control for this test"
    )
    is_public = models.BooleanField(default=False)  # Kept for backward compatibility
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['owner', '-updated_at']),
        ]

    def __str__(self) -> str:
        return f"{self.title} (by {self.owner.username})"

    @property
    def question_count(self) -> int:
        """Returns the number of questions in this test."""
        return self.questions.count()


class Question(models.Model):
    """
    A multiple-choice question in a test.
    Supports single or multiple correct answers.
    """
    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name='questions'
    )
    question_text = models.TextField()
    position = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=1)
    shuffle_answers = models.BooleanField(
        default=False,
        help_text="Shuffle answer options when displaying question"
    )
    allow_multiple_answers = models.BooleanField(
        default=False,
        help_text="Allow selecting multiple correct answers"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['test', 'position']
        indexes = [
            models.Index(fields=['test', 'position']),
        ]

    def __str__(self) -> str:
        return f"Q{self.position + 1}: {self.question_text[:50]}"

    @property
    def correct_answers(self):
        """Returns all correct answer options."""
        return self.answers.filter(is_correct=True)


class Answer(models.Model):
    """
    An answer option for a multiple-choice question.
    """
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    answer_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['question', 'position']
        indexes = [
            models.Index(fields=['question', 'position']),
        ]

    def __str__(self) -> str:
        correct = "✓" if self.is_correct else " "
        return f"[{correct}] {self.answer_text[:30]}"


class TestAttempt(models.Model):
    """
    Tracks a user's attempt at taking a test.
    """
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='test_attempts'
    )
    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name='attempts'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='in_progress'
    )
    score = models.FloatField(default=0.0)
    max_score = models.FloatField(default=0.0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['user', '-started_at']),
            models.Index(fields=['test', 'status']),
        ]

    def __str__(self) -> str:
        return f"{self.user.username} - {self.test.title} ({self.status})"

    @property
    def percentage(self) -> float:
        """Returns score as percentage."""
        if self.max_score == 0:
            return 0.0
        return (self.score / self.max_score) * 100

    @property
    def duration_seconds(self) -> int | None:
        """Returns attempt duration in seconds if completed."""
        if self.completed_at:
            return int((self.completed_at - self.started_at).total_seconds())
        return None


class QuestionResponse(models.Model):
    """
    Records a user's response to a question during a test attempt.
    Supports multiple answer selections.
    """
    attempt = models.ForeignKey(
        TestAttempt,
        on_delete=models.CASCADE,
        related_name='responses'
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='responses'
    )
    selected_answers = models.ManyToManyField(
        Answer,
        related_name='selections',
        blank=True
    )
    is_correct = models.BooleanField(default=False)
    points_earned = models.FloatField(default=0.0)
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['attempt', 'answered_at']
        indexes = [
            models.Index(fields=['attempt', 'answered_at']),
        ]
        unique_together = [['attempt', 'question']]

    def __str__(self) -> str:
        correct = "✓" if self.is_correct else "✗"
        return f"{correct} {self.question.question_text[:30]}"
