from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DeckViewSet, CardViewSet, StudySessionViewSet

# Create a router and register our viewsets
router = DefaultRouter()
router.register(r'decks', DeckViewSet, basename='deck')
router.register(r'cards', CardViewSet, basename='card')
router.register(r'study-sessions', StudySessionViewSet, basename='studysession')

# The API URLs are determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
]
