from django.contrib import admin
from .models import (
    Deck, Card, CardSide, StudySession, StudyAnswer,
    Test, Question, Answer, TestAttempt, QuestionResponse
)


class CardSideInline(admin.TabularInline):
    """Inline editor for card sides within the Card admin."""
    model = CardSide
    extra = 2
    fields = ['side_type', 'content', 'position']
    ordering = ['position']


class CardInline(admin.TabularInline):
    """Inline editor for cards within the Deck admin."""
    model = Card
    extra = 0
    fields = ['position', 'created_at']
    readonly_fields = ['created_at']
    ordering = ['position']
    show_change_link = True


@admin.register(Deck)
class DeckAdmin(admin.ModelAdmin):
    """Admin interface for Deck model."""
    list_display = ['name', 'owner', 'is_public', 'card_count', 'created_at', 'updated_at']
    list_filter = ['is_public', 'created_at', 'updated_at']
    search_fields = ['name', 'description', 'owner__username']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CardInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('owner', 'name', 'description')
        }),
        ('Settings', {
            'fields': ('is_public',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def card_count(self, obj):
        """Display the number of cards in the deck."""
        return obj.card_count
    card_count.short_description = 'Cards'


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    """Admin interface for Card model."""
    list_display = ['__str__', 'deck', 'position', 'created_at']
    list_filter = ['deck', 'created_at']
    search_fields = ['deck__name', 'sides__content']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CardSideInline]

    fieldsets = (
        ('Card Information', {
            'fields': ('deck', 'position')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CardSide)
class CardSideAdmin(admin.ModelAdmin):
    """Admin interface for CardSide model."""
    list_display = ['card', 'side_type', 'content_preview', 'position']
    list_filter = ['side_type']
    search_fields = ['content', 'card__deck__name']

    def content_preview(self, obj):
        """Display a preview of the content."""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'


class StudyAnswerInline(admin.TabularInline):
    """Inline editor for study answers within StudySession admin."""
    model = StudyAnswer
    extra = 0
    fields = ['card', 'is_correct', 'quality_rating', 'answered_at']
    readonly_fields = ['answered_at']
    ordering = ['answered_at']


@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    """Admin interface for StudySession model."""
    list_display = ['user', 'deck', 'mode', 'status', 'answer_count', 'accuracy', 'started_at']
    list_filter = ['mode', 'status', 'started_at']
    search_fields = ['user__username', 'deck__name']
    readonly_fields = ['started_at', 'answer_count', 'correct_count', 'accuracy', 'duration_seconds']
    inlines = [StudyAnswerInline]

    fieldsets = (
        ('Session Information', {
            'fields': ('user', 'deck', 'mode', 'status')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'completed_at')
        }),
        ('Statistics', {
            'fields': ('answer_count', 'correct_count', 'accuracy', 'duration_seconds'),
            'classes': ('collapse',)
        }),
    )

    def answer_count(self, obj):
        """Display the number of answers."""
        return obj.answer_count
    answer_count.short_description = 'Answers'

    def accuracy(self, obj):
        """Display accuracy percentage."""
        return f"{obj.accuracy:.1f}%"
    accuracy.short_description = 'Accuracy'


@admin.register(StudyAnswer)
class StudyAnswerAdmin(admin.ModelAdmin):
    """Admin interface for StudyAnswer model."""
    list_display = ['session', 'card', 'is_correct', 'quality_rating', 'answered_at']
    list_filter = ['is_correct', 'quality_rating', 'answered_at']
    search_fields = ['session__user__username', 'card__deck__name', 'user_answer']
    readonly_fields = ['answered_at']

    fieldsets = (
        ('Answer Information', {
            'fields': ('session', 'card', 'user_answer')
        }),
        ('Evaluation', {
            'fields': ('is_correct', 'quality_rating')
        }),
        ('Timestamp', {
            'fields': ('answered_at',)
        }),
    )


# ============================================
# TEST/QUIZ ADMIN
# ============================================

class AnswerInline(admin.TabularInline):
    """Inline editor for answers within Question admin."""
    model = Answer
    extra = 4
    fields = ['answer_text', 'is_correct', 'position']
    ordering = ['position']


class QuestionInline(admin.StackedInline):
    """Inline editor for questions within Test admin."""
    model = Question
    extra = 1
    fields = ['question_text', 'points', 'shuffle_answers', 'allow_multiple_answers', 'position']
    ordering = ['position']
    show_change_link = True


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    """Admin interface for Test model."""
    list_display = ['title', 'owner', 'question_count', 'access_type', 'time_limit', 'created_at']
    list_filter = ['access_type', 'is_public', 'created_at']
    search_fields = ['title', 'description', 'owner__username']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [QuestionInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('owner', 'title', 'description')
        }),
        ('Settings', {
            'fields': ('access_type', 'time_limit', 'is_public')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def question_count(self, obj):
        """Display the number of questions in the test."""
        return obj.question_count
    question_count.short_description = 'Questions'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin interface for Question model."""
    list_display = ['__str__', 'test', 'points', 'shuffle_answers', 'allow_multiple_answers', 'position']
    list_filter = ['test', 'points', 'shuffle_answers', 'allow_multiple_answers']
    search_fields = ['question_text', 'test__title']
    inlines = [AnswerInline]

    fieldsets = (
        ('Question', {
            'fields': ('test', 'question_text', 'points', 'position')
        }),
        ('Options', {
            'fields': ('shuffle_answers', 'allow_multiple_answers')
        }),
    )


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    """Admin interface for Answer model."""
    list_display = ['question', 'answer_text', 'is_correct', 'position']
    list_filter = ['is_correct']
    search_fields = ['answer_text', 'question__question_text']


class QuestionResponseInline(admin.TabularInline):
    """Inline editor for responses within TestAttempt admin."""
    model = QuestionResponse
    extra = 0
    fields = ['question', 'is_correct', 'points_earned']
    readonly_fields = ['answered_at']
    ordering = ['answered_at']


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    """Admin interface for TestAttempt model."""
    list_display = ['user', 'test', 'status', 'score', 'max_score', 'percentage', 'started_at']
    list_filter = ['status', 'started_at']
    search_fields = ['user__username', 'test__title']
    readonly_fields = ['started_at', 'percentage']
    inlines = [QuestionResponseInline]

    fieldsets = (
        ('Attempt Information', {
            'fields': ('user', 'test', 'status')
        }),
        ('Score', {
            'fields': ('score', 'max_score', 'percentage')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'completed_at')
        }),
    )

    def percentage(self, obj):
        """Display percentage score."""
        return f"{obj.percentage:.1f}%"
    percentage.short_description = 'Percentage'


@admin.register(QuestionResponse)
class QuestionResponseAdmin(admin.ModelAdmin):
    """Admin interface for QuestionResponse model."""
    list_display = ['attempt', 'question', 'get_selected_answers', 'is_correct', 'points_earned']
    list_filter = ['is_correct']
    search_fields = ['attempt__user__username', 'question__question_text']
    readonly_fields = ['answered_at']

    def get_selected_answers(self, obj):
        """Display selected answers."""
        answers = obj.selected_answers.all()
        return ", ".join([f"{a.answer_text[:30]}" for a in answers]) if answers else "None"
    get_selected_answers.short_description = 'Selected Answers'
