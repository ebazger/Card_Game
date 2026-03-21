# Cards on the Table

A polished PySide6 desktop card game recreated from `source/CreditOneBank_CardsOnTheTable_Game.pdf`.

## What the game does

- supports 2 to 5 players
- tracks dealer and current turn in clockwise order
- displays full card-face images from `assets/cards/` when available
- falls back to the built-in text renderer when an image is missing
- hides trivia answers until the Reveal Answer button is pressed
- supports Next Turn, Restart Game, and Back to Menu flows

## Project files

- `src/main.py` — app entrypoint
- `src/deck.py` — deck model and validation
- `src/state.py` — turn and dealer game state
- `src/ui.py` — PySide6 interface
- `data/cards.json` — validated deck data with `id` and `image_path`
- `requirements.txt` — runtime dependency list
- `source/CreditOneBank_CardsOnTheTable_Game.pdf` — source PDF used to validate the deck

## Image assets

The repository stays text-only, so card images are **not** committed here.
To enable image-based card faces, place files at these relative paths before running the app:

- `assets/cards/card_back.png`
- `assets/cards/card_001.png`
- `assets/cards/card_002.png`
- ...
- `assets/cards/card_021.png`

If a front or back image is missing, the main card area automatically falls back to the existing text-rendered card design.

## Requirements

- Python 3.10+
- pip

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run

```bash
source .venv/bin/activate
python src/main.py
```

## Gameplay notes

- The dealer starts as Player 1.
- The first turn starts with the player to the dealer's left.
- Press Flip Card to reveal the front of the next card.
- Trivia cards keep answers hidden until Reveal Answer is pressed.
- Restart Game reshuffles the deck and rotates the dealer.
- Back to Menu returns to player setup.

## Deck validation notes

The PDF validates to 21 visible card fronts across these categories:

- Credit Trivia
- Credit Fun Fact
- Financial Flex
- Credit Wreckers

The PDF instructions mention `Credit Builders`, but that category does not appear among the visible card fronts in the supplied PDF.

## Screenshot placeholder

No screenshot is committed because this repository must remain text-only.
Add a local screenshot here after installing dependencies and launching the app if you want one for documentation.
