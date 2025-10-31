from typing import List, Dict, Optional
from django.contrib.auth.models import User
from cards.models import Card, CardSide, Deck
from cards.repositories import CardRepository, CardSideRepository, DeckRepository


class CardService:
    """
    Service layer for Card-related business logic.
    """

    def __init__(self):
        self.card_repo = CardRepository()
        self.card_side_repo = CardSideRepository()
        self.deck_repo = DeckRepository()

    def create_card_with_sides(
        self,
        deck_id: int,
        user: User,
        sides_data: List[Dict[str, str]],
        position: Optional[int] = None
    ) -> Card:
        """
        Create a card with multiple sides.
        Business logic: Validates deck ownership, creates card + sides atomically.

        sides_data format:
        [
            {'side_type': 'front', 'content': 'Question'},
            {'side_type': 'back', 'content': 'Answer'}
        ]
        """
        # Get and validate deck
        deck = self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        if deck.owner != user:
            raise PermissionError("You don't have permission to add cards to this deck")

        # Validate sides data
        if not sides_data or len(sides_data) == 0:
            raise ValueError("Card must have at least one side")

        # Validate that we have at least front and back
        side_types = [side['side_type'] for side in sides_data]
        if 'front' not in side_types or 'back' not in side_types:
            raise ValueError("Card must have at least 'front' and 'back' sides")

        # Create card
        card = self.card_repo.create(deck=deck, position=position)

        # Create sides
        try:
            for idx, side_data in enumerate(sides_data):
                self.card_side_repo.create(
                    card=card,
                    side_type=side_data['side_type'],
                    content=side_data['content'],
                    position=idx
                )
        except Exception as e:
            # Rollback: delete card if side creation fails
            self.card_repo.delete(card)
            raise ValueError(f"Failed to create card sides: {str(e)}")

        return card

    def update_card_sides(
        self,
        card_id: int,
        user: User,
        sides_data: List[Dict[str, any]]
    ) -> Card:
        """
        Update card sides.
        Business logic: Deletes existing sides and creates new ones.

        sides_data format:
        [
            {'side_type': 'front', 'content': 'Updated Question'},
            {'side_type': 'back', 'content': 'Updated Answer'}
        ]
        """
        card = self.card_repo.get_by_id(card_id)
        if not card:
            raise ValueError(f"Card with id {card_id} not found")

        if card.deck.owner != user:
            raise PermissionError("You don't have permission to update this card")

        # Delete existing sides
        existing_sides = self.card_side_repo.get_by_card(card)
        for side in existing_sides:
            self.card_side_repo.delete(side)

        # Create new sides
        for idx, side_data in enumerate(sides_data):
            self.card_side_repo.create(
                card=card,
                side_type=side_data['side_type'],
                content=side_data['content'],
                position=idx
            )

        return card

    def delete_card(self, card_id: int, user: User) -> None:
        """
        Delete a card.
        Business logic: Checks ownership before deletion.
        """
        card = self.card_repo.get_by_id(card_id)
        if not card:
            raise ValueError(f"Card with id {card_id} not found")

        if card.deck.owner != user:
            raise PermissionError("You don't have permission to delete this card")

        self.card_repo.delete(card)

    def reorder_cards(self, deck_id: int, user: User, card_ids_in_order: List[int]) -> None:
        """
        Reorder cards in a deck.
        Business logic: Validates ownership and ensures all cards belong to deck.
        """
        deck = self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        if deck.owner != user:
            raise PermissionError("You don't have permission to reorder cards in this deck")

        # Validate all cards belong to this deck
        cards = self.card_repo.get_by_deck(deck)
        card_ids_in_deck = set(cards.values_list('id', flat=True))
        provided_ids = set(card_ids_in_order)

        if not provided_ids.issubset(card_ids_in_deck):
            raise ValueError("Some card IDs don't belong to this deck")

        self.card_repo.reorder_cards(deck, card_ids_in_order)

    def get_card_details(self, card_id: int, user: Optional[User] = None) -> Card:
        """
        Get card with all sides.
        Business logic: Checks access permissions.
        """
        card = self.card_repo.get_by_id(card_id)
        if not card:
            raise ValueError(f"Card with id {card_id} not found")

        # Check access
        deck = card.deck
        if user:
            if deck.owner != user and not deck.is_public:
                raise PermissionError("You don't have access to this card")
        else:
            if not deck.is_public:
                raise PermissionError("This card is in a private deck")

        return card

    def get_deck_cards(self, deck_id: int, user: Optional[User] = None) -> List[Card]:
        """
        Get all cards in a deck with sides.
        Business logic: Checks deck access permissions.
        """
        deck = self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        # Check access
        if user:
            if deck.owner != user and not deck.is_public:
                raise PermissionError("You don't have access to this deck")
        else:
            if not deck.is_public:
                raise PermissionError("This deck is private")

        return list(self.card_repo.get_by_deck(deck))

    def get_random_cards_for_study(
        self,
        deck_id: int,
        user: User,
        limit: int = 10
    ) -> List[Card]:
        """
        Get random cards from a deck for study session.
        Business logic: Validates access and returns shuffled cards.
        """
        deck = self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        if deck.owner != user and not deck.is_public:
            raise PermissionError("You don't have access to this deck")

        if limit <= 0:
            raise ValueError("Limit must be positive")

        return list(self.card_repo.get_random_cards(deck, limit))
