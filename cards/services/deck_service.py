from typing import List, Optional
from django.contrib.auth.models import User
from django.db.models import QuerySet
from cards.models import Deck
from cards.repositories import DeckRepository, CardRepository


class DeckService:
    """
    Service layer for Deck-related business logic.
    Similar to Spring @Service.
    """

    def __init__(self):
        self.deck_repo = DeckRepository()
        self.card_repo = CardRepository()

    def get_user_decks(self, user: User) -> QuerySet[Deck]:
        """
        Get all decks owned by a user.
        Business logic: Returns user's decks sorted by last update.
        """
        return self.deck_repo.get_by_owner(user)

    def get_accessible_decks(self, user: User) -> QuerySet[Deck]:
        """
        Get all decks accessible to a user (owned + public).
        Business logic: Combines user's decks with public decks from others.
        """
        owned_decks = self.deck_repo.get_by_owner(user)
        public_decks = self.deck_repo.get_public_decks().exclude(owner=user)

        # Combine querysets
        return owned_decks.union(public_decks).order_by('-updated_at')

    def create_deck(
        self,
        user: User,
        name: str,
        description: str = "",
        is_public: bool = False
    ) -> Deck:
        """
        Create a new deck for a user.
        Business logic: Validates input and creates deck with default values.
        """
        # Validation
        if not name or len(name.strip()) == 0:
            raise ValueError("Deck name cannot be empty")

        if len(name) > 255:
            raise ValueError("Deck name too long (max 255 characters)")

        return self.deck_repo.create(
            owner=user,
            name=name.strip(),
            description=description.strip(),
            is_public=is_public
        )

    def update_deck(
        self,
        deck_id: int,
        user: User,
        **update_fields
    ) -> Deck:
        """
        Update a deck.
        Business logic: Checks ownership before updating.
        """
        deck = self.deck_repo.get_by_id(deck_id)

        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        if deck.owner != user:
            raise PermissionError("You don't have permission to update this deck")

        # Validate name if provided
        if 'name' in update_fields:
            name = update_fields['name']
            if not name or len(name.strip()) == 0:
                raise ValueError("Deck name cannot be empty")
            update_fields['name'] = name.strip()

        if 'description' in update_fields:
            update_fields['description'] = update_fields['description'].strip()

        return self.deck_repo.update(deck, **update_fields)

    def delete_deck(self, deck_id: int, user: User) -> None:
        """
        Delete a deck.
        Business logic: Checks ownership and cascades deletion of cards.
        """
        deck = self.deck_repo.get_by_id(deck_id)

        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        if deck.owner != user:
            raise PermissionError("You don't have permission to delete this deck")

        # Django will cascade delete cards automatically
        self.deck_repo.delete(deck)

    def get_deck_details(self, deck_id: int, user: Optional[User] = None) -> Deck:
        """
        Get deck with full details (cards included).
        Business logic: Checks access permissions (owner or public).
        """
        deck = self.deck_repo.get_by_id(deck_id)

        if not deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        # Check access permission
        if user:
            if deck.owner != user and not deck.is_public:
                raise PermissionError("You don't have access to this deck")
        else:
            if not deck.is_public:
                raise PermissionError("This deck is private")

        return deck

    def search_decks(self, query: str, user: Optional[User] = None) -> QuerySet[Deck]:
        """
        Search decks by name.
        Business logic: Searches in user's decks or public decks.
        """
        if user:
            # Search in user's decks
            return self.deck_repo.search_by_name(query, owner=user)
        else:
            # Search in public decks only
            return self.deck_repo.search_by_name(query).filter(is_public=True)

    def clone_deck(self, deck_id: int, target_user: User) -> Deck:
        """
        Clone a public deck to user's collection.
        Business logic: Validates deck is public, clones deck and all cards.
        """
        source_deck = self.deck_repo.get_by_id(deck_id)

        if not source_deck:
            raise ValueError(f"Deck with id {deck_id} not found")

        if not source_deck.is_public and source_deck.owner != target_user:
            raise PermissionError("Cannot clone a private deck")

        # Create new deck
        new_deck = self.deck_repo.create(
            owner=target_user,
            name=f"{source_deck.name} (Copy)",
            description=source_deck.description,
            is_public=False  # Cloned decks are private by default
        )

        # Clone all cards
        source_cards = self.card_repo.get_by_deck(source_deck)
        for source_card in source_cards:
            new_card = self.card_repo.create(
                deck=new_deck,
                position=source_card.position
            )

            # Clone all sides
            from cards.repositories import CardSideRepository
            card_side_repo = CardSideRepository()

            sides_data = [
                {
                    'side_type': side.side_type,
                    'content': side.content,
                    'position': side.position
                }
                for side in source_card.sides.all()
            ]
            card_side_repo.bulk_create_sides(new_card, sides_data)

        return new_deck
