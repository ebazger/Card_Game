# Cards on the Table

A PySide6 desktop card game recreated from `source/CreditOneBank_CardsOnTheTable_Game.pdf` using only text-based project files.

## What is included

- Extracted card data in `data/cards.json`.
- A PySide6 GUI with:
  - setup for 2–5 players
  - player name entry
  - clockwise turn flow
  - dealer indicator
  - card flip flow
  - trivia answer reveal button
  - next-turn progression
  - clean rendered card faces created directly in the app

## Project structure

- `src/` — application source code
- `data/` — structured card data
- `source/` — source PDF

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

## Notes about the extracted deck

The supplied PDF contains:

- 21 unique card fronts
- categories visible in the deck:
  - Credit Trivia
  - Credit Fun Fact
  - Financial Flex
  - Credit Wreckers

The instructions page references `Credit Builders`, but no card front with that category appears in the supplied PDF.

To keep this repository text-only, the application renders clean card layouts directly from `data/cards.json` instead of storing extracted image assets.
# Card_Game
Card Game for Financial Literacy
