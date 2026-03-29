"""Deck models and validation for Cards on the Table."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Final

ROOT = Path(__file__).resolve().parents[1]
CARDS_PATH = ROOT / "data" / "cards.json"
CARD_BACK_PATH = Path("assets/cards/card_back.png")

CATEGORY_COLORS: Final[dict[str, str]] = {
    "Credit Trivia": "#F79620",
    "Credit Fun Fact": "#F63226",
    "Financial Flex": "#4ABDC6",
    "Credit Wreckers": "#3A6DB2",
}

TYPE_LABELS: Final[dict[str, str]] = {
    "trivia": "TRIVIA",
    "fact": "FACT",
    "discussion": "DISCUSSION",
}

EXPECTED_TITLES: Final[set[str]] = {
    "How long do missed payments stay on your credit report?",
    "What's the difference between a credit report and a credit score?",
    "Rewards Round-Up",
    "How many credit scores do you have?",
    "What does a \"healthy credit mix\" mean?",
    "Nobody's Perfect?",
    "Check, Mate!",
    "What's the Score?",
    "Skip the Deposit",
    "Time to Chill",
    "Higher Score = Lower Rates",
    "Best. Purchase. Ever.",
    "Access Unlocked!",
    "Big Goal Energy",
    "Beware of the Credit Wreckers",
    "Smart Money Move",
    "Teaching Time",
    "Miss Payment, Uh Oh!",
    "Max Out Madness",
    "Focusing on One Track Jack",
    "Canceling It, Cancelina-Style",
}

EXPECTED_CATEGORY_COUNTS: Final[dict[str, int]] = {
    "Credit Trivia": 4,
    "Credit Fun Fact": 7,
    "Financial Flex": 5,
    "Credit Wreckers": 5,
}


class DeckValidationError(ValueError):
    """Raised when cards.json fails structural or content validation."""


@dataclass(frozen=True)
class Card:
    id: str
    category: str
    type: str
    text: str
    answer: str
    image_path: str

    @property
    def title(self) -> str:
        return self.text.split("\n\n", 1)[0]

    @property
    def body(self) -> str:
        parts = self.text.split("\n\n", 1)
        return parts[1] if len(parts) > 1 else ""

    @property
    def resolved_image_path(self) -> Path:
        return ROOT / self.image_path


def load_cards(path: Path = CARDS_PATH) -> list[Card]:
    """Load and validate the deck against the expected PDF-derived structure."""
    raw_cards = json.loads(path.read_text())
    if not isinstance(raw_cards, list) or not raw_cards:
        raise DeckValidationError("cards.json must contain a non-empty list.")

    cards: list[Card] = []
    seen_titles: set[str] = set()
    seen_ids: set[str] = set()
    category_counts = {category: 0 for category in CATEGORY_COLORS}
    required_keys = {"id", "category", "type", "text", "answer", "image_path"}

    for index, record in enumerate(raw_cards, start=1):
        if set(record) != required_keys:
            raise DeckValidationError(f"Card {index} must contain exactly {sorted(required_keys)}.")

        card = Card(**record)
        expected_id = f"card_{index:03d}"
        expected_image_path = f"assets/cards/{expected_id}.png"
        if card.id != expected_id:
            raise DeckValidationError(f"Card {index} has id {card.id}; expected {expected_id}.")
        if card.image_path != expected_image_path:
            raise DeckValidationError(
                f"Card {index} has image_path {card.image_path}; expected {expected_image_path}."
            )
        if card.id in seen_ids:
            raise DeckValidationError(f"Duplicate card id detected: {card.id}")
        if card.category not in CATEGORY_COLORS:
            raise DeckValidationError(f"Card {index} has an unknown category: {card.category}")
        if card.type not in TYPE_LABELS:
            raise DeckValidationError(f"Card {index} has an unknown type: {card.type}")
        if not card.title.strip():
            raise DeckValidationError(f"Card {index} is missing a title.")
        if card.title in seen_titles:
            raise DeckValidationError(f"Duplicate card title detected: {card.title}")
        if card.type == "trivia" and not card.answer.strip():
            raise DeckValidationError(f"Trivia card {index} is missing an answer.")

        seen_ids.add(card.id)
        seen_titles.add(card.title)
        category_counts[card.category] += 1
        cards.append(card)

    if seen_titles != EXPECTED_TITLES:
        missing = sorted(EXPECTED_TITLES - seen_titles)
        extra = sorted(seen_titles - EXPECTED_TITLES)
        details = []
        if missing:
            details.append(f"missing titles: {missing}")
        if extra:
            details.append(f"unexpected titles: {extra}")
        raise DeckValidationError("cards.json does not match the validated deck; " + "; ".join(details))

    if category_counts != EXPECTED_CATEGORY_COUNTS:
        raise DeckValidationError(
            f"Category counts do not match the validated deck. Got {category_counts}, expected {EXPECTED_CATEGORY_COUNTS}."
        )

    return cards
