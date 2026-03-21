import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

ROOT = Path(__file__).resolve().parents[1]
CARDS_PATH = ROOT / "data" / "cards.json"

CATEGORY_COLORS = {
    "Credit Trivia": "#F79620",
    "Credit Fun Fact": "#F63226",
    "Financial Flex": "#4ABDC6",
    "Credit Wreckers": "#3A6DB2",
}

TYPE_LABELS = {
    "trivia": "TRIVIA",
    "fact": "FACT",
    "discussion": "DISCUSSION",
}


@dataclass
class Card:
    category: str
    type: str
    text: str
    answer: str

    @property
    def title(self) -> str:
        return self.text.split("\n\n", 1)[0]

    @property
    def body(self) -> str:
        parts = self.text.split("\n\n", 1)
        return parts[1] if len(parts) > 1 else self.text


class GameState:
    def __init__(self, players: List[str], cards: List[Card]) -> None:
        self.players = players
        self.dealer_index = 0
        self.turn_index = 1 % len(players)
        self.deck = cards[:]
        random.shuffle(self.deck)
        self.discard: List[Card] = []
        self.current_card: Card | None = None
        self.card_revealed = False

    @property
    def dealer_name(self) -> str:
        return self.players[self.dealer_index]

    @property
    def current_player(self) -> str:
        return self.players[self.turn_index]

    def draw_card(self) -> Card | None:
        if not self.deck:
            return None
        self.current_card = self.deck.pop(0)
        self.card_revealed = False
        return self.current_card

    def advance_turn(self) -> None:
        if self.current_card is not None:
            self.discard.append(self.current_card)
        self.current_card = None
        self.card_revealed = False
        self.turn_index = (self.turn_index + 1) % len(self.players)


class CardFace(QFrame):
    def __init__(self) -> None:
        super().__init__()
        self._accent = QColor("#0f3a68")
        self._category = "Cards on the Table"
        self._type_label = ""
        self._title = "Flip Card"
        self._body = "Draw a card to begin."
        self._answer = ""

        self.setMinimumSize(430, 620)
        self.setObjectName("cardFace")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(14)

        self.badge = QLabel(alignment=Qt.AlignCenter)
        self.badge.setFont(QFont("Arial", 12, QFont.Bold))

        self.category = QLabel(alignment=Qt.AlignCenter)
        self.category.setFont(QFont("Arial", 16, QFont.Bold))

        self.title = QLabel(alignment=Qt.AlignCenter)
        self.title.setWordWrap(True)
        self.title.setFont(QFont("Arial", 24, QFont.Bold))

        self.body = QLabel(alignment=Qt.AlignCenter)
        self.body.setWordWrap(True)
        self.body.setFont(QFont("Arial", 16))

        self.answer = QLabel(alignment=Qt.AlignCenter)
        self.answer.setWordWrap(True)
        self.answer.setFont(QFont("Arial", 16, QFont.Bold))
        self.answer.hide()

        footer = QLabel("Cards on the Table", alignment=Qt.AlignCenter)
        footer.setFont(QFont("Arial", 18, QFont.Bold))
        footer.setObjectName("cardFooter")

        layout.addWidget(self.badge)
        layout.addWidget(self.category)
        layout.addSpacing(8)
        layout.addWidget(self.title)
        layout.addWidget(self.body)
        layout.addWidget(self.answer)
        layout.addStretch()
        layout.addWidget(footer)

        self._apply_palette()

    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(self._accent, 3, Qt.DashLine)
        painter.setPen(pen)
        painter.drawRoundedRect(self.rect().adjusted(10, 10, -10, -10), 22, 22)

    def _apply_palette(self) -> None:
        color = self._accent.name()
        self.setStyleSheet(
            f"""
            #cardFace {{
                background: white;
                border: 4px solid {color};
                border-radius: 24px;
            }}
            QLabel {{
                color: #12345c;
                background: transparent;
            }}
            QLabel#cardFooter {{
                color: {color};
            }}
            """
        )
        self.badge.setText(self._type_label)
        self.badge.setStyleSheet(
            f"background: {color}; color: white; border-radius: 14px; padding: 8px 14px;"
        )
        self.category.setText(self._category.upper())
        self.category.setStyleSheet(f"color: {color};")
        self.title.setText(self._title)
        self.body.setText(self._body)
        if self._answer:
            self.answer.setText(self._answer)
            self.answer.show()
        else:
            self.answer.hide()
        self.update()

    def set_card(self, card: Card | None, show_answer: bool = False) -> None:
        if card is None:
            self._accent = QColor("#b7c4d3")
            self._category = "Deck Status"
            self._type_label = "READY"
            self._title = "Flip a card"
            self._body = "Draw from the shuffled deck to start the next conversation."
            self._answer = ""
            self._apply_palette()
            return

        self._accent = QColor(CATEGORY_COLORS.get(card.category, "#0f3a68"))
        self._category = card.category
        self._type_label = TYPE_LABELS.get(card.type, card.type.upper())
        self._title = card.title
        self._body = card.body
        self._answer = f"Answer: {card.answer}" if card.answer and show_answer else ""
        self._apply_palette()

    def set_complete(self) -> None:
        self._accent = QColor("#0f3a68")
        self._category = "Deck Complete"
        self._type_label = "FINISHED"
        self._title = "All cards have been played"
        self._body = "Start a new game from the menu to shuffle the deck and play again."
        self._answer = ""
        self._apply_palette()


class SetupScreen(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.name_inputs: List[QLineEdit] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        title = QLabel("Cards on the Table", alignment=Qt.AlignCenter)
        title.setFont(QFont("Arial", 28, QFont.Bold))
        subtitle = QLabel("Set up 2–5 players and start a clockwise game.", alignment=Qt.AlignCenter)
        subtitle.setFont(QFont("Arial", 14))

        player_row = QHBoxLayout()
        player_label = QLabel("Players:")
        self.player_count = QSpinBox()
        self.player_count.setRange(2, 5)
        self.player_count.setValue(2)
        self.player_count.valueChanged.connect(self._refresh_inputs)
        player_row.addWidget(player_label)
        player_row.addWidget(self.player_count)
        player_row.addStretch()

        self.inputs_layout = QVBoxLayout()
        self._refresh_inputs()

        self.start_button = QPushButton("Start Game")
        self.start_button.setMinimumHeight(48)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(player_row)
        layout.addLayout(self.inputs_layout)
        layout.addStretch()
        layout.addWidget(self.start_button)

    def _refresh_inputs(self) -> None:
        while self.inputs_layout.count():
            item = self.inputs_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.name_inputs.clear()

        for index in range(self.player_count.value()):
            field = QLineEdit()
            field.setPlaceholderText(f"Player {index + 1} name")
            field.setText(f"Player {index + 1}")
            self.inputs_layout.addWidget(field)
            self.name_inputs.append(field)

    def get_players(self) -> List[str]:
        players = [field.text().strip() or field.placeholderText() for field in self.name_inputs]
        if len({name.lower() for name in players}) != len(players):
            raise ValueError("Player names must be unique.")
        return players


class GameScreen(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.state: GameState | None = None

        outer = QHBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(24)

        left = QVBoxLayout()
        left.setSpacing(14)

        self.turn_label = QLabel()
        self.turn_label.setFont(QFont("Arial", 22, QFont.Bold))
        self.dealer_label = QLabel()
        self.deck_label = QLabel()
        self.instructions = QLabel(
            "Flip a card, reveal trivia answers when needed, then move clockwise to the next player."
        )
        self.instructions.setWordWrap(True)

        self.flip_button = QPushButton("Flip Card")
        self.reveal_button = QPushButton("Reveal Answer")
        self.next_turn_button = QPushButton("Next Turn")
        self.new_game_button = QPushButton("Back to Menu")

        for button in (self.flip_button, self.reveal_button, self.next_turn_button, self.new_game_button):
            button.setMinimumHeight(44)

        left.addWidget(self.turn_label)
        left.addWidget(self.dealer_label)
        left.addWidget(self.deck_label)
        left.addWidget(self.instructions)
        left.addSpacing(8)
        left.addWidget(self.flip_button)
        left.addWidget(self.reveal_button)
        left.addWidget(self.next_turn_button)
        left.addStretch()
        left.addWidget(self.new_game_button)

        self.card_face = CardFace()

        rules_scroll = QScrollArea()
        rules_scroll.setWidgetResizable(True)
        rules_body = QWidget()
        rules_layout = QVBoxLayout(rules_body)
        rules_layout.setContentsMargins(12, 12, 12, 12)
        rules_layout.setSpacing(10)
        rules_layout.addWidget(QLabel("How to play", font=QFont("Arial", 16, QFont.Bold)))
        for text in [
            "Dealer is Player 1; turns begin with the player to the dealer's left.",
            "Each turn, flip one card and read it aloud.",
            "Use Reveal Answer for trivia cards after everyone has guessed.",
            "Use Next Turn to pass play clockwise.",
            "The game ends when the deck is empty.",
        ]:
            label = QLabel(f"• {text}")
            label.setWordWrap(True)
            rules_layout.addWidget(label)
        rules_layout.addStretch()
        rules_scroll.setWidget(rules_body)
        rules_scroll.setMinimumWidth(250)

        outer.addLayout(left, 1)
        outer.addWidget(self.card_face, 2)
        outer.addWidget(rules_scroll, 1)

    def bind_state(self, state: GameState) -> None:
        self.state = state
        self.card_face.set_card(None)
        self._refresh()

    def _refresh(self) -> None:
        if self.state is None:
            return

        self.turn_label.setText(f"Current turn: {self.state.current_player}")
        self.dealer_label.setText(f"Dealer: {self.state.dealer_name}")
        self.deck_label.setText(f"Cards remaining: {len(self.state.deck)} | Discard pile: {len(self.state.discard)}")

        current_card = self.state.current_card
        if current_card is None and not self.state.deck and self.state.discard:
            self.card_face.set_complete()
        else:
            self.card_face.set_card(current_card, self.state.card_revealed)
        self.reveal_button.setVisible(bool(current_card and current_card.type == "trivia"))
        self.reveal_button.setEnabled(bool(current_card and current_card.type == "trivia" and not self.state.card_revealed))
        self.next_turn_button.setEnabled(current_card is not None or not self.state.deck)
        self.flip_button.setEnabled(current_card is None and bool(self.state.deck))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Cards on the Table")
        self.resize(1320, 780)

        self.cards = self._load_cards()

        self.stack = QStackedWidget()
        self.setup_screen = SetupScreen()
        self.game_screen = GameScreen()
        self.stack.addWidget(self.setup_screen)
        self.stack.addWidget(self.game_screen)
        self.setCentralWidget(self.stack)

        self.setup_screen.start_button.clicked.connect(self.start_game)
        self.game_screen.flip_button.clicked.connect(self.flip_card)
        self.game_screen.reveal_button.clicked.connect(self.reveal_answer)
        self.game_screen.next_turn_button.clicked.connect(self.next_turn)
        self.game_screen.new_game_button.clicked.connect(self.go_home)

        self.state: GameState | None = None
        self._apply_style()

    def _load_cards(self) -> List[Card]:
        records = json.loads(CARDS_PATH.read_text())
        return [Card(**record) for record in records]

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QWidget {
                background: #f4f7fb;
                color: #10233d;
                font-size: 14px;
            }
            QPushButton {
                background: #0f3a68;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 14px;
                font-weight: 700;
            }
            QPushButton:disabled {
                background: #b7c4d3;
            }
            QLineEdit, QSpinBox, QScrollArea {
                background: white;
                border: 1px solid #c9d4df;
                border-radius: 10px;
                padding: 8px;
            }
            """
        )

    def start_game(self) -> None:
        try:
            players = self.setup_screen.get_players()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid setup", str(exc))
            return

        self.state = GameState(players, self.cards)
        self.game_screen.bind_state(self.state)
        self.stack.setCurrentWidget(self.game_screen)

    def flip_card(self) -> None:
        if self.state is None:
            return
        card = self.state.draw_card()
        if card is None:
            QMessageBox.information(self, "Deck empty", "No cards remain in the deck.")
        self.game_screen._refresh()

    def reveal_answer(self) -> None:
        if self.state and self.state.current_card and self.state.current_card.type == "trivia":
            self.state.card_revealed = True
            self.game_screen._refresh()

    def next_turn(self) -> None:
        if self.state is None:
            return
        self.state.advance_turn()
        self.game_screen._refresh()

    def go_home(self) -> None:
        self.state = None
        self.stack.setCurrentWidget(self.setup_screen)


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
