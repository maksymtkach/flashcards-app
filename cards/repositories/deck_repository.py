from typing import List, Optional
from django.contrib.auth.models import User
from django.db.models import QuerySet
from cards.models import Deck


class DeckRepository:
    """
    Repository for Deck model.
    Handles all database queries related to decks.
    Similar to Spring Data JPA Repository.
    """

    @staticmethod
    def get_all() -> QuerySet[Deck]:
        """Get all decks."""
        return Deck.objects.all()

    @staticmethod
    def get_by_id(deck_id: int) -> Optional[Deck]:
        """Get deck by ID."""
        try:
            return Deck.objects.get(id=deck_id)
        except Deck.DoesNotExist:
            return None

    @staticmethod
    def get_by_owner(owner: User) -> QuerySet[Deck]:
        """Get all decks owned by a specific user."""
        return Deck.objects.filter(owner=owner)

    @staticmethod
    def get_public_decks() -> QuerySet[Deck]:
        """Get all public decks."""
        return Deck.objects.filter(is_public=True)

    @staticmethod
    def create(owner: User, name: str, description: str = "", is_public: bool = False) -> Deck:
        """Create a new deck."""
        return Deck.objects.create(
            owner=owner,
            name=name,
            description=description,
            is_public=is_public
        )

    @staticmethod
    def update(deck: Deck, **kwargs) -> Deck:
        """Update deck fields."""
        for key, value in kwargs.items():
            setattr(deck, key, value)
        deck.save()
        return deck

    @staticmethod
    def delete(deck: Deck) -> None:
        """Delete a deck."""
        deck.delete()

    @staticmethod
    def search_by_name(query: str, owner: Optional[User] = None) -> QuerySet[Deck]:
        """Search decks by name (case-insensitive)."""
        queryset = Deck.objects.filter(name__icontains=query)
        if owner:
            queryset = queryset.filter(owner=owner)
        return queryset

    @staticmethod
    def get_with_card_count(owner: Optional[User] = None) -> QuerySet[Deck]:
        """Get decks with prefetched cards for efficient counting."""
        queryset = Deck.objects.prefetch_related('cards')
        if owner:
            queryset = queryset.filter(owner=owner)
        return queryset
