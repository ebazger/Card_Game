"""Game state and turn flow for Cards on the Table."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from deck import Card


@dataclass
class GameState:
    players: list[str]
    cards: list[Card]
    dealer_index: int = 0
    turn_index: int = 0
    round_number: int = 0
    current_card: Card | None = None
    card_revealed: bool = False
    deck: list[Card] = field(default_factory=list)
    discard: list[Card] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.restart_game(rotate_dealer=False)

    @property
    def dealer_name(self) -> str:
        return self.players[self.dealer_index]

    @property
    def current_player(self) -> str:
        return self.players[self.turn_index]

    @property
    def deck_empty(self) -> bool:
        return not self.deck and self.current_card is None

    def restart_game(self, rotate_dealer: bool = True) -> None:
        if rotate_dealer:
            self.dealer_index = (self.dealer_index + 1) % len(self.players)
        self.turn_index = (self.dealer_index + 1) % len(self.players)
        self.round_number += 1
        self.current_card = None
        self.card_revealed = False
        self.discard = []
        self.deck = self.cards[:]
        random.shuffle(self.deck)

    def draw_card(self) -> Card | None:
        if self.current_card is not None or not self.deck:
            return None
        self.current_card = self.deck.pop(0)
        self.card_revealed = False
        return self.current_card

    def reveal_answer(self) -> None:
        if self.current_card and self.current_card.type == "trivia":
            self.card_revealed = True

    def advance_turn(self) -> None:
        if self.current_card is not None:
            self.discard.append(self.current_card)
        self.current_card = None
        self.card_revealed = False
        self.turn_index = (self.turn_index + 1) % len(self.players)
