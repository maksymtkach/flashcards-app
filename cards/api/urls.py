from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DeckViewSet, CardViewSet, StudySessionViewSet
from .test_views import TestViewSet, QuestionViewSet, TestAttemptViewSet

# Create a router and register our viewsets
router = DefaultRouter()
router.register(r'decks', DeckViewSet, basename='deck')
router.register(r'cards', CardViewSet, basename='card')
router.register(r'study-sessions', StudySessionViewSet, basename='studysession')
router.register(r'tests', TestViewSet, basename='test')
router.register(r'questions', QuestionViewSet, basename='question')
router.register(r'test-attempts', TestAttemptViewSet, basename='testattempt')

# The API URLs are determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
]
