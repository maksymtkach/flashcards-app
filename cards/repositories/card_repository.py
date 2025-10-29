from typing import List, Optional
from django.db.models import QuerySet, Prefetch
from cards.models import Card, CardSide, Deck


class CardRepository:
    """
    Repository for Card and CardSide models.
    Handles all database queries related to cards and their sides.
    """

    @staticmethod
    def get_all() -> QuerySet[Card]:
        """Get all cards."""
        return Card.objects.all()

    @staticmethod
    def get_by_id(card_id: int) -> Optional[Card]:
        """Get card by ID with sides prefetched."""
        try:
            return Card.objects.prefetch_related('sides').get(id=card_id)
        except Card.DoesNotExist:
            return None

    @staticmethod
    def get_by_deck(deck: Deck) -> QuerySet[Card]:
        """Get all cards in a specific deck, ordered by position."""
        return Card.objects.filter(deck=deck).prefetch_related('sides').order_by('position')

    @staticmethod
    def create(deck: Deck, position: Optional[int] = None) -> Card:
        """
        Create a new card in a deck.
        If position is not provided, append to the end.
        """
        if position is None:
            last_card = Card.objects.filter(deck=deck).order_by('-position').first()
            position = (last_card.position + 1) if last_card else 0

        return Card.objects.create(deck=deck, position=position)

    @staticmethod
    def update(card: Card, **kwargs) -> Card:
        """Update card fields."""
        for key, value in kwargs.items():
            setattr(card, key, value)
        card.save()
        return card

    @staticmethod
    def delete(card: Card) -> None:
        """Delete a card."""
        card.delete()

    @staticmethod
    def reorder_cards(deck: Deck, card_ids_in_order: List[int]) -> None:
        """
        Reorder cards in a deck based on provided list of card IDs.
        Updates position field for each card.
        """
        for position, card_id in enumerate(card_ids_in_order):
            Card.objects.filter(id=card_id, deck=deck).update(position=position)

    @staticmethod
    def get_random_cards(deck: Deck, limit: int = 10) -> QuerySet[Card]:
        """Get random cards from a deck for study."""
        return Card.objects.filter(deck=deck).order_by('?')[:limit]


class CardSideRepository:
    """
    Repository for CardSide model.
    Handles queries for individual card sides.
    """

    @staticmethod
    def get_by_card(card: Card) -> QuerySet[CardSide]:
        """Get all sides of a card."""
        return CardSide.objects.filter(card=card).order_by('position')

    @staticmethod
    def get_by_card_and_type(card: Card, side_type: str) -> Optional[CardSide]:
        """Get a specific side type of a card (e.g., 'front', 'back')."""
        try:
            return CardSide.objects.get(card=card, side_type=side_type)
        except CardSide.DoesNotExist:
            return None

    @staticmethod
    def create(card: Card, side_type: str, content: str, position: int = 0) -> CardSide:
        """Create a new card side."""
        return CardSide.objects.create(
            card=card,
            side_type=side_type,
            content=content,
            position=position
        )

    @staticmethod
    def update(card_side: CardSide, **kwargs) -> CardSide:
        """Update card side fields."""
        for key, value in kwargs.items():
            setattr(card_side, key, value)
        card_side.save()
        return card_side

    @staticmethod
    def delete(card_side: CardSide) -> None:
        """Delete a card side."""
        card_side.delete()

    @staticmethod
    def bulk_create_sides(card: Card, sides_data: List[dict]) -> List[CardSide]:
        """
        Bulk create multiple sides for a card.
        sides_data format: [{'side_type': 'front', 'content': '...', 'position': 0}, ...]
        """
        sides = [
            CardSide(card=card, **side_data)
            for side_data in sides_data
        ]
        return CardSide.objects.bulk_create(sides)
