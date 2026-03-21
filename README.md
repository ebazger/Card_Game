# Cards on the Table

A text-only PySide6 desktop recreation of the card game contained in `source/CreditOneBank_CardsOnTheTable_Game.pdf`.

## Included files

- `src/main.py` — the full desktop game
- `data/cards.json` — the extracted deck data
- `requirements.txt` — runtime dependency list
- `source/CreditOneBank_CardsOnTheTable_Game.pdf` — the source PDF used to validate the deck

## Features

- 2 to 5 player setup
- custom player names
- dealer logic with clockwise turn order
- shuffle + draw flow
- hidden trivia answers with explicit reveal control
- restart round control that rotates the dealer
- return-to-setup control for starting over with new players
- text-rendered card UI so the repository stays text-only

## Requirements

- Python 3.10+
- pip

## Install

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

## Deck notes

The supplied PDF validates to 21 visible card fronts across these categories:

- Credit Trivia
- Credit Fun Fact
- Financial Flex
- Credit Wreckers

The PDF instructions mention `Credit Builders`, but that category does not appear among the visible card fronts in the supplied file.

## Data format

`data/cards.json` uses this structure for each card:

```json
{
  "category": "",
  "type": "",
  "text": "",
  "answer": ""
}
```
